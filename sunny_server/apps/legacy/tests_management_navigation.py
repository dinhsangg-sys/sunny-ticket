import json
from django.test import TestCase
from apps.accounts.models import User
from .models import Workspace


class ManagementNavigationTests(TestCase):
    def setUp(self):
        self.user=User.objects.create_superuser('sangdv-menu',password='test-only-password',role='admin',first_name='Sang',last_name='Dinh')
        self.client.force_login(self.user)

    def test_account_navigation_and_accounting_group_are_rendered(self):
        response=self.client.get('/management/')
        self.assertContains(response,'Sang Dinh')
        self.assertContains(response,'class="account-menu"')
        self.assertContains(response,'data-account-view')
        self.assertContains(response,'action="/logout/"')
        self.assertContains(response,'csrfmiddlewaretoken')
        self.assertContains(response,'accounting-nav')
        self.assertNotContains(response,'data-p="zalo"')
        self.assertNotContains(response,'Chăm sóc KH / Zalo')

    def test_removed_crm_cannot_be_used_from_restricted_api_and_history_is_preserved(self):
        historical={'zaloCampaigns':[{'id':'old','title':'Historical','recipients':[]}],'agents':[],'bookings':[],'ticketTypes':[]}
        Workspace.objects.create(pk=1,data=historical)
        result=self.client.get('/api/operations/').json()
        self.assertNotIn('zaloCampaigns',result['resources'])
        response=self.client.post('/api/operations/',json.dumps({'revision':0,'action':'create','resource':'zaloCampaigns','values':{'id':'new','title':'New'}}),content_type='application/json')
        self.assertEqual(response.status_code,400)
        self.assertEqual(Workspace.objects.get(pk=1).data,historical)
