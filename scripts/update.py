"""Build public profile assets. Python 3.11+, standard library only."""
import base64, json, os, re, time, urllib.request
from html import escape
from collections import Counter
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
from xml.etree import ElementTree
ROOT=Path(__file__).resolve().parents[1]
USER='sofiahfer'
API='https://api.github.com/'
def fetch(url):
    headers={'User-Agent':'Sofia-profile-calendar','Accept-Language':'en-US'}
    if url.startswith(API) and os.getenv('GITHUB_TOKEN'):
        headers['Authorization']='Bearer '+os.environ['GITHUB_TOKEN']
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=35) as stream:
                return stream.read().decode()
        except OSError:
            if attempt==2: raise
            time.sleep(2**attempt)

def repositories(get):
    found={}
    page=1
    while True:
        rows=json.loads(get(API+f'users/{USER}/repos?per_page=100&page={page}&type=owner'))
        if not isinstance(rows,list): raise ValueError('Invalid repository list')
        for r in rows:
            name=r['name']
            if not re.fullmatch('[a-zA-Z0-9_.-]+',name) or name in found: raise ValueError(name)
            if r['owner']['login'].lower()!=USER or r['private'] or r['fork'] or name.lower()==USER: continue
            if r['html_url']!='https://github.com/'+USER+'/'+name: raise ValueError(name)
            sizes=json.loads(get(API+f'repos/{USER}/{name}/languages'))
            if not isinstance(sizes,dict) or any(type(n)!=int or n<=0 for n in sizes.values()): raise ValueError(name)
            found[name]=sizes
        if len(rows)<100: return found
        page+=1

def history(get,today):
    years={}
    for year in range(2024,today.year+1):
        raw=get(f'https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31')
        tips=dict(re.findall(r'for="(contribution-day-component-[^"]+)"[^>]*>([^<]*)',raw))
        days={}; seen=set()
        for stamp,key,level in re.findall(r'data-date="([^"]+)"[^>]*id="([^"]+)"[^>]*data-level="([0-4])"',raw):
            d=date.fromisoformat(stamp)
            if d.year!=year or d>today: continue
            seen.add(d)
            count=tips[key].strip().split()[0]
            n=0 if count=='No' else int(count.replace(',',''))
            if bool(n)!=bool(int(level)): raise ValueError(stamp)
            if n: days[stamp]=[int(level),n]
        end=min(today,date(year,12,31))
        total=re.search(r'<h2[^>]*>\s*([0-9,]+)\s+contributions?',raw)
        if len(seen)!=(end-date(year,1,1)).days+1 or not total or int(total[1].replace(',',''))!=sum(x[1] for x in days.values()):
            raise ValueError(f'Incomplete calendar {year}')
        years[year]=dict(sorted(days.items()))
    return years

