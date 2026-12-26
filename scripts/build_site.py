#!/usr/bin/env python3
"""Build the personal portfolio as static HTML. Requires Python 3 and Pandoc."""
from pathlib import Path
from html import escape as esc
from html.parser import HTMLParser
from datetime import date
import json,re,subprocess
from urllib.parse import quote, urlsplit
ROOT=Path(__file__).resolve().parents[1]
SITE='https://nyonibongani.com'
CV='/assets/'+quote('Bongani-Nyoni-CV.pdf')
GITHUB='https://github.com/Falenyoni'
LINKEDIN='https://www.linkedin.com/in/bonganinyoni/'
MEDIUM='https://medium.com/@falenyoni'
EMAIL='mailto:b.nyoni1101@gmail.com'
nav=[('Home','/'),('About','/about.html'),('Experience','/experience.html'),('Work','/work.html'),('Writing','/writing.html'),('Contact','/contact.html')]
def link(url,label,cls='',download=False):
    return f'<a href="{esc(url,quote=True)}"'+(f' class="{cls}"' if cls else '')+(' download' if download else '')+f'>{esc(label)}</a>'
def btn(url,label,secondary=False,download=False):return link(url,label,'button'+(' secondary' if secondary else ''),download)
def social():return '<div class="social">'+link(LINKEDIN,'LinkedIn')+link(GITHUB,'GitHub')+link(MEDIUM,'Medium')+'</div>'
def portrait():return '<figure class="portrait"><img src="/assets/headshot.jpg" alt="Portrait of Bongani Nyoni" width="600" height="600"><figcaption><strong>Bongani Nyoni</strong><span>Cape Town, South Africa</span></figcaption></figure>'
def layout(title,desc,body,path,active,article=False,contact=False,noindex=False):
    title_full='Bongani Nyoni | Senior Software Engineer & Founder' if path=='/' else title+' | Bongani Nyoni'
    canonical=SITE+path
    links=''.join(f'<a href="{url}"'+(' aria-current="page"' if url==active else '')+f'>{esc(label)}</a>' for label,url in nav)
    meta_type='article' if article else 'website'
    robots_meta='<meta name="robots" content="noindex, follow">' if noindex else '' 
    early='<script>document.documentElement.classList.add("js");try{const t=localStorage.getItem("bongani-portfolio-theme")||localStorage.getItem("theme");document.documentElement.dataset.theme=t==="light"||t==="dark"?t:(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light")}catch{}</script>'
    head=f'''<!doctype html>
<html lang="en" data-theme="light">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title_full)}</title><meta name="description" content="{esc(desc,quote=True)}"><link rel="canonical" href="{canonical}">{robots_meta}<meta property="og:type" content="{meta_type}"><meta property="og:title" content="{esc(title_full,quote=True)}"><meta property="og:description" content="{esc(desc,quote=True)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{SITE}/assets/headshot.jpg"><meta name="twitter:card" content="summary"><link rel="icon" href="/assets/headshot.jpg" type="image/jpeg">{early}<link rel="stylesheet" href="/assets/portfolio.css"></head>
<body><a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap header-content"><a href="/" class="wordmark"><span class="monogram" aria-hidden="true">BN.</span><span><span class="brand-name">Bongani Nyoni</span><span class="brand-title">Software engineer &amp; founder</span></span></a><nav id="site-nav" class="nav" aria-label="Main navigation">{links}</nav><div class="controls"><button type="button" class="icon-button" data-theme-toggle aria-label="Switch to dark mode" title="Switch theme">☾</button><button type="button" class="icon-button menu-toggle" data-menu-toggle aria-controls="site-nav" aria-expanded="false" aria-label="Open menu"><span class="menu-icon" aria-hidden="true"></span></button></div></div></header>
<main id="main">{body}</main>
<footer class="footer"><div class="wrap footer-inner"><div><a class="footer-name" href="/">Bongani Nyoni</a><p>© <span data-year>2026</span> Bongani Nyoni</p></div><nav class="footer-links" aria-label="Footer">{link('/about.html','About')}{link('/work.html','Work')}{link('/writing.html','Writing')}{link('/contact.html','Contact')}{link(CV,'CV',download=True)}{link('/privacy.html','Privacy')}{link(GITHUB,'GitHub')}{link(LINKEDIN,'LinkedIn')}</nav></div></footer>
<script src="/assets/portfolio.js" defer></script>'''
    if contact:head+='<script src="https://cdn.jsdelivr.net/npm/@emailjs/browser@3/dist/email.min.js" defer></script><script src="/assets/contact-new.js" defer></script>'
    return head+'</body></html>\n'
