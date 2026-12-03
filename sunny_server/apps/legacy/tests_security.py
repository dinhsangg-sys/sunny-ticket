import copy
from django.test import SimpleTestCase
from .pricing import validate
from .tests_upgrade import fixture

class WorkspaceSecurityTests(SimpleTestCase):
    def test_script_identifiers_and_prototype_keys_are_rejected(self):
        for key in ['ticketTypes','agents','bookings']:
            for value in ["x');alert(1);//",'<img src=x onerror=alert(1)>','x\\\'bad','__proto__','x\nnew']:
                data=copy.deepcopy(fixture());data[key][0]['id']=value
                with self.assertRaises(ValueError):validate(data)
    def test_date_html_injection_rejected_and_normal_data_kept(self):
        data=fixture();validate(data)
        data['expenses']=[{'date':'<svg onload=alert(1)>','title':'Test','amount':1}]
        with self.assertRaises(ValueError):validate(data)
