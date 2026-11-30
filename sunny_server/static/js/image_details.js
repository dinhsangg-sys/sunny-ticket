(() => {
 let dialog,opener,oldOverflow;
 const english=()=>document.documentElement.lang.startsWith('en');
 function build(){
  dialog=document.createElement('dialog');dialog.className='sunny-image-details';dialog.setAttribute('aria-labelledby','sunny-image-popup-title');
  const close=document.createElement('button');close.type='button';close.className='sunny-image-close';close.textContent='×';close.setAttribute('aria-label',english()?'Close':'Đóng');
  const copy=document.createElement('div');copy.className='sunny-image-copy';
  const title=document.createElement('h2');title.id='sunny-image-popup-title';
  const description=document.createElement('div');description.className='sunny-image-description';description.tabIndex=0;
  copy.append(title,description);const image=document.createElement('img');image.className='sunny-image-large';image.alt='';
  dialog.append(close,copy,image);document.body.append(dialog);
  close.onclick=()=>dialog.close();dialog.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close()}});
  dialog.addEventListener('close',()=>{document.body.style.overflow=oldOverflow;opener?.focus({preventScroll:true});image.removeAttribute('src')});
 }
 function open(figure,button){
  const image=figure.querySelector('img');if(!image)return;if(!dialog)build();opener=button;
  dialog.querySelector('h2').textContent=(english()&&figure.dataset.titleEn||figure.dataset.title)||image.alt||(english()?'Experience details':'Chi tiết trải nghiệm');
  const description=dialog.querySelector('.sunny-image-description');description.textContent=(english()&&figure.dataset.descriptionEn||figure.dataset.description)||'';
  const large=dialog.querySelector('.sunny-image-large');large.src=image.src;large.alt=(english()&&figure.dataset.titleEn)||image.alt||figure.dataset.title||'';
  oldOverflow=document.body.style.overflow;document.body.style.overflow='hidden';dialog.showModal();dialog.scrollTop=0;description.scrollTop=0;
 }
 function enhance(){document.querySelectorAll('.prose figure[data-sunny-image-detail="1"],.sunny-preview figure[data-sunny-image-detail="1"]').forEach(figure=>{
  if(figure.querySelector('.sunny-image-trigger'))return;const image=figure.querySelector('img');if(!image)return;
  const button=document.createElement('button');button.type='button';button.className='sunny-image-trigger';
  const title=(english()&&figure.dataset.titleEn||figure.dataset.title)||image.alt||(english()?'View details':'Xem chi tiết');image.alt=title;button.setAttribute('aria-label',title+' — '+(english()?'View details':'Xem chi tiết'));button.setAttribute('aria-haspopup','dialog');
  const label=document.createElement('span');label.className='sunny-image-card-title';label.textContent=title;
  const hint=document.createElement('small');hint.textContent=english()?'View details ↗':'Xem chi tiết ↗';button.append(image,label,hint);figure.replaceChildren(button);button.onclick=()=>open(figure,button);
 })}
 function start(){enhance();new MutationObserver(enhance).observe(document.body,{childList:true,subtree:true})}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
