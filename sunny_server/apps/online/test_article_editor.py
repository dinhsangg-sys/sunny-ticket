from io import BytesIO
from tempfile import TemporaryDirectory
from django.test import TestCase, override_settings, Client
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from .models import Article
from .admin import ArticleForm
from .richtext import MARKER


class ArticleEditorTests(TestCase):
    def setUp(self):
        self.editor = get_user_model().objects.create_user('story-editor', password='test', is_staff=True)
        self.editor.user_permissions.add(*Permission.objects.filter(content_type__app_label='online', codename__in=['add_article', 'change_article', 'view_article']))
        self.client.force_login(self.editor)
        self.article = Article.objects.create(title='Hội An', slug='hoi-an', summary='Intro', body='Bài cũ\nDòng hai', published=True)

    def test_admin_has_both_rich_editors_and_formatting(self):
        response = self.client.get(f'/admin/online/article/{self.article.pk}/change/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="sunny-editor"', count=2)
        for command in ('bold', 'italic', 'insertUnorderedList'):
            self.assertContains(response, 'data-command="'+command+'"')
        self.assertContains(response, 'service_editor.js')
        self.assertContains(response, 'Bài cũ')

    def test_save_rich_content_and_strip_unsafe_attributes(self):
        data={'title':'Hội An','slug':'hoi-an','summary':'Intro','body':MARKER+'<h2>Heading</h2><p><strong>Bold</strong><em>Italic</em><img src="/online/inline-images/'+'a'*32+'/" onerror="bad()"></p>', 'body_en':MARKER+'<p><strong>English</strong><a href="javascript:bad()">Link</a></p>', 'published':'on'}
        form=ArticleForm(data=data,instance=self.article)
        self.assertTrue(form.is_valid(),form.errors)
        form.save()
        self.assertNotIn('onerror',self.article.body)
        self.assertNotIn('javascript:',self.article.body_en)
        response=self.client.get('/stories/hoi-an/?lang=vi')
        self.assertContains(response,'<strong>Bold</strong>',html=False)
        self.assertContains(response,'<em>Italic</em>',html=False)
        response=self.client.get('/stories/hoi-an/?lang=en')
        self.assertContains(response,'<strong>English</strong>',html=False)
        self.assertNotContains(response,'<strong>Bold</strong>',html=False)

    def test_old_plain_text_still_escaped(self):
        self.article.body='Old <script>bad()</script>\nSecond line';self.article.save()
        response=self.client.get('/stories/hoi-an/?lang=vi')
        self.assertContains(response,'&lt;script&gt;bad()&lt;/script&gt;')
        self.assertNotContains(response,'<script>bad()</script>')

    def test_article_only_permission_can_upload_but_not_edit_services(self):
        with TemporaryDirectory() as folder, override_settings(MEDIA_ROOT=folder):
            output=BytesIO();Image.new('RGB',(10,10)).save(output,'PNG')
            def photo():return SimpleUploadedFile('story.png',output.getvalue(),content_type='image/png')
            self.assertEqual(self.client.post('/online/editor/upload/',{'image':photo()}).status_code,200)
            clip=SimpleUploadedFile('clip.mp4',b'\x00\x00\x00\x18ftypisom'+b'x'*30)
            self.assertEqual(self.client.post('/online/editor/upload-media/',{'kind':'video','media':clip}).status_code,200)
            checked=Client(enforce_csrf_checks=True);checked.force_login(self.editor)
            self.assertEqual(checked.post('/online/editor/upload/',{'image':photo()}).status_code,403)
            self.assertEqual(self.client.get('/admin/online/service/add/').status_code,403)
            self.client.logout()
            self.assertEqual(self.client.post('/online/editor/upload/',{'image':photo()}).status_code,403)
