(() => {
 const header=document.querySelector('.site-header'),toggle=header?.querySelector('.sunny-menu-toggle'),links=header?.querySelector('.sunny-navigation-links');if(!toggle||!links)return;
 header.classList.add('mobile-navigation-ready');const mobile=matchMedia('(max-width:900px)');
 function close(focus=false){toggle.setAttribute('aria-expanded','false');header.classList.remove('mobile-menu-open');if(focus)toggle.focus()}
 toggle.onclick=()=>{const open=toggle.getAttribute('aria-expanded')!=='true';toggle.setAttribute('aria-expanded',String(open));header.classList.toggle('mobile-menu-open',open)};
 document.addEventListener('click',e=>{if(!header.contains(e.target))close()});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&toggle.getAttribute('aria-expanded')==='true')close(true)});
 links.addEventListener('click',e=>{if(e.target.closest('a'))close()});
 header.addEventListener('focusout',()=>{setTimeout(()=>{if(!header.contains(document.activeElement))close()},0)});
 mobile.addEventListener('change',()=>close());
})();
