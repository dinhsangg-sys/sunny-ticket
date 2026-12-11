function counterRenderChannelSend(parent,batch,state){
 const section=document.createElement('section');section.className='card counter-channel-send';section.style.marginTop='24px';parent.append(section);
 const add=(tag,value,host=section)=>{const element=document.createElement(tag);if(value)element.textContent=value;host.append(element);return element;};
 add('h3','Gửi vé qua WhatsApp / Zalo / LINE');add('p','Mở kênh liên hệ, sao chép lời nhắn và tải PDF để tự đính kèm cho đúng khách. Chỉ xác nhận sau khi đã gửi thực tế; mở ứng dụng không có nghĩa là đã gửi.');
 const status=add('p');status.setAttribute('role','status');
 if(batch.archived||state.booking.paymentPending){status.textContent='Chỉ gửi bộ vé hiện hành sau khi xác nhận thanh toán.';return;}
 const endpoint='/api/counter/ticket-batches/'+encodeURIComponent(batch.id)+'/channel-send/';let prepared,busy=false,requestId=null,confirmedPayload=null;
 const recipientLabel=add('label','Khách nhận (tên/tài khoản hoặc số điện thoại) *'),recipient=add('input','',recipientLabel);recipient.className='input';recipient.maxLength=200;
 const phoneLabel=add('label','Số WhatsApp quốc tế (không bắt buộc, ví dụ +84932548145)'),phone=add('input','',phoneLabel);phone.className='input';phone.type='tel';phone.maxLength=20;
 const bodyLabel=add('label','Lời nhắn tiếng Anh — có thể chỉnh trước khi gửi'),body=add('textarea','',bodyLabel);body.className='textarea';body.rows=10;body.maxLength=10000;body.style.width='100%';
 const actions=add('div');actions.className='toolbar';const copy=add('button','Sao chép lời nhắn',actions),download=add('a','Tải PDF để đính kèm',actions);copy.type='button';copy.className=download.className='btn';download.href='#';download.setAttribute('download','');
 const channelLabel=add('label','Kênh đã dùng để gửi'),channel=add('select','',channelLabel);channel.className='select';for(const [value,label] of [['whatsapp','WhatsApp'],['zalo','Zalo'],['line','LINE']]){const option=add('option',label,channel);option.value=value;}
 const appButtons=add('div');appButtons.className='toolbar';
 const consentLabel=add('label'),consent=add('input','',consentLabel);consent.type='checkbox';consentLabel.append(document.createTextNode(' Tôi đã chọn đúng khách và đã gửi lời nhắn cùng PDF vé qua kênh trên.'));
 const confirmButton=add('button','Xác nhận đã gửi qua WhatsApp');confirmButton.type='button';confirmButton.className='btn primary';
 const historyBox=add('div');add('h4','Lịch sử nhân viên xác nhận đã gửi',historyBox);const historyList=add('ul','',historyBox);
 const setDisabled=(element,value)=>{element.disabled=value;if(value)element.dataset.locked='true';else delete element.dataset.locked;};
 const controls=[copy,body,recipient,phone,channel,consent,confirmButton];
 function sync(){for(const control of controls)setDisabled(control,busy||!prepared||(control===confirmButton&&!state.canImport));for(const button of appButtons.querySelectorAll('button'))setDisabled(button,busy||!prepared);}
 function showHistory(rows){historyList.replaceChildren();if(!rows.length){add('li','Chưa có xác nhận gửi qua ứng dụng.',historyList);return;}for(const row of rows){const stamp=new Date(row.at);add('li',row.label+' · '+row.recipient+' · '+row.by+' · '+(Number.isFinite(stamp.getTime())?new Intl.DateTimeFormat('vi-VN',{timeZone:'Asia/Ho_Chi_Minh',dateStyle:'short',timeStyle:'short'}).format(stamp):'')+' — Nhân viên xác nhận',historyList);}}
 async function copyMessage(){if(!body.value.trim())throw Error('Nhập lời nhắn trước.');try{await navigator.clipboard.writeText(body.value);return true;}catch{body.focus();body.select();status.textContent='Không sao chép tự động được. Nhấn Ctrl+C để sao chép lời nhắn, rồi dán vào ứng dụng.';return false;}}
 copy.onclick=()=>copyMessage().then(ok=>{if(ok)status.textContent='Đã sao chép lời nhắn. Đính kèm đúng PDF và gửi cho khách trong ứng dụng.';}).catch(e=>status.textContent=e.message);
 download.onclick=event=>{if(!prepared){event.preventDefault();return;}status.textContent='PDF được tải từ đơn đã chọn. Kiểm tra mã booking '+state.booking.code+' trước khi đính kèm trong ứng dụng. Việc tải file chưa xác nhận đã gửi.';};
 for(const [key,label] of [['whatsapp','WhatsApp'],['zalo','Zalo'],['line','LINE']]){
  const button=add('button','Gửi qua '+label,appButtons);button.type='button';button.className='btn';button.dataset.channel=key;
  button.onclick=()=>{if(!prepared||busy)return;channel.value=key;channel.dispatchEvent(new Event('change'));if(!body.value.trim()){status.textContent='Nhập lời nhắn trước.';return;}
   let url;if(key==='whatsapp'){const digits=phone.value.replace(/[ +().-]/g,'');if(digits&&!/^[1-9][0-9]{5,14}$/.test(digits)){status.textContent='Số WhatsApp cần mã quốc gia, bỏ số 0 đầu và không quá 15 chữ số.';return;}url='https://wa.me/'+digits+'?text='+encodeURIComponent(body.value);}else if(key==='zalo')url='https://chat.zalo.me/';else if(/Android|iPhone|iPad/i.test(navigator.userAgent))url='https://line.me/R/share?text='+encodeURIComponent(body.value);
   if(url)window.open(url,'_blank','noopener,noreferrer');
   // Best effort only: the website cannot inspect the app or choose a recipient.
   copyMessage().then(ok=>{const hint=key==='line'&&!url?'LINE PC không hỗ trợ mở chat từ liên kết. Mở LINE từ máy tính, chọn đúng khách, dán lời nhắn và đính kèm PDF.':key==='zalo'?'Đã yêu cầu mở Zalo Web. Có thể dùng Zalo PC: chọn đúng khách, dán lời nhắn và đính kèm PDF.':'Đã yêu cầu mở '+label+'. Nếu trình duyệt chặn cửa sổ, cho phép cửa sổ bật lên; chọn đúng khách và đính kèm PDF.';status.textContent=(ok?'Đã sao chép lời nhắn. ':'Không sao chép tự động được; chọn lời nhắn và nhấn Ctrl+C. ')+hint+' Bấm Tải PDF để đính kèm, rồi xác nhận sau khi đã gửi.';}).catch(e=>status.textContent=e.message);
  };
 }
 for(const input of [recipient,phone,body])input.addEventListener('input',()=>{consent.checked=false;});
 channel.onchange=()=>{confirmButton.textContent='Xác nhận đã gửi qua '+channel.options[channel.selectedIndex].text;consent.checked=false;requestId=null;confirmedPayload=null;};
 confirmButton.onclick=async()=>{if(busy||!prepared)return;if(!consent.checked){status.textContent='Tick xác nhận chỉ sau khi đã gửi lời nhắn và PDF cho đúng khách.';return;}if(recipient.value.trim().length<2){status.textContent='Nhập tên/tài khoản hoặc số điện thoại khách đã nhận vé.';recipient.focus();return;}if(!body.value.trim()){status.textContent='Nhập nội dung lời nhắn đã gửi.';return;}
  const payload={channel:channel.value,recipient:recipient.value.trim(),message:body.value,outputHash:prepared.outputHash,confirmed:true};const signature=JSON.stringify(payload);if(signature!==confirmedPayload){requestId=crypto.randomUUID();confirmedPayload=signature;}busy=true;sync();try{const result=await ticketRequest(endpoint,'POST',{requestId,...payload});showHistory(result.history);status.textContent='Đã lưu xác nhận của nhân viên qua '+channel.options[channel.selectedIndex].text+'. Đây không phải xác nhận khách đã nhận hoặc đọc từ ứng dụng.';consent.checked=false;}catch(e){status.textContent=e.message;}finally{busy=false;sync();}};
 sync();status.textContent='Đang chuẩn bị lời nhắn và PDF…';ticketRequest(endpoint).then(data=>{if(!section.isConnected)return;prepared=data;body.value=data.message;download.href=data.pdfUrl;showHistory(data.history);status.textContent='Sẵn sàng. Mở kênh, tải PDF và gửi cho khách; sau đó mới xác nhận.';sync();}).catch(e=>{status.textContent=e.message;});
}
