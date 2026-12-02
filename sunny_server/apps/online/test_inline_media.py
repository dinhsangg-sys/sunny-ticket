from io import BytesIO
from tempfile import TemporaryDirectory
from unittest.mock import patch
import wave
from django.test import TestCase,override_settings,Client
from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from .richtext import sanitize,MARKER,render_body

MP4=b'\x00\x00\x00\x18ftypisom\x00\x00\x00\x00isommp42'+b'x'*100

class InlineMediaTests(TestCase):
    def setUp(self):
        self.folder=TemporaryDirectory();self.addCleanup(self.folder.cleanup)
        self.settings_override=override_settings(MEDIA_ROOT=self.folder.name)
        self.settings_override.enable();self.addCleanup(self.settings_override.disable)
        self.editor=get_user_model().objects.create_user('media-editor',password='test',role='operator')
        self.editor.user_permissions.add(Permission.objects.get(content_type__app_label='online',codename='change_service'))
    def upload(self,kind='video',name='clip.mp4',data=MP4):
        return self.client.post('/online/editor/upload-media/',{'kind':kind,'media':SimpleUploadedFile(name,data)})
    def test_permission_csrf_and_upload_validation(self):
        self.assertEqual(self.upload().status_code,403)
        self.client.force_login(self.editor)
        checked=Client(enforce_csrf_checks=True);checked.force_login(self.editor)
        self.assertEqual(checked.post('/online/editor/upload-media/').status_code,403)
        for kind,name,data in [('video','clip.svg',b'<svg/>'),('audio','clip.mp4',MP4),('video','clip.mp4',b'not video'),('audio','clip.mp3',b'not audio'),('video','a.mp4',b'\0\0\0\x18ftypavif'+b'x'*30)]:
            self.assertEqual(self.upload(kind,name,data).status_code,400)
        with patch('apps.online.inline_media.LIMITS',{'video':10,'audio':10}):self.assertEqual(self.upload().status_code,400)
        result=self.upload();self.assertEqual(result.status_code,200)
        self.assertEqual(result.json()['kind'],'video')
        self.assertNotIn('clip',result.json()['url'])
    def test_audio_formats(self):
        self.client.force_login(self.editor)
        output=BytesIO()
        with wave.open(output,'wb') as sound:sound.setnchannels(1);sound.setsampwidth(2);sound.setframerate(8000);sound.writeframes(b'\0\0'*800)
        for name,data in [('clip.mp3',b'ID3'+b'\0'*40),('clip.m4a',MP4),('clip.wav',output.getvalue())]:
            response=self.upload('audio',name,data);self.assertEqual(response.status_code,200);self.assertEqual(response.json()['kind'],'audio')
    def test_public_full_head_and_byte_ranges(self):
        self.client.force_login(self.editor);url=self.upload().json()['url'];self.client.logout()
        response=self.client.get(url);self.assertEqual(response.status_code,200);self.assertEqual(b''.join(response.streaming_content),MP4);response.close()
        response=self.client.head(url);self.assertEqual(response['Content-Length'],str(len(MP4)));self.assertEqual(response['Accept-Ranges'],'bytes');self.assertEqual(response.content,b'')
        for header,start,end in [('bytes=0-1',0,1),('bytes=8-',8,len(MP4)-1),('bytes=-10',len(MP4)-10,len(MP4)-1),('bytes=0-9999',0,len(MP4)-1)]:
            response=self.client.get(url,HTTP_RANGE=header);self.assertEqual(response.status_code,206);self.assertEqual(response['Content-Type'],'video/mp4');self.assertEqual(response['X-Content-Type-Options'],'nosniff');self.assertEqual(response['Content-Range'],f'bytes {start}-{end}/{len(MP4)}');self.assertEqual(b''.join(response.streaming_content),MP4[start:end+1]);response.close()
        for header in ['bytes=9999-','bytes=10-1','bytes=-0','bytes=0-1,4-5','garbage','bytes='+'9'*5000+'-']:
            response=self.client.get(url,HTTP_RANGE=header);self.assertEqual(response.status_code,416);self.assertEqual(response['Content-Range'],'bytes */'+str(len(MP4)))
        self.assertEqual(self.client.get('/online/inline-media/'+'a'*32+'/exe/').status_code,404)
        self.assertEqual(self.client.post(url).status_code,405)
    def test_media_markup_is_allowlisted(self):
        path='/online/inline-media/'+'a'*32+'/mp4/'
        html='<figure data-sunny-image-detail="1" data-media-kind="video" data-media-src="'+path+'" onclick="bad()"><figcaption>Video</figcaption></figure>'
        safe=sanitize(html);self.assertIn('data-media-src="'+path+'"',safe);self.assertNotIn('onclick',safe)
        self.assertEqual(sanitize(safe),safe)
        for invalid in ['javascript:bad()','https://tracker.test/a.mp4','//tracker.test/a.mp4']:
            self.assertNotIn('data-media-src',sanitize(html.replace(path,invalid)))
        self.assertNotIn('data-media-src',sanitize(html.replace('data-media-kind="video"','data-media-kind="audio"')))
        self.assertNotIn('<video',render_body(MARKER+'<video src="javascript:bad()" autoplay></video>'))
