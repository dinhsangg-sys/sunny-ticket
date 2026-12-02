(() => {
 let dialog,opener,oldOverflow,media;
 const english=()=>document.documentElement.lang.startsWith('en');
 const mediaKind=figure=>{const kind=figure.dataset.mediaKind,src=figure.dataset.mediaSrc||'';return /^\/online\/inline-media\/[0-9a-f]{32}\/(mp4|mp3|m4a|wav)\/$/.test(src)&&((kind==='video'&&src.endsWith('/mp4/'))||(kind==='audio'&&!src.endsWith('/mp4/')))?kind:''};
 function stop(){if(!media)return;for(const player of media.querySelectorAll('video,audio')){player.pause();player.removeAttribute('src');player.load()}media.replaceChildren()}
 function build(){
  dialog=document.createElement('dialog');dialog.className='sunny-image-details';dialog.setAttribute('aria-labelledby','sunny-image-popup-title');
  const close=document.createElement('button');close.type='button';close.className='sunny-image-close';close.textContent='×';close.setAttribute('aria-label',english()?'Close':'Đóng');
  const copy=document.createElement('div');copy.className='sunny-image-copy';const title=document.createElement('h2');title.id='sunny-image-popup-title';const description=document.createElement('div');description.className='sunny-image-description';description.tabIndex=0;copy.append(title,description);
  media=document.createElement('div');media.className='sunny-popup-media';dialog.append(close,copy,media);document.body.append(dialog);
  close.onclick=()=>{stop();dialog.close()};dialog.addEventListener('cancel',stop);dialog.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom){stop();dialog.close()}}});
  dialog.addEventListener('close',()=>{stop();document.body.style.overflow=oldOverflow;opener?.focus({preventScroll:true})});
 }
 function open(figure,button){
  const image=figure.querySelector('img'),kind=mediaKind(figure);if(!image&&!kind&&!figure.dataset.mapPoint)return;if(!dialog)build();stop();opener=button;
  const title=(english()&&figure.dataset.titleEn||figure.dataset.title)||image?.alt||(english()?'Experience details':'Chi tiết trải nghiệm');dialog.querySelector('h2').textContent=title;
  const description=dialog.querySelector('.sunny-image-description');description.textContent=(english()&&figure.dataset.descriptionEn||figure.dataset.description)||'';
  if(kind){
   if(kind==='audio'&&image){const poster=image.cloneNode(true);poster.className='sunny-image-large';media.append(poster)}
   const player=document.createElement(kind);player.controls=true;player.preload='none';player.setAttribute('aria-label',title);player.className='sunny-popup-player';
   if(kind==='video'){player.playsInline=true;player.setAttribute('playsinline','');if(image)player.poster=image.src}
   player.src=figure.dataset.mediaSrc;
   const note=document.createElement('p');note.className='sunny-player-message';note.setAttribute('role','status');player.addEventListener('error',()=>{note.textContent=english()?'Cannot play this file. You can download it below.':'Chưa phát được tệp này. Anh/chị có thể tải tệp bên dưới.'});
   const download=document.createElement('a');download.href=figure.dataset.mediaSrc;download.download='';download.className='sunny-media-download';download.textContent=english()?'Download file ↗':'Tải tệp ↗';media.append(player,note,download);
  }else if(image){const large=image.cloneNode(true);large.className='sunny-image-large';large.alt=title;media.append(large)}
  oldOverflow=document.body.style.overflow;document.body.style.overflow='hidden';dialog.showModal();dialog.scrollTop=0;description.scrollTop=0;
 }
 function enhance(){document.querySelectorAll('.prose figure[data-sunny-image-detail="1"],.sunny-preview figure[data-sunny-image-detail="1"]').forEach(figure=>{
  if(figure.querySelector('.sunny-image-trigger'))return;const image=figure.querySelector('img'),kind=mediaKind(figure);if(!image&&!kind)return;
  const button=document.createElement('button');button.type='button';button.className='sunny-image-trigger';const title=(english()&&figure.dataset.titleEn||figure.dataset.title)||image?.alt||(english()?'View details':'Xem chi tiết');
  button.setAttribute('aria-label',title+' — '+(english()?'View details':'Xem chi tiết'));button.setAttribute('aria-haspopup','dialog');
  if(image){image.alt=title;button.append(image)}else{const placeholder=document.createElement('span');placeholder.className='sunny-media-placeholder';placeholder.textContent=kind==='video'?'▶':'♫';placeholder.setAttribute('aria-hidden','true');button.append(placeholder)}
  const label=document.createElement('span');label.className='sunny-image-card-title';label.textContent=title;
  const hint=document.createElement('small');hint.textContent=kind==='video'?(english()?'Watch video ↗':'Xem video ↗'):kind==='audio'?(english()?'Listen ↗':'Nghe giới thiệu ↗'):(english()?'View details ↗':'Xem chi tiết ↗');button.append(label,hint);figure.replaceChildren(button);button.onclick=()=>open(figure,button);
 })}
 document.addEventListener('sunny:open-popup',event=>{const detail=event.detail;if(detail?.figure instanceof HTMLElement&&detail?.opener instanceof HTMLElement)open(detail.figure,detail.opener)});
 function start(){enhance();new MutationObserver(enhance).observe(document.body,{childList:true,subtree:true})}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
