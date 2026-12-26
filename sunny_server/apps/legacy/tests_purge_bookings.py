import copy
from contextlib import closing
from io import StringIO
from pathlib import Path
import json
import sqlite3
from tempfile import TemporaryDirectory
import uuid
from unittest.mock import patch
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TransactionTestCase
from django.utils import timezone
from apps.accounts.models import User
from apps.agencies.models import Agency
from apps.online.models import Service,CartOrder,OnlineOrder,SupportRequest,OrderTicket
from apps.souvenirs.models import SaleOrder
from .models import Workspace,CounterTicketBatch,CounterIssuedQR,SePayIntent,SePayTransaction

class PurgeBookingTests(TransactionTestCase):
    def setUp(self):
        self.folder=TemporaryDirectory();self.addCleanup(self.folder.cleanup)
        self.user=User.objects.create_user('preserve-user',role='counter')
        self.agency=Agency.objects.create(legacy_id='customer-1',name='Keep customer')
        self.data={'agents':[{'id':'customer-1','name':'Keep customer','phone':'123'}],'customers':[{'name':'Existing contact'}],'ticketTypes':[{'id':'eco','name':'Eco'}],'bookings':[{'id':'COUNTER-1','bookingCode':'ST-20261220-009','customerName':'Guest','customerEmail':'guest@example.com','phone':'111','payments':[{'amount':100}]}],'cashTransactions':[{'id':'capital','amount':500},{'id':'CANCEL-FEE-1','amount':10}],'receiptBatches':[{'id':'r'}]}
        Workspace.objects.create(pk=1,data=copy.deepcopy(self.data),revision=7)
        self.service=Service.objects.create(title='Keep service',slug='keep',summary='Intro',body='Text')
        self.intent=SePayIntent.objects.create(owner=self.user,booking_id='COUNTER-1',booking_code='ST-20261220-009',booking_version=1,booking_fingerprint='old',code='STP000000000000000001',amount=100,bank_code='Bank',gateway='Bank',account_number='1234',account_name='SUNNY',expires_at=timezone.now())
        SePayTransaction.objects.create(transaction_id='123',intent=self.intent,amount=100,gateway='Bank',account_number='1234')
        self.cart=CartOrder.objects.create(request_id=uuid.uuid4(),session_hash='x',fingerprint='x',customer_name='Online Guest',email='online@example.com',phone='222',total=100)
        OnlineOrder.objects.create(request_id=uuid.uuid4(),session_hash='x',fingerprint='x',service=self.service,cart=self.cart,customer_name='Online Guest',email='online@example.com',phone='222',visit_date=timezone.localdate(),qty=1,unit_price=100,total=100,snapshot={})
        OrderTicket.objects.create(order=self.cart,file='private-ticket.pdf',name='ticket.pdf',extension='.pdf',content_type='application/pdf',size=10,uploaded_by=self.user)
        batch=CounterTicketBatch.objects.create(owner=self.user,booking_id='COUNTER-1',source_name='one.pdf',source_hash='a'*64)
        CounterIssuedQR.objects.create(qr_hash='b'*64,booking_id='COUNTER-1',batch=batch)
        SupportRequest.objects.create(submission_id=uuid.uuid4(),name='Support Guest',email='help@example.com',phone='333',subject='Keep support')
        SaleOrder.objects.create(request_id=uuid.uuid4(),fingerprint='x',seller=self.user,seller_name='staff',total=100)
    def run_command(self,**kwargs):
        call_command('purge_bookings',backup_dir=self.folder.name,stdout=StringIO(),**kwargs)
    def test_preview_changes_nothing_and_confirmation_required(self):
        self.run_command();self.assertEqual(Workspace.objects.get(pk=1).data,self.data)
        self.assertEqual(list(Path(self.folder.name).iterdir()),[])
        with self.assertRaises(CommandError):self.run_command(execute=True)
        self.assertTrue(CartOrder.objects.exists())
    def test_purge_preserves_contacts_settings_and_consistent_backup(self):
        self.run_command(execute=True,maintenance=True,confirm='DELETE-ALL-BOOKINGS')
        current=Workspace.objects.get(pk=1)
        self.assertEqual(current.data['bookings'],[]);self.assertEqual(current.revision,8)
        self.assertEqual(current.data['agents'],self.data['agents']);self.assertEqual(current.data['customers'],self.data['customers'])
        self.assertEqual(current.data['ticketTypes'],self.data['ticketTypes']);self.assertEqual(current.data['cashTransactions'],[self.data['cashTransactions'][0]])
        self.assertEqual(current.data['bookingNumberHighWater']['20261220'],9)
        self.assertEqual(len(current.data['bookingCustomerContacts']),2)
        for model in (CartOrder,OnlineOrder,OrderTicket,CounterTicketBatch,CounterIssuedQR):self.assertFalse(model.objects.exists())
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists());self.assertTrue(Agency.objects.exists());self.assertTrue(Service.objects.exists());self.assertTrue(SupportRequest.objects.exists());self.assertTrue(SaleOrder.objects.exists());self.assertTrue(SePayTransaction.objects.exists())
        self.intent.refresh_from_db();self.assertEqual(self.intent.state,'cancelled');self.assertEqual(self.intent.booking_code,'')
        folder=next(Path(self.folder.name).iterdir())
        self.assertEqual(len(json.loads((folder/'customers.json').read_text(encoding='utf-8'))),2)
        with closing(sqlite3.connect(folder/'database.sqlite3')) as db:self.assertEqual(db.execute('select count(*) from online_cartorder').fetchone()[0],1)
        self.run_command(execute=True,maintenance=True,confirm='DELETE-ALL-BOOKINGS')
        self.assertEqual(len(Workspace.objects.get(pk=1).data['bookingCustomerContacts']),2)
    def test_sending_email_blocks_delete(self):
        self.cart.email_state='sending';self.cart.save()
        with self.assertRaises(CommandError):self.run_command(execute=True,maintenance=True,confirm='DELETE-ALL-BOOKINGS')
        self.assertTrue(CartOrder.objects.exists());self.assertEqual(list(Path(self.folder.name).iterdir()),[])

    def test_backup_failure_never_deletes_booking(self):
        with patch('apps.legacy.management.commands.purge_bookings.sqlite3.connect',side_effect=OSError('disk error')):
            with self.assertRaises(CommandError):self.run_command(execute=True,maintenance=True,confirm='DELETE-ALL-BOOKINGS')
        self.assertEqual(Workspace.objects.get(pk=1).data,self.data)
        self.assertTrue(CartOrder.objects.exists());self.assertTrue(CounterTicketBatch.objects.exists())
