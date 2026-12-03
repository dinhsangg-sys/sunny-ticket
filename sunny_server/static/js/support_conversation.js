(() => {
 const box=document.querySelector('[data-support-conversation]');if(!box)return;
 let busy=false;
 async function refresh(){
  if(busy||document.hidden)return;busy=true;
  try{
   const ids=[...box.querySelectorAll('[data-message-id]')].map(el=>Number(el.dataset.messageId));
   const response=await fetch(box.dataset.supportConversation+'?after='+Math.max(0,...ids),{headers:{Accept:'application/json'},credentials:'same-origin'});
   if(!response.ok||!response.headers.get('content-type')?.includes('application/json'))return;
   const data=await response.json();
   for(const entry of data.items){
    if(box.querySelector('[data-message-id="'+Number(entry.id)+'"]'))continue;
    const article=document.createElement('article');article.className='support-message support-'+(['customer','staff','system'].includes(entry.direction)?entry.direction:'system');article.dataset.messageId=entry.id;
    const meta=document.createElement('div');meta.className='support-message-meta';const actor=document.createElement('strong'),time=document.createElement('time'),body=document.createElement('p');actor.textContent=entry.actor;time.textContent=entry.time;body.textContent=entry.body;meta.append(actor,time);article.append(meta,body);
    if(entry.delivery){const status=document.createElement('small');status.textContent=entry.delivery;article.append(status)}box.append(article);
   }
   const status=document.querySelector('[data-support-status]');if(status)status.textContent=data.status;
  }catch{/* Keep the draft and existing conversation when offline. */}finally{busy=false}
 }
 setInterval(refresh,20000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()});
})();
