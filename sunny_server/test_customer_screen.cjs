const {chromium}=require('playwright');
const fs=require('fs'),path=require('path'),assert=require('assert');
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8');
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'msedge',args:['--disable-background-timer-throttling','--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding']}),context=await browser.newContext();
 let paymentState='pending',offline=false;
 const payload=()=>({state:paymentState,amount:540000,bookingCode:'BK-TEST',bank:'TEST BANK',accountName:'SUNNY TEST',account:'123456',paymentContent:'TEST-REF',mode:'test',expiresAt:new Date(Date.now()+60000).toISOString(),qrUrl:'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/lX8AAAAASUVORK5CYII='});
 await context.route('https://sunny.test/**',async route=>{
  const url=new URL(route.request().url());
  if(url.pathname==='/api/sepay/display/'){
   if(offline)return route.abort();
   assert.equal(route.request().headers().authorization,'Bearer signed-test-token');
   return route.fulfill({json:payload()});
  }
  if(url.pathname.startsWith('/static/')){const file=path.join(__dirname,url.pathname.replace('/static/','static/'));if(fs.existsSync(file))return route.fulfill({path:file});return route.fulfill({status:404,body:''});}
  if(url.pathname==='/counter/customer-screen/')return route.fulfill({contentType:'text/html',body:read('templates/customer_screen.html').replace('{{ request.user.pk }}','1')});
  return route.fulfill({contentType:'text/html',body:'<body data-screen-owner="1"><div id="counterMessage"></div></body>'});
 });
 const staff=await context.newPage();await staff.goto('https://sunny.test/counter/');
 await staff.addScriptTag({content:read('static/js/customer_screen_channel.js')});
 await staff.evaluate(()=>{window.counterState={sepayEnabled:false};window.counterElement=id=>document.getElementById(id);window.counterMoney=n=>String(n)+' đ';window.counterLoad=async()=>{};window.ticketRequest=async()=>({id:'intent1',state:'pending',bookingCode:'BK-TEST',amount:540000,mode:'test',displayUrl:'/pay/sepay/#signed-test-token'});});
 await staff.addScriptTag({content:read('static/js/counter_sepay.js')});
 const screen=await context.newPage();await screen.goto('https://sunny.test/counter/customer-screen/');
 assert(await screen.locator('#screenIdle').isVisible());
 const videoBytes=await screen.evaluate(async()=>{const canvas=document.createElement('canvas');canvas.width=160;canvas.height=90;const ctx=canvas.getContext('2d'),stream=canvas.captureStream(0),recorder=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8'}),chunks=[];recorder.ondataavailable=e=>chunks.push(e.data);const done=new Promise(resolve=>recorder.onstop=resolve);recorder.start(100);for(let i=0;i<8;i++){ctx.fillStyle=i%2?'gold':'green';ctx.fillRect(0,0,160,90);stream.getVideoTracks()[0].requestFrame();await new Promise(resolve=>setTimeout(resolve,100))}recorder.requestData();recorder.stop();await done;stream.getTracks().forEach(t=>t.stop());return Array.from(new Uint8Array(await new Blob(chunks).arrayBuffer()));});
 assert(videoBytes.length>100,'Recorder must produce a nonempty video');assert.equal(Buffer.from(videoBytes).subarray(0,4).toString('hex'),'1a45dfa3');
 await screen.locator('#screenVideoFile').setInputFiles({name:'advert.webm',mimeType:'video/webm',buffer:Buffer.from(videoBytes)});
 await screen.waitForFunction(()=>!document.getElementById('screenVideo').paused&&document.getElementById('screenVideo').readyState>=2,{},{timeout:10000}).catch(async e=>{console.log(await screen.locator('#screenVideo').evaluate(v=>({paused:v.paused,ready:v.readyState,error:v.error?.message,source:v.src})),await screen.locator('#screenSetupStatus').textContent());throw e;});

 await staff.evaluate(()=>counterOpenSePay('booking1'));
 assert(await screen.locator('#screenPayment').isHidden(),'Creation must not interrupt video');
 await staff.locator('.qr-show').click();
 await screen.locator('#screenStatus[data-state=pending]').waitFor();
 assert(await screen.locator('#screenQr').isVisible());assert(await screen.locator('#screenVideo').evaluate(v=>v.paused),'Video pauses during payment');
 assert.equal(await screen.locator('#screenAmount').textContent(),'540.000 đ');
 const busy=await staff.evaluate(()=>sunnyCustomerScreen.request('show',{token:'another-token'}));assert(busy.busy,'Do not replace another active QR silently');
 offline=true;await screen.locator('#screenStatus[data-state=error]').waitFor({timeout:10000});assert(await screen.locator('#screenQr').isHidden(),'Hide QR when status cannot be verified');
 offline=false;await screen.locator('#screenStatus[data-state=pending]').waitFor({timeout:10000});
 paymentState='paid';await screen.locator('#screenStatus[data-state=paid]').waitFor({timeout:10000});assert(await screen.locator('#screenQr').isHidden());
 await screen.locator('#screenIdle').waitFor({state:'visible',timeout:10000});await screen.waitForFunction(()=>!document.getElementById('screenVideo').paused);
 paymentState='cancelled';await staff.evaluate(()=>sunnyCustomerScreen.request('show',{token:'signed-test-token'}));await screen.locator('#screenStatus[data-state=error]').waitFor();assert(await screen.locator('#screenQr').isHidden());
 await staff.evaluate(()=>sunnyCustomerScreen.request('hide'));assert(await screen.locator('#screenIdle').isVisible());
 const other=await context.newPage();await other.goto('https://sunny.test/other');await other.evaluate(()=>document.body.dataset.screenOwner='2');await other.addScriptTag({content:read('static/js/customer_screen_channel.js')});
 assert(await other.evaluate(()=>sunnyCustomerScreen.request('ping').then(()=>false,()=>true)),'Different account cannot control display');
 const isolated=await browser.newContext();await isolated.route('https://sunny.test/**',r=>r.fulfill({contentType:'text/html',body:'<body data-screen-owner="1"></body>'}));const another=await isolated.newPage();await another.goto('https://sunny.test/');await another.addScriptTag({content:read('static/js/customer_screen_channel.js')});assert(await another.evaluate(()=>sunnyCustomerScreen.request('ping').then(()=>false,()=>true)),'Different browser/quay cannot control display');
 await browser.close();console.log('Customer screen: employee button, explicit publish, server status, reconnect, paid return, cancellation and pairing isolation PASS');
})().catch(error=>{console.error(error);process.exit(1);});
