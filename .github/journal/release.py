#!/usr/bin/env python3
"""Release approved journal posts whose day has come. Standard library only.

A post goes out only when all of these hold:
  1. its text is in .github/journal/posts/<slug>.json
  2. .github/journal/approved.json lists that slug with a day and the fingerprint of the exact text the owner approved
  3. the day has arrived (US Eastern) and "hold" is not set
Any change to an approved text changes its fingerprint, and the post stays in until it is approved again.

  release.py            release what is due (at most one post a run)
  release.py --check    say what would happen, change nothing
  release.py --print    fingerprints of every waiting text
"""
import sys,os,re,json,html,hashlib,datetime
from zoneinfo import ZoneInfo
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(HERE,'..','..'))
SITE='https://scyachtmanagement.com'
rd=lambda f:open(f,encoding='utf-8').read()
def wr(f,t):
    os.makedirs(os.path.dirname(f) or '.',exist_ok=True); open(f,'w',encoding='utf-8').write(t)
def once(t,a,b):
    if t.count(a)!=1: raise SystemExit(f'expected exactly one {a[:60]!r}, found {t.count(a)}')
    return t.replace(a,b)
esc=lambda s:html.escape(s,quote=True)
def inl(t):
    t=html.escape(t,quote=False)
    t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
    t=re.sub(r'\[([^\]]+)\]\(L:([a-z0-9\-/]*)\)',r"<a href='/\2/'>\1</a>",t)
    return re.sub(r'\[([^\]]+)\]\((https://[^)\s]+)\)',r"<a href='\2' rel='noopener'>\1</a>",t)
def md(src,cls='rates'):
    out=[];L=src.strip().split('\n');i=0
    while i<len(L):
        l=L[i]
        if l.startswith('## '): out.append(f'<h2>{inl(l[3:])}</h2>');i+=1
        elif l.startswith('- '):
            it=[]
            while i<len(L) and L[i].startswith('- '): it.append(inl(L[i][2:]));i+=1
            out.append("<ul class='ticks'>"+''.join(f'<li>{x}</li>' for x in it)+'</ul>')
        elif re.match(r'\d+\. ',l):
            it=[]
            while i<len(L) and re.match(r'\d+\. ',L[i]): it.append(inl(L[i].split('. ',1)[1]));i+=1
            out.append("<ol class='steps'>"+''.join(f'<li>{x}</li>' for x in it)+'</ol>')
        elif l.startswith('|'):
            rows=[]
            while i<len(L) and L[i].startswith('|'): rows.append([inl(c.strip()) for c in L[i].strip('|').split('|')]);i+=1
            assert len({len(r) for r in rows})==1,rows[0]
            out.append(f"<div class='scroll'><table class='{cls}'><thead><tr>"+''.join(f'<th>{c}</th>' for c in rows[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows[1:])+'</tbody></table></div>')
        elif l.strip(): out.append(f'<p>{inl(l)}</p>');i+=1
        else: i+=1
    return '\n'.join(out)
def img(x,R,cls='',eager=False):
    n=x['img']; w,h=x['w'],x['h']
    ss=f" srcset='{R}img/{n}-sm.webp 900w, {R}img/{n}.webp {w}w' sizes='{'100vw' if eager else '(max-width: 900px) 100vw, 50vw'}'" if os.path.exists(f'img/{n}-sm.webp') else ''
    return f"<img class='{cls}' src='{R}img/{n}.webp'{ss} alt='{esc(x['alt'])}' width='{w}' height='{h}' "+("fetchpriority='high'>" if eager else "loading='lazy' decoding='async'>")
def og(n):
    assert os.path.exists(f'img/og/{n}.jpg'),n
    return f'{SITE}/img/og/{n}.jpg'
FAQ={}; TODAY=''; TPL=''
h1=lambda s:re.sub(r'\*(.+?)\*',r'<em>\1</em>',html.escape(s,quote=False)); plain=lambda s:s.replace('*','')
qs=lambda x:[q for q,_ in x["faqs"]]
def faqs(x):
    return "<section class='band'><div class='wrap narrow'><p class='eyebrow'>Before you call</p><h2>Questions owners ask</h2>"+''.join(f"<details class='qa'><summary>{html.escape(q,quote=False)}</summary><p>{html.escape(FAQ[q],quote=False)}</p></details>" for q in qs(x))+"<p class='more'><a href='/faq/'>All questions and answers →</a></p></div></section>"
# Owner rule, Dec 31 2026: every journal post carries this note
NOTE="<p class='note pull'><b>General information only.</b> This article is not professional, legal or safety advice for your vessel. Boats, equipment, conditions and local rules differ, so follow the manufacturer's instructions and ask a qualified marine professional before you act on it. <a href='/terms-of-use/'>Terms of use</a></p>"
NOTE_MD="*General information only. This article is not professional, legal or safety advice for your vessel. Boats, equipment, conditions and local rules differ, so follow the manufacturer's instructions and ask a qualified marine professional before you act on it.*"
CTA="""<section class='band cta'><div class='wrap'><p class='eyebrow light'>Next step</p>
<h2>Start with a <em>walk-through</em></h2>
<p>We come aboard, note the condition of the vessel and its systems, and send you a written scope with pricing.</p>
<p class='btns'><a class='btn red' href='/contact/'>Request a vessel walk-through</a> <a class='btn ghost' href='tel:+17726310000'>Call 772-631-0000</a></p></div></section>"""
def ld(slug,x,crumbs,extra):
    u=f'{SITE}/{slug}/'
    g=[{"@type":"WebPage","@id":u+"#webpage","url":u,"name":x['title'],"description":x['desc'],"isPartOf":{"@id":SITE+"/#website"},"about":{"@id":SITE+"/#business"},"dateModified":TODAY,"inLanguage":"en-US"},
       {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":SITE+p} for i,(n,p) in enumerate(crumbs)]}]+extra
    if x.get('faqs'): g.append({"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":FAQ[q]}} for q in qs(x)]})
    return json.dumps({"@context":"https://schema.org","@graph":g},ensure_ascii=False,indent=1)
