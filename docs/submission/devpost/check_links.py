"""Check every link in the tracked Markdown files. Run from the repository root: python docs/submission/devpost/check_links.py"""
import re,subprocess,sys,pathlib,urllib.request,concurrent.futures as cf
from urllib.parse import unquote
root=pathlib.Path('.')
files=[root/f for f in subprocess.check_output(['git','ls-files','*.md'],text=True,encoding='utf-8').splitlines()]
tracked=set(subprocess.check_output(['git','ls-files'],text=True,encoding='utf-8').splitlines())
def slug(h):
    h=re.sub(r'\[([^\]]*)\]\([^)]*\)',r'\1',h); h=re.sub(r'[`*]','',h).strip().lower()
    return re.sub(r'[^\w\- ]','',h).replace(' ','-')
def anchors(p):
    out=set();fence=False;seen={}
    for l in p.read_text(encoding='utf-8').splitlines():
        if l.startswith('```'): fence=not fence
        m=re.match(r'#{1,6}\s+(.*)',l)
        if m and not fence:
            s=slug(m[1]); n=seen.get(s,0); seen[s]=n+1; out.add(s if not n else f'{s}-{n}')
        out|=set(re.findall(r'(?:id|name)="([^"]+)"',l))
    return out
bad=[];n=0;ext=set()
for f in files:
    t=f.read_text(encoding='utf-8')
    ext|={u.rstrip('.,;:') for u in re.findall(r'https?://[^\s\])>"`<]+',t)}
    t2=re.sub(r'```.*?```','',t,flags=re.S)
    for u in re.findall(r'\]\(([^)\s]+)\)',t2)+re.findall(r'(?:src|href|srcset)="([^"\s]+)"',t2):
        if re.match(r'https?:|mailto:',u): continue
        n+=1; path,_,a=u.partition('#'); path=unquote(path)
        p=(f.parent/path).resolve() if path else f.resolve()
        try: rel=p.relative_to(root.resolve()).as_posix()
        except ValueError: bad.append((str(f),u,'outside repo')); continue
        if rel not in tracked and not any(x.startswith(rel+'/') for x in tracked): bad.append((str(f),u,'not tracked')); continue
        if a and p.suffix=='.md' and a not in anchors(p): bad.append((str(f),u,'no anchor'))
print('relative links',n,'bad',bad)
def chk(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30); return u,r.status
    except Exception as e: return u,getattr(e,'code',repr(e))
ext={u for u in ext if '127.0.0.1' not in u}
with cf.ThreadPoolExecutor(8) as x: res=list(x.map(chk,sorted(ext)))
print('external',len(res)); [print(s,u) for u,s in res if s!=200]
for v in ('VdsZnRQ_pV8','fitLjOuJ5JU'): print(v,chk(f'https://www.youtube.com/oembed?format=json&url=https://youtu.be/{v}'))
