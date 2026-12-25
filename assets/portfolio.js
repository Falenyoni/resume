(() => {
  const root = document.documentElement;
  root.classList.add("js");
  const storageKey = 'bongani-portfolio-theme';
  const saved = () => { try { return localStorage.getItem(storageKey) || localStorage.getItem('theme'); } catch { return null; } };
  const applyTheme = value => {
    root.dataset.theme = value;
    const b = document.querySelector('[data-theme-toggle]');
    if(b){b.textContent=value==='dark'?'☀':'☾';b.setAttribute('aria-label',value==='dark'?'Switch to light mode':'Switch to dark mode');b.title=b.getAttribute('aria-label');}
  };
  const initial = saved();
  applyTheme(initial==='light'||initial==='dark'?initial:(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'));
  document.querySelector('[data-theme-toggle]')?.addEventListener('click',()=>{const v=root.dataset.theme==='dark'?'light':'dark';applyTheme(v);try{localStorage.setItem(storageKey,v);}catch{}});
  const toggle=document.querySelector('[data-menu-toggle]'),nav=document.querySelector('#site-nav');
  const setMenu=open=>{nav?.classList.toggle('open',open);toggle?.setAttribute('aria-expanded',String(open));toggle?.setAttribute('aria-label',open?'Close menu':'Open menu');};
  toggle?.addEventListener('click',()=>setMenu(toggle.getAttribute('aria-expanded')!=='true'));
  nav?.addEventListener('click',e=>{if(e.target.closest('a'))setMenu(false);});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&toggle?.getAttribute('aria-expanded')==='true'){setMenu(false);toggle.focus();}});
  document.addEventListener('click',e=>{if(!e.target.closest('.site-header'))setMenu(false);});
  const year=document.querySelector('[data-year]');if(year) year.textContent=String(new Date().getFullYear());
  const share=document.querySelector('[data-share]');share?.addEventListener('click',async()=>{const status=document.querySelector('[data-share-status]');try{if(navigator.share){await navigator.share({title:document.title,url:location.href});}else{await navigator.clipboard.writeText(location.href);status.textContent='Link copied.';}}catch(e){if(e.name!=='AbortError')status.textContent='Copy the address from your browser to share this article.';}});
  // Retain the old blog URL format when an S3/CloudFront fallback returns index.html.
  const oldPosts=['modern-css-features','react-18-features','setting-up-dual-stack-vpc','why-markdown-blog-posts-wont-work-in-s3'];
  const old=location.pathname.match(/^\/blog\/([^/.]+)\/?$/);
  if(old&&oldPosts.includes(old[1])) location.replace('/blog/'+old[1]+'.html');
  const legacy={'#experience':'/expertise.html','#blog':'/writing.html','#contact':'/contact.html'};
  if((location.pathname==='/'||location.pathname==='/index.html')&&legacy[location.hash])location.replace(legacy[location.hash]);
})();