def shell(slug,x,main,crumbs,extra,ogtype='website',headextra='',hero=None,eyebrow='',heroalt=''):
    d=slug.count('/')+1; R='../'*d; t=TPL
    head=t[:t.index('<title>')]+f"<title>{html.escape(x['title'],quote=False)}</title>\n\n"+f"""<meta name="description" content="{esc(x['desc'])}">
<link rel="canonical" href="{SITE}/{slug}/">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#0a2147">
<meta property="og:type" content="{ogtype}">{headextra}
<meta property="og:site_name" content="Spencer Christopher Yacht Management">
<meta property="og:title" content="{esc(x['title'])}">
<meta property="og:description" content="{esc(x['desc'])}">
<meta property="og:url" content="{SITE}/{slug}/">
<meta property="og:image" content="{og(hero)}">
"""
    mid=t[t.index('<meta property="og:image:width"'):t.index('<script type="application/ld+json">')]
    body=t[t.index('</head>'):t.index("<header class='hero'>")]
    foot=t[t.index('</main>'):]
    cr="<nav class='crumbs wrap' aria-label='Breadcrumb'>"+' / '.join([f"<a href='{p}'>{n}</a>" for n,p in crumbs[:-1]]+[f'<span>{crumbs[-1][0]}</span>'])+'</nav>'
    heroh=f"<header class='hero'>{img(x,'@@',eager=True)}\n<div class='wrap'><p class='eyebrow light'>{html.escape(eyebrow,quote=False)}</p><h1>{h1(x['h1'])}</h1>\n\n</div></header>\n"
    sh=lambda s:s.replace('../',R)
    wr(f'{slug}/index.html',head+sh(mid)+'<script type="application/ld+json">'+ld(slug,x,crumbs,extra)+'</script>\n'+sh(body)+heroh.replace('@@',R)+cr+'\n<main id="main">\n'+main.replace('@@',R)+'\n'+sh(foot))
