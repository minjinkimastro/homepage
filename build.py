#!/usr/bin/env python3
"""Build the homepage from simple Markdown using Python's standard library only."""
from pathlib import Path
from html import escape
import re, shutil
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'dist'

def inline(text):
    text=escape(text,quote=True)
    text=re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+|assets/[^\s)]+)\)',r'<a href="\2">\1</a>',text)
    return re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',text)

def slug(text):
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    return re.sub(r'[^a-z0-9]+','-',text.lower()).strip('-')

def markdown(text, bold_starred=False):
    out=[]; in_list=False; in_section=False; ids=[]
    for line in text.splitlines():
        line=line.strip()
        if not line:
            if in_list: out.append('</ul>'); in_list=False
            continue
        if line.startswith('# '): continue
        if line.startswith('## '):
            if in_list: out.append('</ul>'); in_list=False
            if in_section: out.append('</section>')
            title=line[3:]; ident=slug(title); ids.append((ident,title)); in_section=True
            out.append(f'<section class="content-section" id="{ident}"><h2>{inline(title)}</h2>')
        elif line.startswith('!['):
            m=re.fullmatch(r'!\[(.*?)\]\((.*?)\)',line)
            if m: out.append(f'<figure><img src="{escape(m[2])}" alt="{escape(m[1])}" loading="lazy"></figure>')
        elif line.startswith('- '):
            if not in_list: out.append('<ul>'); in_list=True
            entry = inline(line[2:])
            if bold_starred and line.rstrip().endswith('*'):
                entry = '<strong>'+entry+'</strong>'
            out.append('<li>'+entry+'</li>')
        else:
            if in_list: out.append('</ul>'); in_list=False
            out.append('<p>'+inline(line)+'</p>')
    if in_list: out.append('</ul>')
    if in_section: out.append('</section>')
    return '\n'.join(out),ids

def build():
    OUT.mkdir(exist_ok=True)
    shutil.copytree(ROOT/'assets',OUT/'assets',dirs_exist_ok=True)
    template=(ROOT/'templates/page.html').read_text()
    navitems=[('index.html','Home'),('research.html','Research'),('publications.html','Publications'),('cv.html','CV')]
    for key,title,kicker,description in [
        ('home','Home','Astronomy · Yonsei University','Exploring active galactic nuclei, their host galaxies, and the evolution of nearby galaxies.'),
        ('research','Research','Questions at the heart of galaxies','Black holes, their host galaxies, and the changing universe.'),
        ('publications','Publications','Journal articles & manuscripts','Research across active galaxies, black holes, infrared surveys, and galaxy evolution.'),
        ('cv','Curriculum vitae','Education · Experience · Community','Academic appointments, research, service, and students.')]:
        source=(ROOT/'content'/f'{key}.md').read_text()
        body,ids=markdown(source, bold_starred=(key=='publications'))
        filename='index.html' if key=='home' else key+'.html'
        nav=''.join(f'<a href="{url}"'+(' aria-current="page"' if url==filename else '')+f'>{label}</a>' for url,label in navitems)
        side='<aside class="section-nav" aria-label="On this page"><p class="eyebrow">On this page</p>'+''.join(f'<a href="#{i}">{escape(t)}</a>' for i,t in ids)+'</aside>'
        tools=''
        if key=='publications':
            count=sum(1 for l in source.splitlines() if l.startswith('- '))
            tools=f'<div class="pub-tools" hidden><label for="pub-search">Search publications</label><input type="search" id="pub-search" placeholder="Title, author, journal, or year" autocomplete="off"><p id="pub-count" role="status">{count} publications & manuscripts</p></div><p id="no-results" hidden>No publications match your search.</p>'
        if key=='cv': tools='<button class="print-button" type="button" hidden>Print / Save as PDF</button>'
        if key=='home':
            intro = markdown(source.split('## ')[0])[0]
            hero='''<section class="hero"><div class="hero-inner"><h1>Minjin Kim</h1><p class="hero-role">Associate Professor of Astronomy · Yonsei University</p><p class="hero-description">Active galactic nuclei, nearby galaxies, and infrared space surveys.</p></div><p class="hero-caption">AGN and relativistic jets · Artist’s illustration</p></section>'''
            body=f'''<section class="home-summary"><div class="home-summary-main"><h2>About</h2>{intro}</div><div class="home-summary-side"><h2>Research</h2><p>Active galactic nuclei and host galaxies<br>Nearby galaxy evolution<br>SPHEREx and PRIMA</p><p class="simple-links"><a href="research.html">Research</a> · <a href="publications.html">Publications</a> · <a href="cv.html">CV</a></p></div></section>'''
            main=f'{hero}<div class="wrap">{body}</div>'
        else:
            main=f'<header class="page-header wrap"><p class="eyebrow">{kicker}</p><h1>{title}</h1><p>{description}</p>{tools}</header><div class="wrap page-grid">{side}<article class="prose {key}" id="page-content">{body}</article></div>'
        page=template.replace('{{TITLE}}',title+' · Minjin Kim').replace('{{NAV}}',nav).replace('{{MAIN}}',main).replace('{{CLASS}}',key)
        (OUT/filename).write_text(page)
    (OUT/'.nojekyll').touch()
    print('Built four pages in dist/')
if __name__=='__main__': build()
