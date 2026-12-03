(() => {
 const badges=[...document.querySelectorAll('[data-work-count]')];if(!badges.length)return;
 let busy=false;
 async function refresh(){
  if(busy||document.hidden)return;busy=true;
  try{
   const response=await fetch('/api/pending-work/',{credentials:'same-origin',headers:{Accept:'application/json'},cache:'no-store'});
   if(!response.ok||!response.headers.get('content-type')?.includes('application/json'))return;
   const counts=await response.json();
   for(const badge of badges){const key=badge.dataset.workCount,value=counts[key];if(!Number.isInteger(value)||value<0){badge.hidden=true;continue}badge.hidden=!value;badge.textContent=value>99?'99+':String(value);const label=value+' '+(key==='support'?'yêu cầu cần Sunny phản hồi':'đơn vé online chờ xử lý');badge.title=label;badge.setAttribute('aria-label',label)}
  }catch{/* Preserve the last valid count when the connection is interrupted. */}finally{busy=false}
 }
 refresh();setInterval(refresh,30000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()});window.addEventListener('focus',refresh);
})();