def make_post(x,day):
    dt=datetime.date.fromisoformat(day); nice=f"{dt:%B} {dt.day}, {dt.year}"; words=len(x['md'].split())+len(x['answer'].split())
    slug='blog/'+x['slug']
    b=f"""<section class='band'><div class='wrap narrow prose post'>
<p class='meta'>Published {nice} · {max(2,round(words/220))} minute read · Spencer Christopher Yacht Management</p>
<div class='answer'><p class='eyebrow'>The short answer</p><p>{inl(x['answer'])}</p></div>
{md(x['md'])}
{NOTE}
</div></section>
<section class='band alt'><div class='wrap'><p class='eyebrow'>Related services</p><h2>Where this fits in <em>our work</em></h2><div class='cards'>"""+''.join(f"<a class='card' href='/{s}/'><h3>{n}</h3><p>{html.escape(d,quote=False)}</p><span class='go'>Read more →</span></a>" for s,n,d in x['svc'])+"</div></div></section>"
    u=f'{SITE}/{slug}/'
    art={"@type":"BlogPosting","@id":u+"#article","headline":plain(x['h1']),"name":x['title'],"description":x['desc'],"abstract":x['answer'],"articleSection":x['cat'],"datePublished":day,"dateModified":day,"inLanguage":"en-US","image":og(x['img']),"mainEntityOfPage":{"@id":u+"#webpage"},"url":u,"author":{"@id":SITE+"/#business"},"publisher":{"@id":SITE+"/#business"}}
    hx=f'<meta property="article:published_time" content="{day}"><meta property="article:section" content="{x["cat"]}"><link rel="alternate" type="text/markdown" href="{SITE}/{slug}.md">'
    shell(slug,x,b+faqs(x)+CTA,[('Home','/'),('Journal','/blog/'),(x['short'],f'/{slug}/')],[art],'article',hx,x['img'],f"{x['cat']} · {x['area']}",x['alt'])
    t=re.sub(r'\(L:([a-z0-9\-/]*)\)',rf'({SITE}/\1/)',x['md']); t=re.sub(r'(?m)^((?!\|).*)\n(\|[^\n]*\|)$',lambda m:m[1]+'\n\n'+m[2]+'\n|'+'---|'*(m[2].count('|')-1),t)
    wr(slug+'.md',f"# {plain(x['h1'])}\n\nSpencer Christopher Yacht Management · {x['cat']} · {x['area']} · Published {day}\n\nSource: {u}\n\n**The short answer:** {x['answer']}\n\n{t}\n\n## Questions owners ask\n\n"+'\n\n'.join(f'### {q}\n\n{FAQ[q]}' for q in qs(x))+"\n\n"+NOTE_MD+"\n\n---\nSpencer Christopher Yacht Management, 537 SE Central Parkway, Stuart, FL 34994 · 772-631-0000 · info@scyachtmanagement.com\n")
    h=rd('blog/index.html')
    card=f"<a class='card' href='/{slug}/'>{img(x,'../')}<span class='tagline2'>{x['cat']} · {x['area']}</span><h3>{html.escape(plain(x['h1']),quote=False)}</h3><p>{html.escape(x['desc'],quote=False)}</p><span class='go'>Read →</span></a>"
    k=[m for m in re.finditer(r"<h2 class='cathead'>(.*?)</h2><div class='cards'>",h) if re.sub('<[^>]+>','',m[1]).replace('&amp;','&').strip()==x['cat']]
    assert k,('category',x['cat'],re.findall(r"cathead'>(.*?)</h2>",h)); wr('blog/index.html',h[:k[0].end()]+card+h[k[0].end():])
    m=rd('sitemap.xml'); wr('sitemap.xml',once(m,'</urlset>',f'<url><loc>{u}</loc><lastmod>{day}</lastmod></url>\n</urlset>'))
    l=rd('llms.txt').rstrip('\n'); wr('llms.txt',l+f"\n- [{plain(x['h1'])}]({SITE}/{slug}.md): {x['answer']}\n")
def order():
    o=[]
    for m in re.finditer(r"<h2 class='cathead'>(.*?)</h2><div class='cards'>(.*?)</div>",rd('blog/index.html'),re.S):
        for c in re.finditer(r"<a class='card' href='/(blog/[^']+)/'>.*?<h3>(.*?)</h3><p>(.*?)</p>",m[2],re.S): o.append((c[1],c[2],c[3]))
    return o
KR="<section class='band alt'><div class='wrap'><p class='eyebrow'>From the journal</p><h2>Keep <em>reading</em></h2>"
def keep_reading(slug):
    o=order(); p=[a for a,_,_ in o].index('blog/'+slug)
    for i in {(p+k)%len(o) for k in (-2,-1,0,1)}:
        f=o[i][0]+'/index.html'; t=rd(f); k=t.rindex("<section class='band cta'>")
        if KR in t[:k]: t=t[:t.rindex(KR,0,k)]+t[k:]; k=t.rindex("<section class='band cta'>")
        nx=[o[(i+j)%len(o)] for j in (1,2,-1)]
        wr(f,t[:k]+KR+"<div class='cards'>"+''.join(f"<a class='card' href='/{a}/'><h3>{h}</h3><p>{d}</p><span class='go'>Read →</span></a>" for a,h,d in nx)+"</div></div></section>"+t[k:])
fp=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def main():
    global TODAY,TPL
    load=lambda s:json.loads(rd(f'.github/journal/posts/{s}.json'))
    if '--print' in sys.argv:
        for f in sorted(os.listdir('.github/journal/posts')): print(f[:-5],fp(load(f[:-5])))
        return
    today=datetime.datetime.now(ZoneInfo('America/New_York')).date().isoformat(); done=''
    for day,a in sorted(json.loads(rd('.github/journal/approved.json')).items()):
        s=a['slug']
        assert re.fullmatch(r'[a-z0-9-]+',s),s
        if os.path.exists(f'blog/{s}/index.html'): print(day,s,'already out'); continue
        if a.get('hold'): print(day,s,'on hold'); continue
        x=load(s)
        if fp(x)!=a['sha256'] or x['slug']!=s: print(day,s,'NOT RELEASED: the text differs from what was approved'); continue
        if day>today: print(day,s,'waiting for its day'); continue
        if done or '--check' in sys.argv: print(day,s,'due'); continue
        TODAY=today; TPL=rd('yacht-washing/index.html'); FAQ.update({q:t for q,t in x['faqs']})
        make_post(x,today); keep_reading(s); done=s; print(day,s,'released')
    if os.environ.get('GITHUB_OUTPUT'): open(os.environ['GITHUB_OUTPUT'],'a').write(f'released={done}\n')
main()
