(() => {
 const en=()=>document.documentElement.lang.startsWith('en');
 const imagePath=value=>/^\/online\/inline-images\/[0-9a-f]{32}\/$/.test(value||'');
 function pointsOf(figure){
  try{return JSON.parse(figure.dataset.mapPoints||'[]').filter(p=>p&&Number.isFinite(p.x)&&Number.isFinite(p.y)&&p.x>=0&&p.x<=100&&p.y>=0&&p.y<=100&&Number.isInteger(p.number)&&p.number>=1&&p.number<=999).slice(0,100)}catch{return []}
 }
 function button(label,action){const b=document.createElement('button');b.type='button';b.textContent=label;b.onclick=action;return b}
 function showPoint(point,opener){
  const figure=document.createElement('figure');figure.dataset.mapPoint='1';
  figure.dataset.title=point.title||'';figure.dataset.titleEn=point.titleEn||'';figure.dataset.description=point.description||'';figure.dataset.descriptionEn=point.descriptionEn||'';
  if(imagePath(point.imageSrc)){const image=document.createElement('img');image.src=point.imageSrc;image.alt=(en()&&point.titleEn)||point.title||'';figure.append(image)}
  figure.dataset.areaImages=JSON.stringify(Array.isArray(point.images)?point.images.filter(imagePath).slice(0,10):imagePath(point.imageSrc)?[point.imageSrc]:[]);
  figure.dataset.mediaKind=point.mediaKind||'';figure.dataset.mediaSrc=point.mediaSrc||'';
  document.dispatchEvent(new CustomEvent('sunny:open-popup',{detail:{figure,opener}}));
 }
 function build(figure,full=false){
  const source=figure.querySelector('img');if(!source||!imagePath(source.getAttribute('src')))return;
  const points=pointsOf(figure),title=(en()&&figure.dataset.mapTitleEn)||figure.dataset.mapTitle||(en()?'Experience map':'Bản đồ trải nghiệm');
  const image=source.cloneNode(true);image.alt=title;image.draggable=false;image.loading='lazy';
  figure.classList.add('sunny-interactive-map');if(full)figure.classList.add('sunny-map-fullscreen');figure.replaceChildren();
  const heading=document.createElement('figcaption');heading.textContent=title;heading.className='sunny-map-heading';
  const controls=document.createElement('div');controls.className='sunny-map-controls';
  const viewport=document.createElement('div');viewport.className='sunny-map-viewport';viewport.tabIndex=0;viewport.setAttribute('role','region');viewport.setAttribute('aria-label',title);
  const stage=document.createElement('div');stage.className='sunny-map-stage';stage.append(image);viewport.append(stage);
  const hint=document.createElement('p');hint.className='sunny-map-hint';hint.textContent=en()?'Select a number to explore. Zoom in, then drag the map.':'Bấm số để xem giới thiệu. Phóng to rồi kéo bản đồ để di chuyển.';
  const list=document.createElement('div');list.className='sunny-map-place-list';list.setAttribute('aria-label',en()?'Map areas':'Danh sách khu vực');
  const pins=[];let zoom=1,x=0,y=0,drag=null;
  function measure(){const w=viewport.clientWidth,h=image.naturalWidth?w*image.naturalHeight/image.naturalWidth:w*.5;if(!full)viewport.style.height=Math.max(160,Math.min(380,h))+'px';return {w,h,viewH:viewport.clientHeight}}
  function draw(){const {w,h,viewH}=measure();x=Math.max(w-w*zoom,Math.min(0,x));y=h*zoom<=viewH?(viewH-h*zoom)/2:Math.max(viewH-h*zoom,Math.min(0,y));stage.style.transform=`translate(${x}px,${y}px) scale(${zoom})`;stage.style.setProperty('--map-pin-scale',1/zoom);viewport.style.touchAction=zoom>1?'none':'pan-y';minus.disabled=zoom<=1;plus.disabled=zoom>=5;scale.textContent=Math.round(zoom*100)+'%'}
  function changeZoom(value){const {w,viewH}=measure(),next=Math.max(1,Math.min(5,value));x=w/2-(w/2-x)/zoom*next;y=viewH/2-(viewH/2-y)/zoom*next;zoom=next;draw()}
  const minus=button('−',()=>changeZoom(zoom-.5)),plus=button('+',()=>changeZoom(zoom+.5)),reset=button(en()?'Reset':'Đặt lại',()=>{zoom=1;x=0;y=0;draw()}),scale=document.createElement('span');scale.className='sunny-map-scale';scale.setAttribute('aria-live','polite');minus.setAttribute('aria-label',en()?'Zoom out':'Thu nhỏ');plus.setAttribute('aria-label',en()?'Zoom in':'Phóng to');controls.append(minus,scale,plus,reset);
  if(!full){const expand=button(en()?'Open large map ↗':'Mở bản đồ lớn ↗',()=>{
   const modal=document.createElement('dialog');modal.className='sunny-map-dialog';const close=button('×',()=>modal.close());close.className='sunny-map-modal-close';close.setAttribute('aria-label',en()?'Close map':'Đóng bản đồ');const copy=figure.cloneNode(true);modal.append(close,copy);document.body.append(modal);const old=document.body.style.overflow;document.body.style.overflow='hidden';build(copy,true);modal.addEventListener('close',()=>{document.body.style.overflow=old;modal.remove();expand.focus({preventScroll:true})},{once:true});modal.showModal();
  });controls.append(expand)}
  for(const point of points){
   const name=(en()&&point.titleEn)||point.title||String(point.number);
   const pin=button(String(point.number),()=>showPoint(point,pin));pin.className='sunny-map-pin';pin.style.left=point.x+'%';pin.style.top=point.y+'%';pin.setAttribute('aria-label',point.number+'. '+name);pin.setAttribute('aria-haspopup','dialog');stage.append(pin);pins.push(pin);
   const item=button(point.number+'. '+name,()=>showPoint(point,item));item.setAttribute('aria-haspopup','dialog');list.append(item);
  }
  viewport.addEventListener('pointerdown',event=>{if(zoom<=1||event.button!==0||event.target.closest('button'))return;drag={id:event.pointerId,startX:event.clientX,startY:event.clientY,x,y};viewport.setPointerCapture(event.pointerId);viewport.classList.add('is-dragging')});
  viewport.addEventListener('pointermove',event=>{if(!drag||drag.id!==event.pointerId)return;event.preventDefault();x=drag.x+event.clientX-drag.startX;y=drag.y+event.clientY-drag.startY;draw()});
  for(const name of ['pointerup','pointercancel','lostpointercapture'])viewport.addEventListener(name,()=>{drag=null;viewport.classList.remove('is-dragging')});
  viewport.addEventListener('keydown',event=>{if(event.target!==viewport)return;const moves={ArrowLeft:[30,0],ArrowRight:[-30,0],ArrowUp:[0,30],ArrowDown:[0,-30]};if(moves[event.key]&&zoom>1){event.preventDefault();x+=moves[event.key][0];y+=moves[event.key][1];draw()}else if(['+','=','-','0'].includes(event.key)){event.preventDefault();if(event.key==='0'){zoom=1;x=0;y=0;draw()}else changeZoom(zoom+(event.key==='-'?-.5:.5))}});
  figure.append(heading,controls,viewport,hint,list);image.addEventListener('load',draw);draw();
  const resize=new ResizeObserver(()=>{if(!figure.isConnected){resize.disconnect();return}draw()});resize.observe(viewport);
 }
 function enhance(){document.querySelectorAll('.prose figure[data-sunny-map="1"],.sunny-preview figure[data-sunny-map="1"]').forEach(figure=>{if(!figure.classList.contains('sunny-interactive-map'))build(figure)})}
 function start(){enhance();new MutationObserver(enhance).observe(document.body,{childList:true,subtree:true})}
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
})();
