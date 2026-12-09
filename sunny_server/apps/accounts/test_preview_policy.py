from django.http import HttpResponse
from django.test import SimpleTestCase,RequestFactory
from django.views.decorators.clickjacking import xframe_options_sameorigin
from .security import PrivateResponseMiddleware


class PreviewPolicyTests(SimpleTestCase):
    def request(self):
        return RequestFactory().get('/counter/',HTTP_X_FRAME_OPTIONS='SAMEORIGIN')

    def test_explicit_same_origin_view_has_matching_csp(self):
        view=xframe_options_sameorigin(lambda request:HttpResponse(b'%PDF-test',content_type='application/pdf'))
        response=PrivateResponseMiddleware(view)(self.request())
        self.assertEqual(response['X-Frame-Options'],'SAMEORIGIN')
        self.assertIn("frame-ancestors 'self'",response['Content-Security-Policy'])
        self.assertIn("object-src 'none'",response['Content-Security-Policy'])

    def test_default_stays_unframeable_and_request_header_cannot_opt_in(self):
        response=PrivateResponseMiddleware(lambda request:HttpResponse('private'))(self.request())
        self.assertIn("frame-ancestors 'none'",response['Content-Security-Policy'])

    def test_existing_stricter_view_policy_is_preserved(self):
        def view(request):
            response=HttpResponse('private')
            response['X-Frame-Options']='SAMEORIGIN'
            response['Content-Security-Policy']="frame-ancestors 'none'"
            return response
        response=PrivateResponseMiddleware(view)(self.request())
        self.assertEqual(response['Content-Security-Policy'],"frame-ancestors 'none'")
