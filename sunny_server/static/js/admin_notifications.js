(() => {
 const root=document.querySelector('.sunny-notifications');if(!root)return;
 const bell=root.querySelector('.notification-bell'),panel=root.querySelector('.notification-panel'),badge=root.querySelector('.notification-count'),list=root.querySelector('.notification-items'),status=root.querySelector('.notification-status'),more=root.querySelector('.notification-more');
 let cursor=null,busy=false;
 async function load(append=false){if(busy)return;busy=true;try{
  const r=await fetch('/api/admin-notifications/'+(append&&cursor?'?before='+cursor:''),{credentials:'same-origin'});if(!r.ok)throw Error();const data=await r.json();badge.hidden=!data.unread;badge.textContent=data.unread>99?'99+':data.unread;bell.setAttribute('aria-label','Thông báo quản trị: '+data.unread+' chưa xem');
  if(!append)list.replaceChildren();for(const item of data.items){const a=document.createElement('a');a.href=item.url;a.className='notification-item'+(item.read?'':' unread');const title=document.createElement('strong'),detail=document.createElement('span'),meta=document.createElement('small');title.textContent=item.title;detail.textContent=item.details;meta.textContent=item.actor+' · '+item.time;a.append(title,detail,meta);
   a.onclick=async e=>{if(e.button||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;e.preventDefault();try{const form=new URLSearchParams({id:item.id,csrfmiddlewaretoken:root.querySelector('[name=csrfmiddlewaretoken]').value});const res=await fetch('/api/admin-notifications/',{method:'POST',body:form,credentials:'same-origin'});if(!res.ok)throw Error();location.assign(item.url)}catch{status.textContent='Chưa lưu được trạng thái đã xem. Vui lòng thử lại.'}};list.append(a)}
  cursor=data.next;more.hidden=!cursor;status.textContent=list.children.length?'Bấm vào từng hoạt động để xem và đánh dấu đã đọc.':'Chưa có hoạt động.';
 }catch{status.textContent='Không tải được thông báo. Bấm chuông để thử lại.'}finally{busy=false}}
 bell.onclick=()=>{panel.hidden=!panel.hidden;bell.setAttribute('aria-expanded',String(!panel.hidden));if(!panel.hidden)load()};more.onclick=()=>load(true);
 document.addEventListener('click',e=>{if(!root.contains(e.target)){panel.hidden=true;bell.setAttribute('aria-expanded','false')}});document.addEventListener('keydown',e=>{if(e.key==='Escape'){panel.hidden=true;bell.setAttribute('aria-expanded','false')}});
 load();setInterval(()=>{if(!document.hidden&&panel.hidden)load()},30000);
})();
