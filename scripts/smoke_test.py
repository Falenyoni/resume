"""Static links, accessibility basics and browser smoke tests. Start a local HTTP server first."""
from pathlib import Path
from urllib.parse import unquote,urlsplit
from lxml import html
import os,sys
ROOT=Path(__file__).resolve().parents[1]
pages=list(ROOT.glob('*.html'))+list((ROOT/'blog').glob('*.html'))
external_count=0
for p in pages:
    tree=html.parse(str(p));assert len(tree.xpath('//h1'))==1,p
    assert tree.xpath('//meta[@name="description"]'),p
    assert tree.xpath('//link[@rel="canonical"]'),p
    for a in tree.xpath('//a[@href]'):
        href=a.get('href')
        parsed=urlsplit(href)
        external=(parsed.scheme in ('http','https') or href.startswith('//')) and parsed.hostname not in ('nyonibongani.com','www.nyonibongani.com')
        if external:
            assert a.get('target') == '_blank',(p,href)
            assert {'noopener','noreferrer'} <= set(a.get('rel','').split()),(p,href)
            external_count+=1
        else:
            assert a.get('target') != '_blank',(p,href)
    for url in tree.xpath('//@href|//@src'):
        if url.startswith('/') and not url.startswith('//'):
            path=ROOT/unquote(urlsplit(url).path.lstrip('/'))
            if path.is_dir():path=path/'index.html'
            assert path.is_file(),(p,url)
published='/blog/setting-up-dual-stack-vpc.html'
for p in [ROOT/'index.html',ROOT/'writing.html']:
    doc=html.parse(str(p))
    assert doc.xpath('//article[contains(concat(" ",normalize-space(@class)," ")," article-row ")]//h3/a/@href')==[published],p
assert 'https://nyonibongani.com'+published in (ROOT/'sitemap.xml').read_text()
for p in (ROOT/'blog').glob('*.html'):
    if p.name != 'setting-up-dual-stack-vpc.html':
        assert html.parse(str(p)).xpath('//meta[@name="robots" and contains(@content,"noindex")]'),p
        assert 'https://nyonibongani.com/blog/'+p.name not in (ROOT/'sitemap.xml').read_text(),p
print(f'Passed static checks on {len(pages)} pages: heading, SEO metadata, local links, and {external_count} secure external new-tab links.')
if '--static-only' in sys.argv:
    sys.exit(0)
from playwright.sync_api import sync_playwright
base=os.environ.get('PORTFOLIO_BASE_URL','http://127.0.0.1:8791')
with sync_playwright() as pw:
    browser=pw.chromium.launch(**({'executable_path':os.environ['CHROMIUM_PATH']} if os.environ.get('CHROMIUM_PATH') else {}),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('https://cdn.jsdelivr.net/npm/@emailjs/browser@3/dist/email.min.js',lambda r:r.fulfill(content_type='application/javascript',body='window.emailjs={init(){},send(s,t,p){window.mockDelivery={s,t,p};return Promise.resolve({status:200})}}'))
    page.goto(base+'/');page.wait_for_load_state('networkidle')
    assert page.get_by_role('heading',name='Bongani Nyoni.').is_visible()
    assert page.locator('.portrait img').evaluate('(e)=>e.complete && e.naturalWidth>0')
    page.screenshot(path='/tmp/portfolio-desktop.png',full_page=False)
    page.get_by_role('button',name='Switch to dark mode').click()
    assert page.locator('html').get_attribute('data-theme')=='dark'
    page.get_by_role('link',name='About',exact=True).first.click()
    assert page.locator('html').get_attribute('data-theme')=='dark'
    page.get_by_role('button',name='Switch to light mode').click()
    for p in pages:
        u='/'+str(p.relative_to(ROOT))
        assert page.goto(base+u).status==200
        assert page.locator('main h1').is_visible()
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),u
    page.goto(base+'/writing.html')
    assert page.locator('.article-row').count()==1
    page.get_by_role('link',name='Setting Up a Dual-Stack VPC Using AWS CDK in C#').click()
    assert page.locator('pre').count()>0
    page.goto(base+'/contact.html')
    page.locator('#name').fill('Test Visitor');page.locator('#email').fill('test@example.com');page.locator('#subject').fill('Test message');page.locator('#message').fill('This is a synthetic test of the contact form.')
    page.locator('#captcha').fill('0');page.locator('#submit-btn').click()
    assert 'incorrect' in page.locator('#form-message').inner_text()
    nums=page.locator('#captcha-question').inner_text().split()
    page.locator('#captcha').fill(str(int(nums[2])+int(nums[4].rstrip('?'))));page.locator('#submit-btn').click()
    assert 'has been sent' in page.locator('#form-message').inner_text()
    delivered=page.evaluate('window.mockDelivery')
    assert delivered['s']=='service_v2nktbe' and delivered['t']=='template_gmbr202'
    assert delivered['p']['email']=='test@example.com'
    page.set_viewport_size({'width':375,'height':812});page.goto(base+'/')
    page.screenshot(path='/tmp/portfolio-mobile.png',full_page=False)
    assert not page.locator('#site-nav').is_visible()
    page.get_by_role('button',name='Open menu').click();assert page.locator('#site-nav').is_visible()
    page.screenshot(path='/tmp/portfolio-mobile-menu.png',full_page=False)
    page.keyboard.press('Escape');assert not page.locator('#site-nav').is_visible()
    for p in pages:
        u='/'+str(p.relative_to(ROOT))
        page.goto(base+u)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),u
    page.goto(base+'/');page.get_by_role('button',name='Switch to dark mode').click()
    page.screenshot(path='/tmp/portfolio-mobile-dark.png',full_page=False)
    assert not errors,errors
    browser.close()
print(f'Passed: {len(pages)} pages, local links, images, article rendering, mobile layout/menu, persistent theme and mocked EmailJS success/error flow.')
