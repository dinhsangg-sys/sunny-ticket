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
 function areaGallery(figure,title){
  if(!figure.dataset.mapPoint)return false;let images=[];try{images=JSON.parse(figure.dataset.areaImages||'[]')}catch{}if(!Array.isArray(images))return false;images=images.filter(src=>typeof src==='string'&&/^\/online\/inline-images\/[0-9a-f]{32}\/$/.test(src)).slice(0,10);if(!images.length)return false;
  const frame=document.createElement('div');frame.className='sunny-area-gallery';frame.setAttribute('role','region');frame.setAttribute('aria-label',english()?'Area photos':'Ảnh khu vực');const image=document.createElement('img');image.className='sunny-image-large';image.draggable=false;frame.append(image);let index=0;
  const counter=document.createElement('span');counter.className='sunny-area-gallery-counter';counter.setAttribute('aria-live','polite');
  function show(next){index=(next+images.length)%images.length;image.src=images[index];image.alt=title+' — '+(index+1)+' / '+images.length;counter.textContent=(index+1)+' / '+images.length}
  if(images.length>1){frame.tabIndex=0;for(const [delta,label,symbol] of [[-1,english()?'Previous photo':'Ảnh trước','‹'],[1,english()?'Next photo':'Ảnh tiếp theo','›']]){const control=document.createElement('button');control.type='button';control.className='sunny-area-gallery-arrow '+(delta<0?'previous':'next');control.textContent=symbol;control.setAttribute('aria-label',label);control.onclick=()=>show(index+delta);frame.append(control)}frame.append(counter);frame.addEventListener('keydown',event=>{if(event.key==='ArrowLeft'||event.key==='ArrowRight'){event.preventDefault();show(index+(event.key==='ArrowLeft'?-1:1))}});let start=null;frame.addEventListener('pointerdown',event=>{if(event.pointerType!=='mouse'&&!event.target.closest('button'))start={x:event.clientX,y:event.clientY,id:event.pointerId}});frame.addEventListener('pointerup',event=>{if(!start||start.id!==event.pointerId)return;const dx=event.clientX-start.x,dy=event.clientY-start.y;start=null;if(Math.abs(dx)>40&&Math.abs(dx)>Math.abs(dy)*1.3)show(index+(dx<0?1:-1))});frame.addEventListener('pointercancel',()=>start=null)}
  show(0);media.append(frame);return true;
 }
 function open(figure,button){
  const image=figure.querySelector('img'),kind=mediaKind(figure);if(!image&&!kind&&!figure.dataset.mapPoint)return;if(!dialog)build();stop();opener=button;
  const title=(english()&&figure.dataset.titleEn||figure.dataset.title)||image?.alt||(english()?'Experience details':'Chi tiết trải nghiệm');dialog.querySelector('h2').textContent=title;
  const description=dialog.querySelector('.sunny-image-description');description.textContent=(english()&&figure.dataset.descriptionEn||figure.dataset.description)||'';
  const hasGallery=areaGallery(figure,title);
  if(kind){
   if(kind==='audio'&&image&&!hasGallery){const poster=image.cloneNode(true);poster.className='sunny-image-large';media.append(poster)}
   const player=document.createElement(kind);player.controls=true;player.preload='none';player.setAttribute('aria-label',title);player.className='sunny-popup-player';
   if(kind==='video'){player.playsInline=true;player.setAttribute('playsinline','');if(image)player.poster=image.src}
   player.src=figure.dataset.mediaSrc;
   const note=document.createElement('p');note.className='sunny-player-message';note.setAttribute('role','status');player.addEventListener('error',()=>{note.textContent=english()?'Cannot play this file. You can download it below.':'Chưa phát được tệp này. Anh/chị có thể tải tệp bên dưới.'});
   const download=document.createElement('a');download.href=figure.dataset.mediaSrc;download.download='';download.className='sunny-media-download';download.textContent=english()?'Download file ↗':'Tải tệp ↗';media.append(player,note,download);
  }else if(image&&!hasGallery){const large=image.cloneNode(true);large.className='sunny-image-large';large.alt=title;media.append(large)}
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
