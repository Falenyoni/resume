// Exercise the actual browser scripts against mocked DOM, storage and EmailJS.
// This test never sends any real email or other network traffic.
const {readFileSync}=require('node:fs');
const assert=require('node:assert/strict');
const vm=require('node:vm');
function element(){
  const attrs={},events={},classes=new Set();
  return {attrs,events,value:'',textContent:'',disabled:false,focused:false,
    setAttribute:(k,v)=>attrs[k]=v,getAttribute:k=>attrs[k],
    addEventListener:(k,v)=>events[k]=v,
    classList:{add:k=>classes.add(k),toggle:(k,v)=>v?classes.add(k):classes.delete(k),contains:k=>classes.has(k)},
    focus(){this.focused=true;}};
}
(async()=>{
  const root=element(),theme=element(),menu=element(),nav=element(),year=element();
  root.dataset={};const store=new Map(), docEvents={};
  const document={documentElement:root,querySelector:s=>({'[data-theme-toggle]':theme,'[data-menu-toggle]':menu,'#site-nav':nav,'[data-year]':year}[s]),addEventListener:(k,v)=>docEvents[k]=v};
  const context={document,localStorage:{getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v)},matchMedia:()=>({matches:false}),location:{pathname:'/',hash:''},Date};
  vm.runInNewContext(readFileSync('assets/portfolio.js','utf8'),context);
  assert.equal(root.dataset.theme,'light');
  theme.events.click();assert.equal(root.dataset.theme,'dark');assert.equal(store.get('bongani-portfolio-theme'),'dark');
  menu.events.click();assert.equal(menu.attrs['aria-expanded'],'true');assert(nav.classList.contains('open'));
  docEvents.keydown({key:'Escape'});assert.equal(menu.attrs['aria-expanded'],'false');assert(menu.focused);
  vm.runInNewContext(readFileSync('assets/portfolio.js','utf8'),context);assert.equal(root.dataset.theme,'dark');

  const ids=['contact-form','submit-btn','form-message','captcha-question','captcha','message','char-count'];
  const el=Object.fromEntries(ids.map(id=>[id,element()]));
  let sendArgs,attempts=0;
  const fields={website:'',name:'Test Visitor',email:'test@example.com',subject:'Test enquiry',message:'Synthetic test contact message.'};
  const form=el['contact-form'];form.checkValidity=()=>true;form.reportValidity=()=>{};form.reset=()=>{el.message.value='';};
  const service={init(){},send(...args){attempts++;sendArgs=args;return Promise.resolve({status:200});}};
  vm.runInNewContext(readFileSync('assets/contact-new.js','utf8'),{
    document:{querySelector:s=>el[s.slice(1)]},window:{emailjs:service},emailjs:service,
    FormData:class{constructor(){return Object.entries({...fields,captcha:el.captcha.value})}},
    Math,Date
  });
  const submit=()=>form.events.submit({preventDefault(){}});
  assert.equal(el['submit-btn'].disabled,false);
  el.captcha.value='0';await submit();assert.match(el['form-message'].textContent,/incorrect/);assert.equal(attempts,0);
  const nums=el['captcha-question'].textContent.match(/\d+/g).map(Number);
  el.captcha.value=String(nums[0]+nums[1]);await submit();
  assert.equal(attempts,1);assert.match(el['form-message'].textContent,/has been sent/);
  assert.equal(sendArgs[0],'service_v2nktbe');assert.equal(sendArgs[1],'template_gmbr202');assert.equal(sendArgs[2].reply_to,'test@example.com');
  console.log('Passed mocked theme persistence, navigation open/close, captcha rejection and EmailJS field mapping/delivery.');
})().catch(e=>{console.error(e);process.exit(1)});
