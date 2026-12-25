(() => {
  const form=document.querySelector('#contact-form');if(!form)return;
  const button=document.querySelector('#submit-btn'),status=document.querySelector('#form-message'),question=document.querySelector('#captcha-question'),answer=document.querySelector('#captcha'),message=document.querySelector('#message'),counter=document.querySelector('#char-count');
  let expected=0,busy=false,lastAttempt=0;
  function challenge(){const a=1+Math.floor(Math.random()*10),b=1+Math.floor(Math.random()*10);expected=a+b;question.textContent='What is '+a+' + '+b+'?';answer.value='';}
  function feedback(text,type=''){status.textContent=text;status.className='status '+type;}
  function count(){counter.textContent=message.value.length;}
  challenge();count();button.disabled=false;message.addEventListener('input',count);
  form.addEventListener('submit',async e=>{
    e.preventDefault();if(busy)return;
    const d=Object.fromEntries(new FormData(form));
    if(d.website){feedback('Message could not be sent.','error');return;}
    if(!form.checkValidity()||d.name.trim().length<2||d.message.trim().length<20){form.reportValidity();feedback('Please complete the required fields.','error');return;}
    if(Number(d.captcha)!==expected||d.captcha.trim()===''){challenge();feedback('The security answer is incorrect. Please try again.','error');answer.focus();return;}
    if(Date.now()-lastAttempt<30000){feedback('Please wait 30 seconds before trying again.','error');return;}
    if(!window.emailjs){feedback('The message service is unavailable. Please use email or LinkedIn.','error');return;}
    busy=true;lastAttempt=Date.now();button.disabled=true;button.textContent='Sending…';feedback('Sending your message.');
    try{
      emailjs.init('S-C4CkPysSARSZqIc');
      // Preserve the original public service/template and existing field mapping.
      await emailjs.send('service_v2nktbe','template_gmbr202',{
        from_name:d.name.trim(),from_email:d.email.trim(),name:d.name.trim(),email:d.email.trim(),
        subject:d.subject.trim()||'Portfolio enquiry',title:d.subject.trim()||'Portfolio enquiry',reply_to:d.email.trim(),message:d.message.trim()
      });
      form.reset();count();feedback('Thank you. Your message has been sent.','success');
    }catch{feedback('Your message could not be sent. Please try again later or use email.','error');}
    finally{challenge();busy=false;button.disabled=false;button.textContent='Send message';}
  });
})();
