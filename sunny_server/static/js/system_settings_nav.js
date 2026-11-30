// Run after workflow_updates has converted all module buttons to native links.
(() => {
 const nav=document.querySelector('.side .nav');
 if(!nav)return;
 const group=document.createElement('details');
 group.className='system-settings-nav';
 const summary=document.createElement('summary');
 summary.textContent='⚙ Khai báo hệ thống';
 const children=document.createElement('div');
 children.className='system-settings-links';
 group.append(summary,children);
 const pages=['types','agents','sharedPrices','costs','expenses','suppliers','partnerTypes'];
 for(const page of pages){const link=nav.querySelector('[data-p="'+page+'"]');if(link)children.append(link)}
 for(const href of ['/card-fees/','/counter/email-template/']){const link=nav.querySelector('a[href="'+href+'"]');if(link)children.append(link)}
 const booking=nav.querySelector('[data-p="bookings"]');
 if(booking)booking.after(group);else nav.prepend(group);
 function revealActive(){const active=!!children.querySelector('.on');summary.classList.toggle('has-active',active);if(active)group.open=true}
 new MutationObserver(revealActive).observe(children,{subtree:true,attributes:true,attributeFilter:['class']});
 revealActive();
})();
