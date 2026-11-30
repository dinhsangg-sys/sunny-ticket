from io import BytesIO
from tempfile import TemporaryDirectory
from django.test import TestCase,override_settings
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from .richtext import render_body,MARKER
from .admin import ServiceForm

class RichTextTests(TestCase):
    def test_old_text_and_rich_html_are_safe(self):
        self.assertIn('&lt;script&gt;',render_body('Old <script>alert(1)</script>'))
        result=render_body(MARKER+'<h2>Title</h2><p onclick="bad()">Text</p><script>bad()</script><a href="javascript:bad()">link</a><img src="https://tracker.test/a">')
        self.assertIn('<h2>Title</h2>',result)
        for forbidden in ['onclick','<script','javascript:','tracker.test']:self.assertNotIn(forbidden,result)
    def test_widget_and_image_upload(self):
        self.assertIn('sunny-editor',str(ServiceForm()['body']))
        self.assertEqual(self.client.post('/online/editor/upload/').status_code,403)
        user=get_user_model().objects.create_superuser('editor','editor@example.com','testpass')
        self.client.force_login(user)
        self.assertEqual(self.client.post('/online/editor/upload/',{'image':SimpleUploadedFile('x.svg',b'<svg/>')}).status_code,400)
        image=BytesIO();Image.new('RGB',(10,10)).save(image,'PNG')
        with TemporaryDirectory() as directory,override_settings(MEDIA_ROOT=directory):
            response=self.client.post('/online/editor/upload/',{'image':SimpleUploadedFile('x.png',image.getvalue(),content_type='image/png')})
            self.assertEqual(response.status_code,200)
            url=response.json()['url'];self.client.logout()
            response=self.client.get(url);self.assertEqual(response.status_code,200);response.close()
            self.assertIn(url,render_body(MARKER+'<img src="'+url+'" onerror="bad()">'))

    def test_image_popup_metadata_is_preserved_and_escaped(self):
        from html import escape
        from .richtext import sanitize
        title='Màn 1: <Sinh Mệnh> "quoted"'
        description='First line\n<script>alert(1)</script> & detail'
        value='<figure data-sunny-image-detail="1" data-title="'+escape(title,quote=True)+'" data-description="'+escape(description,quote=True)+'" onclick="bad()"><img src="/online/inline-images/'+'a'*32+'/" onerror="bad()"><figcaption>Title</figcaption></figure>'
        result=sanitize(value)
        self.assertIn('data-sunny-image-detail="1"',result)
        self.assertIn('&lt;script&gt;',result)
        self.assertNotIn('onclick',result);self.assertNotIn('onerror',result)
        self.assertEqual(sanitize(result),result)
        self.assertNotIn('data-description',sanitize('<div data-description="private">text</div>'))
        self.assertNotIn('data-description',sanitize('<figure data-description="private">text</figure>'))
        self.assertIn('data-title="'+'a'*200+'"',sanitize('<figure data-sunny-image-detail="1" data-title="'+'a'*250+'">'))

    def test_english_inherits_missing_popup_without_losing_english_text(self):
        from .language import localized
        from .models import Service
        from .richtext import popup_figures,english_body_with_shared_popups
        card=MARKER+'<figure data-sunny-image-detail="1" data-title="Sinh Mệnh" data-description="Tiếng Việt" data-title-en="Life" data-description-en="English description"><img src="/online/inline-images/'+'b'*32+'/" alt="Sinh Mệnh"></figure>'
        service=Service(body=card,body_en='Existing English article')
        result=localized(service,'en').body
        self.assertIn('Existing English article',result)
        self.assertIn('data-title-en="Life"',result)
        self.assertEqual(len(popup_figures(result)),1)
        self.assertEqual(localized(service,'vi').body,card)
        self.assertEqual(service.body_en,'Existing English article')
        self.assertEqual(english_body_with_shared_popups(card,result),result)
        ordinary=MARKER+'<p>English intro</p><img src="/online/inline-images/'+'b'*32+'/" alt="Old English image">'
        self.assertEqual(str(render_body(english_body_with_shared_popups(card,ordinary))).count('<img '),1)
        self.assertIn('English intro',english_body_with_shared_popups(card,ordinary))
        explicit=card.replace('Sinh Mệnh','Manual English').replace('English description','Manual description')
        self.assertEqual(english_body_with_shared_popups(card,explicit),explicit)
        self.assertEqual(english_body_with_shared_popups(card,''),card)
