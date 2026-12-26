#!/usr/bin/env python3
"""Generate the public-facing CV. Requires ReportLab and Liberation Sans fonts."""
from pathlib import Path
import os, shutil
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, KeepTogether, HRFlowable

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'Bongani-Nyoni-CV.pdf'
FONT_DIR = Path(os.environ.get('CV_FONT_DIR', '/usr/share/fonts/truetype/liberation'))
for name, fn in [('Sans','LiberationSans-Regular.ttf'),('Sans-Bold','LiberationSans-Bold.ttf'),('Sans-Italic','LiberationSans-Italic.ttf'),('Sans-BoldItalic','LiberationSans-BoldItalic.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(FONT_DIR/fn)))
pdfmetrics.registerFontFamily('Sans', normal='Sans',bold='Sans-Bold',italic='Sans-Italic',boldItalic='Sans-BoldItalic')

INK = colors.HexColor('#202921')
GREEN = colors.HexColor('#355440')
MUTED = colors.HexColor('#4D5C53')
BRONZE = colors.HexColor('#876447')
LINE = colors.HexColor('#D6DED5')

def style(name, **kw):
    return ParagraphStyle(name,fontName='Sans',fontSize=10.3,leading=13.8,textColor=INK,spaceAfter=0,**kw)
styles = {
    'name':ParagraphStyle('name',fontName='Sans-Bold',fontSize=30,leading=34,textColor=INK),
    'headline':ParagraphStyle('headline',fontName='Sans-Bold',fontSize=13.0,leading=17,textColor=GREEN,spaceBefore=3),
    'contact':ParagraphStyle('contact',fontName='Sans',fontSize=9.4,leading=13,textColor=MUTED,spaceBefore=5),
    'section':ParagraphStyle('section',fontName='Sans-Bold',fontSize=12.3,leading=15,textColor=GREEN,spaceBefore=13,spaceAfter=5,keepWithNext=True),
    'body':style('body'),
    'skills':ParagraphStyle('skills',fontName='Sans',fontSize=9.9,leading=13.5,textColor=INK,spaceAfter=2),
    'role':ParagraphStyle('role',fontName='Sans-Bold',fontSize=11.5,leading=14.6,textColor=INK,spaceBefore=9,spaceAfter=2,keepWithNext=True),
    'date':ParagraphStyle('date',fontName='Sans',fontSize=9.4,leading=12,textColor=MUTED,spaceAfter=4,keepWithNext=True),
    'bullet':ParagraphStyle('bullet',fontName='Sans',fontSize=10.1,leading=13.3,textColor=INK,leftIndent=13,firstLineIndent=0,bulletIndent=1,spaceAfter=3),
    'small':ParagraphStyle('small',fontName='Sans',fontSize=9.6,leading=13,textColor=MUTED,spaceAfter=2),
}
story=[]
def p(t,k='body'):return Paragraph(t,styles[k])
def add(t,k='body'):story.append(p(t,k))
def link(url, label):return f'<link href="{escape(url)}" color="#355440">{escape(label)}</link>'
def section(t):
    add(t,'section')
    story.append(HRFlowable(width='100%',thickness=.65,color=LINE,spaceBefore=0,spaceAfter=6))
def role(title,company,dates,summary,bullets):
    story.append(KeepTogether([p(f'{escape(title)}  |  {escape(company)}','role'),p(escape(dates),'date'),p(escape(summary),'body')]))
    story.append(Spacer(1,4))
    for item in bullets:
        story.append(Paragraph(escape(item),styles['bullet'],bulletText='•'))
def education(degree,school,dates):
    story.append(KeepTogether([p(escape(degree),'role'),p(f'{escape(school)}  |  {escape(dates)}','date')]))

# Page 1: positioning, technical skills, recent relevant experience.
add('Bongani Nyoni','name')
add('Senior Software Engineer | C# / .NET | Enterprise &amp; Distributed Systems','headline')
add('Cape Town, South Africa  |  '+link('mailto:b.nyoni1101@gmail.com','b.nyoni1101@gmail.com')+'<br/>'+link('https://www.linkedin.com/in/bonganinyoni/','linkedin.com/in/bonganinyoni')+'  |  '+link('https://github.com/Falenyoni','github.com/Falenyoni')+'  |  '+link('https://nyonibongani.com/','nyonibongani.com'),'contact')

section('Professional profile')
add('Senior software engineer with over a decade of professional experience building and supporting enterprise software. Focused on C#/.NET, backend engineering, distributed systems and secure financial services platforms, including Transfer Agency, KYC, Client Lifecycle Management, Credit Enablement and Loan Origination. Experienced in solution design, enterprise integrations, cloud technologies, code quality and technical collaboration.')

section('Technical expertise')
for label, value in [
    ('Backend & languages','C#, .NET, ASP.NET Core, EF Core, SQL, JavaScript, TypeScript, Python'),
    ('Architecture','DDD, Clean Architecture, CQRS, MediatR, microservices, event-driven design, REST APIs'),
    ('Data & integration','SQL Server, PostgreSQL, Oracle, Kafka, ActiveMQ, Azure Service Bus, Apache Camel'),
    ('Cloud & delivery','Azure, AWS (S3, Lambda, VPC, SQS), Docker, Kubernetes, CI/CD, Git'),
    ('Quality & frontend','Unit and integration testing, TDD, xUnit, code reviews, React, Angular'),
]:
    add(f'<b>{escape(label)}:</b> {escape(value)}','skills')

section('Professional experience')
role('Senior Backend Developer (.NET)','Sonata One','November 2024 - Present  |  South Africa',
     'Developing secure enterprise financial services software, with a focus on Transfer Agency and KYC platforms.',[
    'Design and develop backend systems using C# and .NET; contribute to solution architecture and integration design.',
    'Apply CQRS, MediatR and dedicated read models to separate command and query responsibilities.',
    'Collaborate with technical leads, product owners and stakeholders to align solutions with business requirements.',
    'Develop and maintain automated unit and integration tests, review code and improve maintainability.',
    'Investigate production incidents and contribute corrective changes, technical standards and end-to-end delivery.',
])
role('Software Developer (.NET)','Kaha / Fenergo','August 2021 - November 2024  |  Cape Town, South Africa',
     'Developed client lifecycle management and KYC solutions for international financial institutions, including BMO, ANZ and Standard Chartered Bank.',[
    'Contributed to multi-tenant cloud SaaS and on-premises enterprise applications; built .NET integrations using AWS services.',
    'Developed ETL pipelines with Azure Blob Storage and Azure Service Bus.',
    'Designed IPv6-based AWS VPC subnet networking to reduce reliance on public IPv4 addressing.',
    'Contributed to technical requirements, solution design, testing, production deployments, incident investigations and mentoring.',
])

# Page 2: career foundations, education and independent work.
story.append(PageBreak())
section('Professional experience (continued)')
role('Developer (.NET)','Capitec Bank','2020 - 2021  |  Cape Town, South Africa',
     'Developed and supported banking applications as part of an enterprise software delivery team.',[
    'Implemented features from technical specifications, supported testing and production releases.',
    'Provided standby production support, investigated defects and supported junior developers.',
])
role('Software Developer','Haefele Software','2018 - 2020  |  Cape Town, South Africa',
     'Developed and maintained software applications and database components for enterprise clients.',[
    'Implemented application features and database changes; participated in code reviews and QA/UAT.',
    'Supported deployments, production environments and mentoring of interns and junior developers.',
    'Researched and prototyped new technologies to inform delivery decisions.',
])
role('Systems Analyst / Software Developer','Shearwater Adventures','2014 - 2018  |  Victoria Falls, Zimbabwe',
     'Developed business-critical software supporting reservations, point of sale, vehicle management, scheduling and daily operations.',[
    'Built full-stack C#, ASP.NET, WPF and WinForms applications, REST APIs and third-party integrations.',
    'Contributed to business analysis, project management, sprint planning and code reviews.',
    'Supported production systems, software deployments and infrastructure troubleshooting.',
])
add('<b>Earlier experience:</b> System Consultant, Soft-IT Consultants International (2011 - 2012); Data Capture Clerk, National Railways of Zimbabwe Contributory Pension Fund (2014).','small')
section('Education')
education('Bachelor of Engineering Technology Honours in Computer Engineering','Cape Peninsula University of Technology (CPUT)','2026 - Awaiting graduation')
add('<b>Research project:</b> Community energy monitoring and data-driven systems, exploring data ingestion, validation and comparative energy analytics.','small')
education('Bachelor of Science Honours in Computer Science','National University of Science and Technology, Zimbabwe','2013')

section('Independent work')
add('<b>Founder, Falenyoni Holdings:</b> Independent technology, education and learning initiatives, including FALE Academy and FALE Labs. '+link('https://falenyoni.com/','falenyoni.com'))
story.append(Spacer(1,5))
add('<b>Technical writing:</b> '+link('https://nyonibongani.com/blog/setting-up-dual-stack-vpc.html','Setting Up a Dual-Stack VPC Using AWS CDK in C#')+'.')

def footer(canvas,doc):
    w,h=A4
    canvas.setStrokeColor(LINE);canvas.setLineWidth(.65);canvas.line(46,37,w-46,37)
    canvas.setFillColor(MUTED);canvas.setFont('Sans',8.5)
    canvas.drawString(46,24,'Bongani Nyoni   |   Public CV')
    canvas.drawRightString(w-46,24,f'{doc.page}')
    if doc.page>1:
        canvas.setFont('Sans-Bold',9);canvas.drawString(46,h-27,'Bongani Nyoni')
        canvas.setFont('Sans',9);canvas.drawRightString(w-46,h-27,'Senior Software Engineer')

OUT.parent.mkdir(parents=True,exist_ok=True)
doc=SimpleDocTemplate(str(OUT),pagesize=A4,leftMargin=46,rightMargin=46,topMargin=38,bottomMargin=48,title='Bongani Nyoni | Senior Software Engineer',author='Bongani Nyoni',subject='Public curriculum vitae',pageCompression=1)
doc.build(story,onFirstPage=footer,onLaterPages=footer)
shutil.copyfile(OUT, ROOT / "assets" / "Bongani -Nyoni-CV.pdf")
print(OUT)
