document.addEventListener('DOMContentLoaded',()=>{
 const imagePath=value=>/^\/online\/inline-images\/[0-9a-f]{32}\/$/.test(value||'');
 function element(tag,text,className){const node=document.createElement(tag);if(text)node.textContent=text;if(className)node.className=className;return node}
 function button(text,action){const node=element('button',text);node.type='button';node.onclick=action;return node}
 function field(label,type='text'){const wrapper=element('label',label),input=element(type==='textarea'?'textarea':type==='select'?'select':'input');if(input.tagName==='INPUT')input.type=type;wrapper.append(input);return {wrapper,input}}
 for(const root of document.querySelectorAll('.sunny-editor')){
  const box=root.querySelector('.sunny-editable'),status=root.querySelector('.sunny-editor-status');let selectedMap=null,draft,selectedId='',original=null,busy=false;
  const modal=element('dialog',null,'sunny-map-editor');modal.setAttribute('aria-label','Thiết lập bản đồ tương tác');
  const heading=element('h2','Bản đồ tương tác trong bài dịch vụ'),title=field('Tên bản đồ'),titleEn=field('Tên bản đồ tiếng Anh (không bắt buộc)');title.input.maxLength=200;titleEn.input.maxLength=200;
  const top=element('div',null,'sunny-map-editor-top'),upload=field('Ảnh bản đồ JPEG/PNG/WebP, tối đa 5 MB','file');upload.input.accept='image/jpeg,image/png,image/webp';
  const mode=field('Khi bấm lên bản đồ','select');mode.input.append(new Option('Thêm điểm mới','add'),new Option('Di chuyển điểm đang chọn','move'));
  const grid=element('div',null,'sunny-map-editor-grid'),left=element('div'),canvas=element('div',null,'sunny-map-editor-canvas'),mapImage=element('img');mapImage.alt='Ảnh bản đồ đang thiết lập';mapImage.draggable=false;canvas.append(mapImage);
  const pointList=element('div',null,'sunny-map-editor-point-list'),note=element('p','Bấm trên ảnh để đặt điểm; bấm số để sửa. Tọa độ được lưu theo tỷ lệ ảnh.','sunny-map-editor-status');left.append(canvas,note,pointList);
  const panel=element('div'),number=field('Số điểm','number'),pointTitle=field('Tên khu vực'),description=field('Mô tả khu vực (có thể để trống nếu dùng hình/video/âm thanh)','textarea');number.input.min=1;number.input.max=999;pointTitle.input.maxLength=200;description.input.maxLength=10000;
  const translations=element('details'),translationSummary=element('summary','Nội dung điểm bằng tiếng Anh'),pointTitleEn=field('English area title'),descriptionEn=field('English description','textarea');pointTitleEn.input.maxLength=200;descriptionEn.input.maxLength=10000;translations.append(translationSummary,pointTitleEn.wrapper,descriptionEn.wrapper);
  const photo=field('Ảnh giới thiệu khu vực (không bắt buộc)','file');photo.input.accept='image/jpeg,image/png,image/webp';const photoStatus=element('p',null,'sunny-map-editor-status');
  const mediaKind=field('Video / âm thanh của khu vực','select');mediaKind.input.append(new Option('Không dùng',''),new Option('Video MP4 (tối đa 50 MB)','video'),new Option('Âm thanh MP3/M4A/WAV (tối đa 20 MB)','audio'));
  const mediaFile=field('Chọn tệp','file'),mediaStatus=element('p',null,'sunny-map-editor-status');mediaFile.wrapper.hidden=true;
  const removePhoto=button('Bỏ ảnh khu vực',()=>{const point=current();if(point){delete point.imageSrc;photoStatus.textContent='Đã bỏ ảnh khỏi điểm. Bấm Lưu bản đồ để áp dụng.'}});
  const removePoint=button('Xóa điểm đang chọn',()=>{if(!current())return;draft.points=draft.points.filter(p=>p.id!==selectedId);selectedId=draft.points[0]?.id||'';fillPoint();renderPoints()});
  panel.append(number.wrapper,pointTitle.wrapper,description.wrapper,translations,photo.wrapper,photoStatus,removePhoto,mediaKind.wrapper,mediaFile.wrapper,mediaStatus,removePoint);grid.append(left,panel);
  const message=element('p',null,'sunny-map-editor-status');message.setAttribute('role','status');const actions=element('div',null,'sunny-map-editor-actions');
  const save=button('Lưu bản đồ',()=>{
   if(busy)return;storePoint();draft.title=title.input.value.trim();draft.titleEn=titleEn.input.value.trim();
   if(!draft.title||!imagePath(draft.imageSrc)){message.textContent='Nhập tên và chọn ảnh bản đồ trước.';return}
   if(!draft.points.length){message.textContent='Bấm lên bản đồ để thêm ít nhất một điểm.';return}
   const used=new Set();for(const point of draft.points){if(!Number.isInteger(point.number)||point.number<1||point.number>999||used.has(point.number)||!point.title.trim()||(point.mediaKind&&!point.mediaSrc)){selectedId=point.id;fillPoint();renderPoints();message.textContent='Mỗi điểm cần số riêng từ 1–999, tên khu vực và tệp nếu đã chọn video/âm thanh.';return}used.add(point.number)}
   const data=JSON.stringify(draft.points);if(data.length>600000){message.textContent='Nội dung bản đồ quá dài. Hãy rút gọn phần mô tả.';return}
   const figure=element('figure');figure.dataset.sunnyMap='1';figure.dataset.mapTitle=draft.title;figure.dataset.mapTitleEn=draft.titleEn;figure.dataset.mapPoints=data;figure.contentEditable='false';
   const image=element('img');image.src=draft.imageSrc;image.alt=draft.title;figure.append(image,element('figcaption',draft.title));
   if(original&&box.contains(original)){original.replaceWith(figure);root.dispatchEvent(new Event('sunny:editor-sync'))}else root.dispatchEvent(new CustomEvent('sunny:map-insert',{detail:{figure}}));
   selectedMap=figure;modal.close();status.textContent='Đã cập nhật bản đồ. Bấm Lưu của dịch vụ để ghi bài viết.';
  });save.className='primary';const cancel=button('Hủy',()=>{if(!busy)modal.close()});actions.append(save,cancel);
  top.append(upload.wrapper,mode.wrapper);modal.append(heading,title.wrapper,titleEn.wrapper,top,grid,message,actions);document.body.append(modal);
  function current(){return draft?.points.find(p=>p.id===selectedId)}
  function lock(value){busy=value;save.disabled=value;cancel.disabled=value;upload.input.disabled=value;photo.input.disabled=value;mediaFile.input.disabled=value;removePoint.disabled=value;removePhoto.disabled=value;mode.input.disabled=value;mediaKind.input.disabled=value}
  modal.addEventListener('cancel',event=>{if(busy)event.preventDefault()});
  async function send(file,kind){
   const image=!kind,limit=image?5:kind==='video'?50:20;if(file.size>limit*1024*1024)throw Error('Tệp vượt quá '+limit+' MB.');const data=new FormData();data.append(image?'image':'media',file);if(kind)data.append('kind',kind);
   const response=await fetch(image?'/online/editor/upload/':'/online/editor/upload-media/',{method:'POST',headers:{'X-CSRFToken':document.querySelector('[name=csrfmiddlewaretoken]').value},body:data});
   if(response.status===413)throw Error('Tệp vượt giới hạn tải lên của máy chủ.');const result=await response.json().catch(()=>({}));if(!response.ok||!result.url)throw Error(result.error||'Không tải được tệp.');return result.url;
  }
  function storePoint(){const point=current();if(!point)return;point.number=Number(number.input.value);point.title=pointTitle.input.value.trim();point.description=description.input.value;point.titleEn=pointTitleEn.input.value;point.descriptionEn=descriptionEn.input.value}
  function fillPoint(){const point=current();panel.hidden=!point;if(!point)return;number.input.value=point.number;pointTitle.input.value=point.title;description.input.value=point.description||'';pointTitleEn.input.value=point.titleEn||'';descriptionEn.input.value=point.descriptionEn||'';photoStatus.textContent=point.imageSrc?'Đang có ảnh giới thiệu.':'';mediaKind.input.value=point.mediaKind||'';mediaStatus.textContent=point.mediaSrc?'Đang có tệp '+point.mediaKind+'.':'';mediaFile.wrapper.hidden=!point.mediaKind;mediaFile.input.accept=point.mediaKind==='video'?'.mp4':'.mp3,.m4a,.wav'}
  function renderPoints(){
   canvas.querySelectorAll('button').forEach(node=>node.remove());pointList.replaceChildren();
   for(const point of draft.points){const choose=()=>{if(busy)return;storePoint();selectedId=point.id;fillPoint();renderPoints()};const pin=button(String(point.number),choose);pin.className='sunny-map-pin'+(point.id===selectedId?' selected':'');pin.style.left=point.x+'%';pin.style.top=point.y+'%';pin.setAttribute('aria-label','Điểm '+point.number+': '+point.title);canvas.append(pin);const item=button(point.number+'. '+point.title,choose);if(point.id===selectedId)item.className='selected';pointList.append(item)}
  }
  for(const input of [number.input,pointTitle.input,description.input,pointTitleEn.input,descriptionEn.input])input.addEventListener('input',()=>{storePoint();renderPoints()});
  canvas.addEventListener('click',event=>{
   if(busy||event.target.closest('button')||!draft.imageSrc||!mapImage.naturalWidth)return;storePoint();const r=mapImage.getBoundingClientRect(),x=Math.max(0,Math.min(100,(event.clientX-r.left)/r.width*100)),y=Math.max(0,Math.min(100,(event.clientY-r.top)/r.height*100));
   if(mode.input.value==='move'){const point=current();if(point){point.x=x;point.y=y}else message.textContent='Chọn điểm cần di chuyển trước.'}
   else{if(draft.points.length>=100){message.textContent='Mỗi bản đồ tối đa 100 điểm.';return}let n=1;while(draft.points.some(p=>p.number===n))n++;const id=crypto.randomUUID?crypto.randomUUID().replaceAll('-',''):Array.from(crypto.getRandomValues(new Uint32Array(4)),v=>v.toString(16)).join('');const point={id,number:n,x,y,title:'Khu vực '+n,description:'',titleEn:'',descriptionEn:''};draft.points.push(point);selectedId=id}
   fillPoint();renderPoints();message.textContent=mode.input.value==='move'?'Đã di chuyển điểm.':'Đã thêm điểm. Nhập tên và nội dung giới thiệu ở bên cạnh.';
  });
  upload.input.addEventListener('change',async()=>{const file=upload.input.files[0];if(!file)return;lock(true);message.textContent='Đang tải bản đồ…';try{draft.imageSrc=await send(file);mapImage.src=draft.imageSrc;message.textContent=draft.points.length?'Đã thay ảnh. Kiểm tra lại vị trí các điểm trên ảnh mới.':'Đã tải ảnh. Bấm lên bản đồ để đặt các điểm.'}catch(error){message.textContent=error.message}finally{lock(false);upload.input.value=''}});
  photo.input.addEventListener('change',async()=>{const file=photo.input.files[0],point=current();if(!file||!point)return;lock(true);photoStatus.textContent='Đang tải ảnh…';try{point.imageSrc=await send(file);photoStatus.textContent='Đã tải ảnh khu vực.'}catch(error){photoStatus.textContent=error.message}finally{lock(false);photo.input.value=''}});
  mediaKind.input.addEventListener('change',()=>{const point=current();if(!point)return;point.mediaKind=mediaKind.input.value;delete point.mediaSrc;mediaFile.wrapper.hidden=!point.mediaKind;mediaFile.input.accept=point.mediaKind==='video'?'.mp4':'.mp3,.m4a,.wav';mediaStatus.textContent=point.mediaKind?'Chọn tệp cho khu vực này.':''});
  mediaFile.input.addEventListener('change',async()=>{const file=mediaFile.input.files[0],point=current();if(!file||!point?.mediaKind)return;lock(true);mediaStatus.textContent='Đang tải tệp…';try{point.mediaSrc=await send(file,point.mediaKind);mediaStatus.textContent='Đã tải tệp khu vực.'}catch(error){mediaStatus.textContent=error.message}finally{lock(false);mediaFile.input.value=''}});
  function read(figure){let points=[];try{const parsed=JSON.parse(figure.dataset.mapPoints||'[]');if(Array.isArray(parsed))points=parsed.slice(0,100)}catch{}return {title:figure.dataset.mapTitle||'',titleEn:figure.dataset.mapTitleEn||'',imageSrc:figure.querySelector('img')?.getAttribute('src')||'',points:JSON.parse(JSON.stringify(points))}}
  function load(){title.input.value=draft.title;titleEn.input.value=draft.titleEn;mapImage.hidden=!draft.imageSrc;if(draft.imageSrc)mapImage.src=draft.imageSrc;else mapImage.removeAttribute('src');selectedId=draft.points[0]?.id||'';mode.input.value='add';fillPoint();renderPoints()}
  function open(figure=null){root.dispatchEvent(new Event('sunny:editor-remember'));original=figure;draft=figure?read(figure):{title:'Bản đồ trải nghiệm',titleEn:'',imageSrc:'',points:[]};load();message.textContent='';modal.showModal()}
  mapImage.addEventListener('load',()=>{mapImage.hidden=false});
  root.querySelector('[data-map-create]').onclick=()=>open();root.querySelector('[data-map-edit]').onclick=()=>{if(selectedMap&&box.contains(selectedMap))open(selectedMap);else status.textContent='Bấm chọn bản đồ trong bài trước hoặc nhấp đúp vào bản đồ để sửa.'};
  for(const figure of box.querySelectorAll('figure[data-sunny-map]'))figure.contentEditable='false';
  box.addEventListener('click',event=>{const figure=event.target.closest('figure[data-sunny-map]');if(figure){selectedMap=figure;status.textContent='Đã chọn bản đồ. Bấm Sửa bản đồ hoặc nhấp đúp để thiết lập.'}});
  box.addEventListener('dblclick',event=>{const figure=event.target.closest('figure[data-sunny-map]');if(figure){event.preventDefault();open(figure)}});
  if(root.querySelector('textarea')?.name==='body_en'){
   const reuse=field('Dùng lại bản đồ từ bài Việt','select');reuse.input.append(new Option('Chọn bản đồ đã có…',''));top.prepend(reuse.wrapper);
   const originalOpen=root.querySelector('[data-map-create]').onclick;root.querySelector('[data-map-create]').onclick=()=>{reuse.input.replaceChildren(new Option('Chọn bản đồ đã có…',''));const source=[...document.querySelectorAll('.sunny-editor')].find(el=>el.querySelector('textarea')?.name==='body');const maps=[...(source?.querySelectorAll('.sunny-editable figure[data-sunny-map]')||[])];maps.forEach((map,index)=>reuse.input.append(new Option(map.dataset.mapTitleEn||map.dataset.mapTitle||'Bản đồ '+(index+1),String(index))));reuse.input.onchange=()=>{const map=maps[Number(reuse.input.value)];if(reuse.input.value!==''&&map){draft=read(map);if(draft.titleEn)draft.title=draft.titleEn;load();message.textContent='Đã dùng lại bản đồ. Chỉ khi bấm Lưu bản đồ mới chèn vào bài Anh.'}};originalOpen()};
  }
 }
});
