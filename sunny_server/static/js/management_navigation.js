(()=>{
 const account=document.querySelector('.account-menu'),group=document.querySelector('.accounting-nav');
 if(account){
  document.addEventListener('click',event=>{if(!account.contains(event.target))account.open=false});
  account.addEventListener('keydown',event=>{if(event.key==='Escape'){account.open=false;account.querySelector('summary').focus()}});
  account.querySelector('[data-account-view]')?.addEventListener('click',event=>{if(event.button||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;event.preventDefault();account.open=false;go('data')});
 }
 if(group){const children=group.querySelector('.system-settings-links'),summary=group.querySelector('summary');const reveal=()=>{const active=!!children.querySelector('.on');summary.classList.toggle('has-active',active);if(active)group.open=true};new MutationObserver(reveal).observe(children,{subtree:true,attributes:true,attributeFilter:['class']});reveal()}
})();
