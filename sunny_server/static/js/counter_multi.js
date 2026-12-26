function counterMultiValidate(){
 if(!counterState)return;const first=counterState.tickets.find(t=>t.id===counterElement('counterTicket').value),seen=new Set([first?.id]);
 for(const select of document.querySelectorAll('[data-line-ticket]')){const ticket=counterState.tickets.find(t=>t.id===select.value);let error='';if(ticket&&(!first||ticket.product.trim().toLocaleLowerCase()!==first.product.trim().toLocaleLowerCase()))error='Chỉ chọn vé của cùng một dịch vụ.';else if(ticket&&seen.has(ticket.id))error='Loại vé này đã được chọn. Hãy tăng số lượng ở dòng tương ứng.';select.setCustomValidity(error);if(ticket)seen.add(ticket.id)}
}
function counterMultiLines(){return [{ticketId:counterElement('counterTicket').value,qty:counterElement('counterQty').value,sellPrice:counterElement('counterPrice').value},...[...document.querySelectorAll('.counter-sale-line')].map(row=>({ticketId:row.querySelector('[data-line-ticket]').value,qty:row.querySelector('[data-line-qty]').value,sellPrice:row.querySelector('[data-line-price]').value}))]}
function counterMultiDraft(base){if(!document.querySelector('.counter-sale-line'))return base;const {ticketId,qty,sellPrice,...common}=base;return {...common,lines:counterMultiLines()}}
function counterMultiSourceFiles(){return [[...counterElement('counterSource').files],...[...document.querySelectorAll('.counter-sale-line [data-line-source]')].map(input=>[...input.files])]}
function counterMultiReset(){document.getElementById('counterExtraLines').replaceChildren()}
function counterMultiAdd(values={}){
 if(counterBusy||counterTransferBooking)return;
 const first=counterState?.tickets.find(t=>t.id===counterElement('counterTicket').value);if(!first?.product){counterElement('counterMessage').textContent='Chọn loại vé đầu tiên có tên dịch vụ trước.';return}
 if(document.querySelectorAll('.counter-sale-line').length>=19){counterElement('counterMessage').textContent='Mỗi giao dịch tối đa 20 loại vé.';return}
 const row=document.createElement('fieldset');row.className='counter-sale-line';const legend=document.createElement('legend');legend.textContent='Loại vé bổ sung · '+first.product;row.append(legend);
 function field(title,type,attribute){const label=document.createElement('label');label.textContent=title;const input=document.createElement(type==='select'?'select':'input');input.className=type==='select'?'select':'input';if(type!=='select')input.type=type;input.setAttribute(attribute,'');label.append(input);row.append(label);return input}
 const select=field('Loại vé','select','data-line-ticket');select.required=true;select.append(new Option('Chọn loại vé…',''));for(const ticket of counterState.tickets.filter(t=>t.ready&&t.product.trim().toLocaleLowerCase()===first.product.trim().toLocaleLowerCase()))select.append(new Option(ticket.name,ticket.id));select.value=values.ticketId||'';
 const qty=field('Số lượng','number','data-line-qty');qty.min=1;qty.max=10000;qty.step=1;qty.required=true;qty.value=values.qty||1;
 const price=field('Giá bán / vé (đồng)','number','data-line-price');price.min=0;price.step=1;price.required=true;price.value=values.sellPrice??'';
 const files=field('Vé gốc riêng của loại vé này','file','data-line-source');files.accept='.pdf,.jpg,.jpeg,.png';files.multiple=true;
 const remove=document.createElement('button');remove.type='button';remove.className='btn';remove.textContent='Xóa dòng';remove.onclick=()=>{if(counterBusy||counterTransferBooking)return;row.remove();counterElement('counterForm').dispatchEvent(new Event('input'))};row.append(remove);document.getElementById('counterExtraLines').append(row);counterElement('counterForm').dispatchEvent(new Event('input'));
}
function counterMultiRestore(booking){counterMultiReset();const locked=counterTransferBooking;counterTransferBooking=null;for(const line of (booking.counterLines||booking.counterSaleLines||[]).slice(1))counterMultiAdd(line);counterTransferBooking=locked}
async function counterMultiImport(booking,files){
 const lines=booking.counterSaleLines||[];const outcomes=[];
 for(let index=0;index<lines.length;index++){const line=lines[index],form=new FormData();(files[index]||[]).forEach(file=>form.append('files',file));let message='Đã nhập vé, sẵn sàng kiểm tra và in.';try{await ticketRequest('/api/counter/'+encodeURIComponent(line.id)+'/tickets/','POST',form)}catch(error){message='Chưa nhập được vé: '+error.message+' Mở booking để nhập lại.'}outcomes.push({line,message})}
 const dialog=document.createElement('dialog');dialog.className='counter-ticket-dialog';const heading=document.createElement('h2');heading.textContent='Vé của giao dịch · '+counterMoney(booking.counterSaleTotal);dialog.append(heading);
 for(const {line,message} of outcomes){const section=document.createElement('section');section.className='card';const title=document.createElement('h3');title.textContent=line.ticketType+' · '+line.qty+' vé · '+line.bookingCode;const note=document.createElement('p');note.textContent=message;const open=document.createElement('button');open.type='button';open.className='btn primary';open.textContent='Kiểm tra / In / Gửi vé';open.onclick=()=>counterOpenTickets(line.id);section.append(title,note,open);dialog.append(section)}
 const close=document.createElement('button');close.className='btn';close.textContent='Đóng';close.onclick=()=>dialog.close();dialog.append(close);dialog.addEventListener('close',()=>dialog.remove());document.body.append(dialog);dialog.showModal();
}
document.getElementById('counterAddLine').onclick=()=>counterMultiAdd();
