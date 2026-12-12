import uuid
from django.test import TestCase
from apps.accounts.models import User


class RemovedChannelSendTests(TestCase):
    def test_staff_page_no_longer_loads_channel_sender_and_endpoint_is_removed(self):
        user=User.objects.create_superuser('removed-channel-admin',password='test-only')
        self.client.force_login(user)
        response=self.client.get('/counter/')
        self.assertNotContains(response,'counter_channel_send.js')
        self.assertContains(response,'counter_tickets.js?v=1.34.1')
        url=f'/api/counter/ticket-batches/{uuid.uuid4()}/channel-send/'
        self.assertEqual(self.client.get(url).status_code,404)
        self.assertEqual(self.client.post(url,{},content_type='application/json').status_code,404)