def external_links_in_new_tabs(document):
    """Set secure new-tab behavior on external HTTP(S) links, including Markdown articles."""
    offsets=[0]
    for line in document.splitlines(keepends=True):
        offsets.append(offsets[-1]+len(line))

    class ExternalLinkParser(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=False)
            self.replacements=[]
        def handle_starttag(self,tag,attrs):
            if tag != 'a':
                return
            attributes=dict(attrs)
            href=attributes.get('href') or ''
            parsed=urlsplit(href)
            if not (parsed.scheme in ('http','https') or href.startswith('//')):
                return
            if not parsed.hostname or parsed.hostname.lower() in ('nyonibongani.com','www.nyonibongani.com'):
                return
            attributes['target']='_blank'
            rel=(attributes.get('rel') or '').split()
            attributes['rel']=' '.join(dict.fromkeys([*rel,'noopener','noreferrer']))
            attributes.setdefault('title','Opens in a new tab')
            new_tag='<a'+''.join(' '+key+(f'="{esc(value,quote=True)}"' if value is not None else '') for key,value in attributes.items())+'>'
            line,column=self.getpos()
            start=offsets[line-1]+column
            self.replacements.append((start,start+len(self.get_starttag_text()),new_tag))

    parser=ExternalLinkParser()
    parser.feed(document)
    for start,end,new_tag in reversed(parser.replacements):
        document=document[:start]+new_tag+document[end:]
    return document

def write(path,title,desc,body,active,**kwargs):
    p=ROOT/('index.html' if path=='/' else path.lstrip('/'))
    p.parent.mkdir(exist_ok=True,parents=True);p.write_text(external_links_in_new_tabs(layout(title,desc,body,path,active,**kwargs)),encoding='utf-8')
def intro(title,summary,crumb=''):
    return f'<section class="wrap page-intro"><div class="breadcrumb"><a href="/">Home</a> / {crumb or esc(title)}</div><h1>{esc(title)}</h1><p>{esc(summary)}</p></section>'
def tile(title,desc,category='',url='',label='Learn more',tags=()):
    return '<article class="tile">'+(f'<div class="category">{esc(category)}</div>' if category else '')+f'<h3>{esc(title)}</h3><p>{esc(desc)}</p>'+(' <ul class="taglist">'+''.join(f'<li>{esc(t)}</li>' for t in tags)+'</ul>' if tags else '')+(link(url,label) if url else '')+'</article>'
