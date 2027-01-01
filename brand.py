import sys,re,io,base64,shutil,pathlib
from PIL import Image
here=pathlib.Path(__file__).parent; src=pathlib.Path(sys.argv[1]); logo=Image.open(here/'logo.png').convert('RGBA')
B=src/'browser/branding/onebrowser'; shutil.copytree(src/'browser/branding/unofficial',B,dirs_exist_ok=True)
def icon(w,h):
    c=Image.new('RGBA',(w,h)); s=min(w,h); c.paste(logo.resize((s,s)),((w-s)//2,(h-s)//2)); return c
def edit(p,f): p.write_text(f(p.read_text(encoding='utf-8')),encoding='utf-8',newline='\n')
for p in B.rglob('*'):
    x=p.suffix.lower()
    if x in('.png','.bmp','.jpg','.ico'):
        w,h=Image.open(p).size
        if x=='.ico': icon(256,256).save(p,sizes=[(n,n) for n in(16,24,32,48,64,256)])
        else: (icon(w,h) if x=='.png' else icon(w,h).convert('RGB')).save(p)
    elif x=='.svg':
        if 'wordmark' in p.name: body='<text x="0" y="30" font-family="Segoe UI" font-size="30" fill="context-fill">OneBrowser</text>'; box='0 0 180 40'
        else:
            b=io.BytesIO(); icon(512,512).save(b,'PNG'); box='0 0 512 512'
            body=f'<image width="512" height="512" href="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"/>'
        p.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{box}">{body}</svg>')
L=B/'locales/en-US'
edit(L/'brand.ftl',lambda t:re.sub(r'(?m)^(-(brand|vendor)[\w-]* = ).*$',r'\1OneBrowser',t))
edit(L/'brand.properties',lambda t:re.sub(r'(?m)^(brand\w+\s*=).*$',r'\1OneBrowser',t))
edit(B/'configure.sh',lambda t:t.replace('=Nightly','=OneBrowser').replace('nightlyunofficial','onebrowser'))
edit(B/'branding.nsi',lambda t:re.sub(r'Nightly|Mozilla Developer Preview|Firefox','OneBrowser',t))
word=re.compile(r'(?<![\w./-])(Mozilla )?Firefox(?![\w-])')
def line(s):
    if s.lstrip().startswith('#'): return s
    if s[:1] in(' ','\t','.') or '=' not in s: return word.sub('OneBrowser',s)
    k,v=s.split('=',1); return k+'='+word.sub('OneBrowser',v)
n=0
for d in('browser/locales/en-US','toolkit/locales/en-US'):
    for p in (src/d).rglob('*'):
        if p.suffix in('.ftl','.properties'):
            t=p.read_text(encoding='utf-8'); u='\n'.join(map(line,t.split('\n')))
            if u!=t: p.write_text(u,encoding='utf-8',newline='\n'); n+=1
prefs={'general.useragent.compatMode.firefox':'true','identity.fxaccounts.enabled':'false','browser.newtabpage.enabled':'false',
 'extensions.activeThemeID':'"firefox-compact-dark@mozilla.org"','browser.contentblocking.category':'"strict"','dom.security.https_first':'true',
 'privacy.globalprivacycontrol.enabled':'true'}
with open(B/'pref/firefox-branding.js','a') as f: f.write(''.join(f'\npref("{k}", {v});' for k,v in prefs.items())+'\n')
with open(src/'browser/themes/shared/browser-shared.css','a') as f: f.write('\n#navigator-toolbox,#TabsToolbar,#nav-bar{background:#000!important}\n')
with open(src/'browser/installer/package-manifest.in','a') as f: f.write('\n[browser]\n@RESPATH@/distribution/policies.json\n')
print('locale files renamed:',n)
