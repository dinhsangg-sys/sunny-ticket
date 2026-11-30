(() => {
 const root=document.querySelector('.animated-window');if(!root)return;
 const cover=root.querySelector('.closed-cover');
 const motion=matchMedia('(prefers-reduced-motion: reduce)');
 let timer;
 function open(){clearTimeout(timer);cover?.remove();root.classList.add('is-open')}
 if(motion.matches){open();return}
 // Preload every layer before closing the shutters; a failed asset leaves the
 // original open scene available instead of trapping visitors behind a cover.
 const sources=[...new Set([...root.querySelectorAll('img,image')].map(el=>el.getAttribute('src')||el.getAttribute('href')).filter(Boolean))];
 const ready=Promise.all(sources.map(src=>new Promise((resolve,reject)=>{const image=new Image();image.onload=resolve;image.onerror=reject;image.src=src})));
 let failed=false;
 const fallback=setTimeout(()=>{failed=true;open()},6000);
 ready.then(()=>{clearTimeout(fallback);if(failed||motion.matches){open();return}root.classList.add('animation-ready');timer=setTimeout(open,650)}).catch(()=>{clearTimeout(fallback);open()});
 motion.addEventListener('change',e=>{if(e.matches)open()});
 window.addEventListener('pagehide',()=>{clearTimeout(timer);clearTimeout(fallback)},{once:true});
})();
