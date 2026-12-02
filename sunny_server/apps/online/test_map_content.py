import json
from html import escape
from django.test import SimpleTestCase
from .map_content import clean_points
from .richtext import MARKER,sanitize,render_body
from .language import localized
from .models import Service

class MapContentTests(SimpleTestCase):
    def point(self,**values):return {'id':'point-1','number':1,'x':25.5,'y':60,'title':'Khu vực 1','description':'Nội dung',**values}
    def figure(self,points,title='Bản đồ riêng',image='a'):
        return '<figure data-sunny-map="1" data-map-title="'+escape(title,quote=True)+'" data-map-points="'+escape(json.dumps(points),quote=True)+'"><img src="/online/inline-images/'+image*32+'/"><figcaption>'+escape(title)+'</figcaption></figure>'
    def test_map_roundtrip_and_escaping(self):
        point=self.point(title='<script>not executable</script>',description='A "quote" & a new line\nSecond line',imageSrc='/online/inline-images/'+'b'*32+'/',mediaKind='video',mediaSrc='/online/inline-media/'+'c'*32+'/mp4/')
        html=self.figure([point])
        result=sanitize(html);self.assertIn('data-sunny-map="1"',result);self.assertIn('&lt;script&gt;',result);self.assertNotIn('<script>',result);self.assertEqual(sanitize(result),result)
        self.assertIn('data-map-points',str(render_body(MARKER+html)))
        self.assertNotIn('onclick',sanitize(html.replace('<figure ','<figure onclick="bad()" ')))
    def test_invalid_coordinates_duplicates_and_bounds(self):
        values=[self.point(),self.point(id='same-number'),self.point(number=2),self.point(id='nan',number=3,x=float('nan')),self.point(id='outside',number=4,y=101),self.point(id='bool',number=True),self.point(id='decimal',number=1.2),self.point(id='no-title',number=5,title=None),self.point(id='x-bool',number=6,x=True)]
        self.assertEqual(len(clean_points(json.dumps(values))),1)
        self.assertEqual(clean_points('not json'),[]);self.assertEqual(clean_points('{}'),[]);self.assertEqual(clean_points(' '*600001),[])
        many=[self.point(id=str(i),number=i+1) for i in range(120)]
        self.assertEqual(len(clean_points(json.dumps(many))),100)
    def test_external_sources_and_extra_fields_are_removed(self):
        point=clean_points(json.dumps([self.point(imageSrc='https://tracker.test/a.png',mediaKind='video',mediaSrc='javascript:bad()',onclick='bad()')]))[0]
        for name in ['imageSrc','mediaKind','mediaSrc','onclick']:self.assertNotIn(name,point)
        valid=clean_points(json.dumps([self.point(mediaKind='audio',mediaSrc='/online/inline-media/'+'d'*32+'/wav/')]))[0]
        self.assertEqual(valid['mediaKind'],'audio')
        invalid=clean_points(json.dumps([self.point(mediaKind='audio',mediaSrc='/online/inline-media/'+'d'*32+'/mp4/')]))[0]
        self.assertNotIn('mediaSrc',invalid)
    def test_service_and_language_content_stays_independent(self):
        one=Service(body=MARKER+self.figure([self.point()],title='Ký Ức'),body_en=MARKER+self.figure([self.point(title='English area')],title='Memories'))
        two=Service(body=MARKER+self.figure([self.point(title='Vin area')],title='VinWonders',image='f'),body_en='Separate English article')
        self.assertIn('Memories',localized(one,'en').body)
        self.assertNotIn('VinWonders',localized(one,'en').body)
        self.assertEqual(localized(two,'en').body,'Separate English article')
        self.assertIn('Ký Ức',localized(one,'vi').body)
