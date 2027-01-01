import sys,re,io,base64,shutil,pathlib
from PIL import Image
here=pathlib.Path(__file__).parent; src=pathlib.Path(sys.argv[1])
logo=Image.open(here/'logo.png').convert('RGBA')
B=src/'browser/branding/onebrowser'
shutil.copytree(src/'browser/branding/librewolf',B,dirs_exist_ok=True)
def icon(w,h):
    c=Image.new('RGBA',(w,h)); s=min(w,h); c.paste(logo.resize((s,s)),((w-s)//2,(h-s)//2)); return c
def edit(p,f):
    p.write_text(f(p.read_text(encoding='utf-8')),encoding='utf-8',newline='\n')
for p in B.rglob('*'):
    x=p.suffix.lower()
    if x in ('.png','.bmp','.jpg','.ico'):
        w,h=Image.open(p).size
        if x=='.ico': icon(256,256).save(p,sizes=[(n,n) for n in (16,24,32,48,64,256)])
        elif x=='.png': icon(w,h).save(p)
        else: icon(w,h).convert('RGB').save(p)
    elif x=='.svg':
        if 'wordmark' in p.name:
            box='0 0 180 40'; body='<text y="30" font-family="Segoe UI" font-size="30" fill="context-fill">OneBrowser</text>'
        else:
            b=io.BytesIO(); icon(512,512).save(b,'PNG'); box='0 0 512 512'
            body='<image width="512" height="512" href="data:image/png;base64,%s"/>'%base64.b64encode(b.getvalue()).decode()
        p.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s">%s</svg>'%(box,body))
    elif p.name in ('configure.sh','branding.nsi','brand.properties','brand.ftl'):
        edit(p,lambda t:t.replace('LibreWolf','OneBrowser'))
for p in src.rglob('*'):
    if p.suffix in ('.ftl','.properties') and 'en-US' in p.as_posix():
        t=p.read_text(encoding='utf-8',errors='surrogateescape')
        if 'LibreWolf' in t:
            p.write_text(t.replace('LibreWolf','OneBrowser'),encoding='utf-8',errors='surrogateescape',newline='\n')
with open(src/'mozconfig','a',newline='\n') as f:
    f.write('\nac_add_options --with-branding=browser/branding/onebrowser\nac_add_options --with-app-name=onebrowser\nac_add_options --with-app-basename=OneBrowser\nac_add_options --enable-bootstrap\n')
edit(src/'mozconfig', lambda t: '\n'.join(l for l in t.split('\n') if '--with-l10n-base' not in l))
print('branding applied')