expertise=[
('Software engineering','Building maintainable systems with C#, .NET and ASP.NET Core, and interfaces with React and TypeScript.','',('C#','.NET','ASP.NET Core','React')),
('Enterprise integrations','Connecting business systems reliably through APIs, messaging, validation and reconciliation.','',('REST','Kafka','Apache Camel','SQL')),
('Software architecture','Solution design, modular boundaries and the trade-offs behind maintainable distributed systems.','',('DDD','Design patterns','Modular architecture')),
('Financial technology','Experience with client lifecycle management, KYC, credit and financial-system integrations.','',('KYC','Client lifecycle','Enterprise systems')),
('Cloud and infrastructure','Deployment, troubleshooting and operational workflows; continuing practical exploration of cloud-native platforms.','',('Azure','AWS','Docker','Kubernetes')),
('AI engineering','An active learning and experimentation area: AI agents, MCP, retrieval-augmented generation and tooling.','',('AI agents','MCP','RAG','Automation'))]
projects=[
('FALE Academy','Free guided learning resources for developers, including C#, algorithms, interview preparation and coding exercises.','Education','https://academy.nyonibongani.com/','Visit Academy',('C#','Learning','Engineering')),
('Community energy monitoring','CPUT honours research project using simulated smart-circuit data, a data ingestion API and dashboard analytics to explore household and community energy usage.','Academic research','/research.html','Research overview',('Python','FastAPI','React')),
('FALE Labs','An environment for practical experiments with software engineering, AI, automation and cloud infrastructure.','Innovation','https://labs.falenyoni.com/','Visit Labs',('Cloud','AI','Experiments')),
('Utano','Collaborative software project exploring the operation of private medical practices, from appointments through billing.','Collaborative project','','',('ASP.NET Core','PostgreSQL','Modular monolith')),
('Indlela','A software project exploring tour booking and travel operations.','Software project','','',('React','Application design'))]
ventures=[
('Falenyoni Holdings','Independent ventures focused on technology, education and thoughtful dialogue.','Company','https://falenyoni.com/','Visit Holdings'),
('FALE Academy','Structured software engineering learning and interview preparation.','Education','https://academy.nyonibongani.com/','Visit Academy'),
('FALE Labs','Experiments, practical labs and emerging technology exploration.','Innovation','https://labs.falenyoni.com/','Visit Labs'),
('FALE Apologetics','A personal Christian-founded study initiative exploring Scripture and theological questions.','Faith and dialogue','https://faith.falenyoni.com/','Visit Apologetics')]
# Read and statically render every original source article, including the one without metadata.
posts=[]
PUBLISHED_POSTS={'setting-up-dual-stack-vpc'}
for name in json.loads((ROOT/'blog-posts/index.json').read_text())['posts']:
    src=(ROOT/'blog-posts'/name).read_text()
    m=re.match(r'^---\s*\n(.*?)\n---\s*\n',src,re.S)
    md=src;meta={}
    if m:
        meta=dict(line.split(':',1) for line in m.group(1).splitlines() if ':' in line)
        meta={k.strip():v.strip() for k,v in meta.items()};md=src[m.end():]
    heading=re.search(r'^#\s+(.+)$',md,re.M)
    title=meta.get('title',heading.group(1) if heading else name)
    if heading: md=md[:heading.start()]+md[heading.end():]
    excerpt=meta.get('excerpt','A practical discussion of static hosting, Markdown content and publishing alternatives.')
    slug=name.removesuffix('.md');path='/blog/'+slug+'.html'
    minutes=max(1,round(len(re.sub(r'```.*?```','',md,flags=re.S).split())/230))
    category=meta.get('category','Web hosting')
    raw_date=meta.get('date','')
    when=date.fromisoformat(raw_date).strftime('%d %b %Y').lstrip('0') if raw_date else 'Archive'
    # Preserve original Markdown and use a real static conversion. No client-side parser.
    html=subprocess.run(['pandoc','--from=gfm','--to=html5','--no-highlight'],input=md,text=True,capture_output=True,check=True).stdout
    meta_line=f'{esc(category)} · {esc(when)} · {minutes} min read'
    body=f'<article class="wrap article"><div class="breadcrumb"><a href="/">Home</a> / <a href="/writing.html">Writing</a></div><p class="eyebrow">{esc(category)}</p><h1>{esc(title)}</h1><p class="small">{meta_line}</p><p class="notice">From the technical writing archive. Examples reflect the original article and may need updating for newer versions.</p>{html}<div class="buttons"><button type="button" class="button secondary" data-share>Share article</button>{btn("/writing.html","All articles")}</div><p role="status" class="small" data-share-status></p></article>'
    write(path,title,excerpt,body,'/writing.html',article=True,noindex=slug not in PUBLISHED_POSTS)
    posts.append(dict(title=title,excerpt=excerpt,category=category,date=when,path=path,minutes=minutes))
published_posts=[p for p in posts if Path(p['path']).stem in PUBLISHED_POSTS]
def postrow(p):
    return f'<article class="article-row"><div><div class="meta">{esc(p["category"])}</div><div class="readtime">{esc(p["date"])} · {p["minutes"]} min read</div></div><div><h3>{link(p["path"],p["title"])}</h3><p>{esc(p["excerpt"])}</p></div></article>'
def sectionhead(title,desc='',url='',label='View all'):
    return f'<div class="section-head"><div><h2>{esc(title)}</h2>'+ (f'<p>{esc(desc)}</p>' if desc else '')+'</div>'+ (link(url,label) if url else '')+'</div>'
