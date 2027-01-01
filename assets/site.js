
// CONFIG: set this to the confirmed lead destination endpoint before launch.
// While empty, the form must NOT fake success; it directs people to call instead.
const LEAD_FORM_ENDPOINT = "";
document.addEventListener('DOMContentLoaded',()=>{
  const toggle=document.getElementById('nav-toggle');
  if(toggle){toggle.addEventListener('click',()=>{
    const header=toggle.closest('.site-header');
    const open=header.classList.toggle('nav-open');
    toggle.setAttribute('aria-expanded',open?'true':'false');
    toggle.setAttribute('aria-label',open?'Close menu':'Open menu');
  });}
  const form=document.getElementById('lead-form');
  if(form){form.addEventListener('submit',async(e)=>{e.preventDefault();
    const status=document.getElementById('form-status');
    if(!form.checkValidity()){form.reportValidity();return;}
    if(!LEAD_FORM_ENDPOINT){status.textContent='Online requests are not switched on yet. Please call (248) 607-7949 to check availability, your details have not been sent.';return;}
    status.textContent='Sending…';
    try{const r=await fetch(LEAD_FORM_ENDPOINT,{method:'POST',body:new FormData(form)});
      status.textContent=r.ok?'Thank you, your request has been sent.':'Something went wrong. Please call (248) 607-7949.';}
    catch(_){status.textContent='Something went wrong. Please call (248) 607-7949.';}
  });}
  // Dismissible call popup: delayed, once per session, never blocks initial content.
  try{
    if(!sessionStorage.getItem('ph-popup-seen')){
      setTimeout(()=>{const p=document.getElementById('call-popup');if(!p)return;p.hidden=false;
        const close=()=>{p.hidden=true;sessionStorage.setItem('ph-popup-seen','1');};
        document.getElementById('popup-close').addEventListener('click',close);
        setTimeout(close,45000);},20000);
    }
  }catch(_){}
});