def shares(repos):
    amounts=Counter()
    for data in repos.values(): amounts.update(data)
    top=sorted(amounts.items(),key=lambda a:(-a[1],a[0]))
    if len(top)>5: top=top[:4]+[('…',sum(v for _,v in top[4:]))]
    if not top: raise ValueError('No language data')
    total=sum(amounts.values())
    # Largest remainders in tenths of a percent
    units=[v*1000//total for _,v in top]
    for i in sorted(range(len(top)),key=lambda i:-(top[i][1]*1000%total))[:1000-sum(units)]: units[i]+=1
    return [[k,n] for (k,_),n in zip(top,units)]

def svg(w,h,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="DejaVu Sans, sans-serif">{body}</svg>'
def text(x,y,s,color,sz=15,bold=False,right=False):
    return '<text x="%s" y="%s" fill="%s" font-size="%s" font-weight="%s" text-anchor="%s">%s</text>'%(x,y,color,sz,600 if bold else 400,'end' if right else 'start',escape(s))
def pic(name,alt,width,extra='',ext='svg'):
    mobile=''
    if re.fullmatch(r'(pt|en)-(section[0-2]|[0-9]{4})',name):
        short=name.replace('-', '-mobile-',1)
        mobile=''.join(f'<source media="(max-width: 640px) and (prefers-color-scheme: {mode})" srcset="assets/{short}-{mode}.{ext}">' for mode in ('dark','light'))
    return ('<picture>'+mobile+''.join(f'<source media="(prefers-color-scheme: {mode})" srcset="assets/{name}-{mode}.{ext}">' for mode in ('dark','light'))+
            f'<img {extra}src="assets/{name}-light.{ext}" alt="{escape(alt)}" width="{width}"></picture>')
def calendar(year,days,today,en,c,flowers,mobile=False):
    start=date(year,1,1)
    shift=(start.weekday()+1)%7
    n=sum(a[1] for a in days.values())
    noun=('contribution' if n==1 else 'contributions') if en else ('contribuição' if n==1 else 'contribuições')
    label=f'{year} · {n} {noun}'
    body=text(0,16,label,c['p'],16,True)
    months=('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec' if en else 'Jan Fev Mar Abr Mai Jun Jul Ago Set Out Nov Dez').split()
    for i,k in enumerate(['Mon','Wed','Fri'] if en else ['Seg','Qua','Sex']):
        for row in range(2 if mobile else 1): body+=text(0,71+32*i+144*row,k,c['g'],15)
    for i in range((date(year,12,31)-start).days+1):
        d=start+timedelta(days=i)
        x,y=44+16*((shift+i)//7),51+16*((shift+i)%7)
        row=0
        if mobile and (shift+i)//7>=26:
            x-=416
            y+=144
            row=1
        if d.day==1: body+=text(min(x-5,443) if mobile else x-5,37+144*row,months[d.month-1],c['g'],15)
        if d>today: continue
        level,num=days.get(d.isoformat(),(0,0))
        if num:
            body+=f'<g transform="translate({x} {y}) scale(.265)"><title>{d} · {num}</title>{flowers[level]}</g>'
        else: body+=f'<rect x="{x-5}" y="{y-1}" width="10" height="3" rx="1.5" fill="{c["g"]}" opacity=".34"/>'
    return (svg(492,304,body) if mobile else svg(906,158,body)),label

def build(get,today):
    repos=repositories(get)
    projects=json.loads((ROOT/'projects.json').read_text())
    if len(set(projects))!=3 or len(projects)!=3 or any(p not in repos for p in projects): raise ValueError('Check projects.json')
    years=history(get,today)
    lang=shares(repos)
    files={}
    snapshot=dict(date=str(today),years=years,bytes=repos,projects=projects,shares=lang)
    files['preview/data.js']='window.profileData = '+json.dumps(snapshot,ensure_ascii=False,sort_keys=True,indent=1)+';\n'
    for en in (False,True):
        loc='en' if en else 'pt'
        md='README.en.md' if en else 'README.md'
        name=projects[0]
        tech=max(repos[name],key=repos[name].get,default='')
        for theme in ('light','dark'):
            palette=json.loads((ROOT/'scripts'/f'palette-{theme}.json').read_text())
            c=palette['colors']; flowers=palette['flowers']
            def asset(k,v): files[f'assets/{loc}-{k}-{theme}.svg']=v
            def card(h):
                return f'<rect x="1" y="1" width="418" height="{h-2}" rx="16" fill="{c["card"]}" stroke="{c["line"]}"/>'
            img=base64.b64encode((ROOT/'assets'/f'cover-{theme}.png').read_bytes()).decode()
            body=card(140)+text(16,23,'Project playlist' if en else 'Playlist de projetos',c['p'],16,True)
            body+=f'<clipPath id="clip"><rect x="16" y="33" width="96" height="96" rx="12"/></clipPath><image x="16" y="33" width="96" height="96" clip-path="url(#clip)" href="data:image/png;base64,{img}"/>'
            body+=text(129,52,'FEATURED' if en else 'EM DESTAQUE',c['g'],12,True)+text(129,79,name,c['fg'],min(21,390//len(name)),True)+text(129,101,tech,c['fg'])
            body+=f'<path d="M130 116H393" stroke="{c["line"]}" stroke-width="4"/><path d="M130 116H291" stroke="{c["rose"]}" stroke-width="4"/>'
            body+=text(375,76,'♫',c['p'],22)
            asset('track0',svg(420,140,body))
            for i,title in enumerate(projects[1:],1):
                asset(f'track{i}',svg(420,37,card(37)+text(17,24,'♫',c['p'],17)+text(44,24,title,c['fg'],16)+text(382,24,'↗',c['p'],16)))
            body=card(222)+text(17,28,'Most used languages' if en else 'Linguagens mais utilizadas',c['p'],16,True)
            angle=0; legend=[]
            for i,(key,n) in enumerate(lang):
                color=[c['p'],c['g'],c['b'],'#c58d39','#947ac7'][i]
                body+=f'<circle cx="98" cy="128" r="62" fill="none" stroke="{color}" stroke-width="24" pathLength="1000" stroke-dasharray="{n} {1000-n}" transform="rotate({angle-90} 98 128)"/>'
                angle+=n*.36
                y=133+(i-(len(lang)-1)/2)*31
                v=f'{n/10:.1f}%'
                if not en:v=v.replace('.',',')
                if key=='…':key='Other' if en else 'Outras'
                legend.append(key+' '+v)
                body+=f'<rect x="188" y="{y-10}" width="10" height="10" rx="2" fill="{color}"/>'+text(205,y,key,c['fg'],min(15,197//len(key)))+text(404,y,v,c['fg'],15,True,True)
            asset('languages',svg(420,222,body+f'<g transform="translate(98 128) scale(1.42)">{flowers[4]}</g>'))
            archive=[]
            for year in sorted(years,reverse=True):
                chart,label=calendar(year,years[year],today,en,c,flowers)
                asset(str(year),chart)
                asset('mobile-'+str(year),calendar(year,years[year],today,en,c,flowers,True)[0])
                tag=pic(loc+'-'+str(year),label,'100%')
                if year==today.year:archive.append(tag)
                else:archive.append('<details><summary>'+label+'</summary>\n\n'+tag+'\n\n</details>')
        cards=pic(loc+'-languages',', '.join(legend),'382','align="right" ')+'\n'
        cards+='<br>\n'.join(f'<a href="https://github.com/{USER}/{p}">'+pic(loc+f'-track{i}',p,'382')+'</a>' for i,p in enumerate(projects))+'\n<br clear="all">'
        source=(ROOT/md).read_text()
        for k,v in [('projects',cards),('calendar','\n\n'.join(archive))]:
            a,b=f'<!-- {k} -->',f'<!-- /{k} -->'
            if source.count(a)!=1 or source.count(b)!=1: raise ValueError(md)
            source=source.split(a)[0]+a+'\n\n'+v+'\n\n'+b+source.split(b)[1]
        files[md]=source
    return files

def update(get=fetch,today=None):
    files=build(get,today or datetime.now(ZoneInfo('America/Sao_Paulo')).date())
    for name,value in files.items():
        if name.endswith('.svg'): ElementTree.fromstring(value)
    for name,value in files.items():
        path=ROOT/name
        if not path.exists() or path.read_bytes()!=value.encode():
            tmp=path.with_suffix('.tmp')
            tmp.write_bytes(value.encode())
            tmp.replace(path)

if __name__=='__main__': update()