# Home
home=f'''<section class="wrap hero" id="profile"><div><p class="eyebrow">Cape Town, South Africa</p><h1>Bongani <span>Nyoni.</span></h1><p class="subtitle">Senior software engineer &amp; founder</p><p class="lead">I build dependable enterprise software, explore emerging technologies and create opportunities through education. My work brings together .NET engineering, system integration and a belief in continuous learning.</p><div class="buttons">{btn('/work.html','Explore my work')}{btn(CV,'Download CV',True,True)}</div>{social()}</div>{portrait()}</section>
<div class="band"><div class="wrap credentials"><div class="credential"><strong>Over a decade</strong><small>Software engineering experience</small></div><div class="credential"><strong>Enterprise systems</strong><small>Financial technology and integrations</small></div><div class="credential"><strong>Builder &amp; lifelong learner</strong><small>Software, research and education</small></div></div></div>
<section class="wrap section">{sectionhead('Areas of expertise','The disciplines that shape my work.','/expertise.html','All expertise')}<div class="grid">{''.join(tile(t,d,tags=tags) for t,d,_,tags in expertise[:3])}</div></section>
<section class="wrap section">{sectionhead('Selected work','Projects across technology, education and applied research.','/work.html','See projects')}<div class="grid">{''.join(tile(t,d,c,u,l,tags) for t,d,c,u,l,tags in projects[:3])}</div></section>
<section class="wrap section">{sectionhead('Technical writing','Practical notes and tutorials on software engineering.','/writing.html','All articles')}<div class="list-rows">{''.join(postrow(p) for p in published_posts[:2])}</div></section>
<section class="wrap section">{sectionhead('Beyond engineering','A collection of independent ventures and a commitment to sharing what I learn.','/ventures.html','Explore ventures')}<p class="lead">Through FALE, I am building platforms for learning, experimentation and thoughtful dialogue. My personal portfolio brings these interests together while each initiative has its own home.</p>{btn('/contact.html','Get in touch')}</section>'''
write('/','Home','Bongani Nyoni, senior software engineer and founder based in Cape Town. Enterprise .NET, system integration, learning and research.',home,'/')
about=intro('About me','I am a software engineer, a founder and a lifelong learner based in Cape Town.')+f'''<section class="wrap section about-layout"><div><h2>Engineering with purpose</h2><p class="lead">I have over a decade of experience designing, developing and supporting software systems. My work spans enterprise applications, financial technology, systems integration and technical problem-solving.</p><p>I enjoy understanding the business behind the software, breaking complex requirements into deliverable work and helping teams build reliable systems. I value careful engineering decisions, clear communication and maintainable code.</p><h2>Learning and building</h2><p>My interests extend to cloud infrastructure, software architecture and AI engineering. I use practical projects and research to deepen my understanding, then share what I learn through technical writing and FALE Academy.</p><h2>Education</h2><p><strong>Bachelor of Engineering Technology Honours in Computer Engineering</strong>, Cape Peninsula University of Technology (2026, awaiting graduation).</p><p>As part of this programme, I completed an academic project on community energy monitoring and data-driven systems.</p><p><strong>BSc Honours in Computer Science</strong>, National University of Science and Technology, Zimbabwe (2013).</p><div class="buttons">{btn('/experience.html','Career experience')}{btn('/research.html','Research',True)}</div></div>{portrait()}</section>'''
write('/about.html','About','About Bongani Nyoni, software engineer, founder and lifelong learner.',about,'/about.html')
roles=[
('November 2024 - Present','Senior Backend Developer (.NET)','Sonata One','Backend engineering for Transfer Agency and KYC platforms, including C#/.NET, CQRS and MediatR, solution design, enterprise integrations, automated testing, code reviews and production support.'),
('August 2021 - November 2024','Software Developer (.NET)','Kaha / Fenergo','Enterprise client lifecycle management and KYC, cloud SaaS and on-premises platforms, AWS and Azure integrations, ETL pipelines, IPv6 networking, solution delivery and mentoring.'),
('2020 - 2021','Developer, .NET','Capitec Bank','Financial systems development, releases, production support and quality reviews.'),
('2018 - 2020','Software developer','Haefele Software','Application and database development, code reviews, prototyping, testing and supporting client production systems.'),
('2014 - 2018','Systems analyst / developer','Shearwater Adventures','Reservations, point of sale, scheduling and third-party integrations, including REST APIs and operational software.')]
experience=intro('Experience','A career spanning business applications, financial systems, integrations and delivery.')+f'''<section class="wrap narrow section"><h2>Career journey</h2><ol class="timeline">{''.join(f'<li><time>{esc(period)}</time><div><h3>{esc(role)}</h3><span class="employer">{esc(org)}</span><p>{esc(desc)}</p></div></li>' for period,role,org,desc in roles)}</ol><div class="callout"><p>Download my CV for a fuller overview of my experience and technical expertise, or connect with me on LinkedIn.</p><div class="buttons">{btn(CV,'Download CV',download=True)}{btn(LINKEDIN,'LinkedIn',True)}</div></div><h2 class="spaced-heading">How I work</h2><div class="grid two">{tile('Solution design','Clarify requirements, think through trade-offs and design for maintainability.')}{tile('Delivery and support','Deliver incrementally, review changes and investigate production issues.')}{tile('Collaboration','Work with engineers, analysts, QA and stakeholders; support junior developers.')}{tile('Continuous improvement','Learn through practical problems, prototyping and documentation.')}</div></section>'''
write('/experience.html','Experience','Professional experience in enterprise software, .NET, integration and financial technology.',experience,'/experience.html')
expert=intro('Expertise','My professional engineering strengths and the technology areas I continue to explore.')+f'''<section class="wrap section"><div class="grid two">{''.join(tile(t,d,'Professional focus' if i<4 else 'Professional practice & ongoing learning' if i==4 else 'Exploration and learning',tags=tags) for i,(t,d,_,tags) in enumerate(expertise))}</div><div class="buttons">{btn('/work.html','Selected work')}{btn('/experience.html','Career experience',True)}</div></section>'''
write('/expertise.html','Expertise','Engineering expertise in .NET, architecture, enterprise integrations, financial technology, cloud and AI exploration.',expert,'/work.html')
work=intro('Selected work','Projects that reflect different aspects of my engineering, research and learning.')+f'''<section class="wrap section"><div class="grid two">{''.join(tile(t,d,c,u,l,tags) for t,d,c,u,l,tags in projects)}</div><div class="callout"><h3>More about my work</h3><p>Some initiatives are experiments, collaborative projects or work in development, rather than released commercial products.</p><div class="buttons">{btn('/expertise.html','Explore expertise')}{btn('/ventures.html','Ventures',True)}{btn(GITHUB,'GitHub',True)}</div></div></section>'''
write('/work.html','Selected work','Selected software development, education and research projects by Bongani Nyoni.',work,'/work.html')
research=intro('Research','Applied technology, practical investigation and learning from evidence.')+'''<section class="wrap narrow section"><h2>Community energy monitoring</h2><p class="lead">As part of my Bachelor of Engineering Technology Honours in Computer Engineering at Cape Peninsula University of Technology (CPUT), I completed an academic project exploring how energy consumption data can be collected, validated and presented to support comparison and analysis at community level.</p><p>The prototype uses simulated smart-circuit-controller data, a FastAPI ingestion and analytics backend, and a React dashboard. It provides an environment to examine ingestion workflows, data quality and comparative visualisation without treating simulated data as real-world measurements.</p><h3>Research interests</h3><ul><li>Energy monitoring and applied data analytics</li><li>Reliable ingestion and integration pipelines</li><li>Cloud infrastructure and distributed systems</li><li>Engineering evaluation, validation and reproducibility</li></ul><p>Research summaries and publication references can be added here as they are ready for public release.</p></section>'''
write('/research.html','Research','Community energy monitoring research and applied engineering interests.',research,'/work.html')
writing=intro('Writing','Practical notes and tutorials on software engineering and cloud infrastructure.')+f'<section class="wrap narrow section"><div class="list-rows">{"".join(postrow(p) for p in published_posts)}</div></section>'
write('/writing.html','Writing','Technical writing about C#, web development, AWS and software engineering.',writing,'/writing.html')
ven=intro('Ventures','Independent initiatives in learning, technology and thoughtful dialogue.')+f'<section class="wrap section"><div class="grid two">{"".join(tile(t,d,c,u,l) for t,d,c,u,l in ventures)}</div></section>'
write('/ventures.html','Ventures','Falenyoni Holdings, FALE Academy, FALE Labs and FALE Apologetics.',ven,'/work.html')
contact=intro('Contact','For professional enquiries, collaborations or conversations about engineering and learning.')+f'''<section class="wrap section contact-layout"><div><h2>Let's connect</h2><p>Use the form or reach out through one of my existing professional channels.</p><ul class="contact-list"><li><strong>Email</strong>{link(EMAIL,'b.nyoni1101@gmail.com')}</li><li><strong>LinkedIn</strong>{link(LINKEDIN,'linkedin.com/in/bonganinyoni')}</li><li><strong>GitHub</strong>{link(GITHUB,'github.com/Falenyoni')}</li></ul><div class="callout"><h3>Company enquiries</h3><p>For corporate matters, partnerships or queries about FALE ventures, use the Holdings website.</p>{link('https://falenyoni.com/','Falenyoni Holdings')}</div></div>
<form id="contact-form" class="form" method="post"><h2>Send a message</h2><p class="small">Please do not include confidential, financial or sensitive personal information.</p><div class="honeypot" aria-hidden="true"><label for="website">Leave blank</label><input id="website" name="website" tabindex="-1" autocomplete="off"></div>
<div class="field"><label for="name">Name</label><input id="name" name="name" autocomplete="name" required minlength="2" maxlength="50"></div><div class="field"><label for="email">Email address</label><input id="email" name="email" type="email" autocomplete="email" required maxlength="254"></div><div class="field"><label for="subject">Subject (optional)</label><input id="subject" name="subject" maxlength="100"></div><div class="field"><label for="message">Message</label><textarea id="message" name="message" required minlength="20" maxlength="2000" rows="6"></textarea><small><span id="char-count">0</span>/2000 characters (minimum 20)</small></div><div class="field"><label for="captcha" id="captcha-question">Security check</label><input id="captcha" name="captcha" required type="number" min="0" max="20" inputmode="numeric"></div>
<p class="small">Your message is used to respond to your enquiry. <a href="/privacy.html">Privacy information</a>.</p><button id="submit-btn" type="submit" class="button" disabled>Send message</button><div id="form-message" class="status" role="status" aria-live="polite"></div><noscript><p>Please enable JavaScript or contact me directly by email.</p></noscript></form></section>'''
write('/contact.html','Contact','Contact Bongani Nyoni for professional enquiries and collaborations.',contact,'/contact.html',contact=True)
privacy=intro('Privacy information','Information about the operation of this personal portfolio and contact form.')+'''<section class="wrap narrow section"><h2>Contact information</h2><p>The contact form collects your name, email address, optional subject and message so that I can respond to your enquiry. Email delivery is provided by EmailJS; the service processes submitted information under its own terms. Please avoid sharing sensitive or confidential data. Messages may be retained for responding to enquiries and record-keeping as appropriate.</p><h2>Website preferences and hosting</h2><p>The website saves your theme preference in your browser. This redesign does not add advertising, tracking pixels or analytics. The hosting and content delivery services may process standard access information as part of serving and protecting the website. External sites have their own privacy policies.</p><h2>Questions or corrections</h2><p>To enquire about your information or request a correction, contact <a href="mailto:b.nyoni1101@gmail.com">me by email</a>.</p></section>'''
write('/privacy.html','Privacy information','Information about personal portfolio contact form and browser preferences.',privacy,'')
urls=['/','/about.html','/experience.html','/expertise.html','/work.html','/research.html','/writing.html','/ventures.html','/contact.html']+[p['path'] for p in published_posts]
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{SITE+u}</loc></url>' for u in urls)+'</urlset>\n')
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+SITE+'/sitemap.xml\n')
print('Built',10+len(posts),'static pages;',len(published_posts),'listed article(s); original Markdown retained and CV linked.')
