"""Build a static allowlist and bundle catalogue metadata for Pages Functions."""
import json
import re
import shutil
from pathlib import Path
from html import escape

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'dist'
PUBLIC_JS={'main.js','catalogue.js','shop.js','admin.js','residential-kit.js'}


def transform(text):
    replacements={
      'LOCAL PREVIEW':'REQUEST A QUOTATION','ANTEPRIMA LOCALE':'RICHIEDI PREVENTIVO',
      'The request is saved locally':'The request is saved',
      'This request is saved locally':'This quotation request is saved',
      'La richiesta è salvata localmente':'La richiesta di preventivo viene registrata',
      'Saved in the local backend. No payment or email was sent. Keep this reference for quotation and availability confirmation.':'Your request has been received. Keep this reference for quotation and availability confirmation. No payment is due now.',
      'Salvata nel backend locale. Nessun pagamento o email inviato. Conserva il riferimento per confermare preventivo e disponibilità.':'Richiesta ricevuta. Conserva il riferimento per confermare preventivo e disponibilità. Nessun pagamento è dovuto ora.',
      'No email is sent from this local preview.':'The final quotation and delivery will be confirmed after review.',
      'Questa anteprima locale non invia email.':'Il preventivo finale e la consegna saranno confermati dopo la verifica.',
      '仅本地预览 · 不收款 · 不发送邮件。':'线上订单申请管理 · 不收款。',
      '本地管理后台':'管理后台','本地服务':'服务',
      '首次启动会在 data/admin-password.txt 生成本地密码。该文件不会通过网站提供访问。':'请使用为网站设置的线上管理员密码。',
    }
    for old,new in replacements.items():text=text.replace(old,new)
    return text


def build():
    # Refuse to clear any target other than the fixed build directory.
    assert OUT.resolve()==ROOT.resolve()/'dist'
    if OUT.exists():shutil.rmtree(str(OUT))
    OUT.mkdir()
    urls=[]
    for folder in [ROOT,ROOT/'it']:
        for path in folder.glob('*.html'):
            if not (path.name in {'index.html','products.html','solar-kits.html','how-it-works.html','contact.html','estimator.html','checkout.html','admin.html','residential-pitched-roof-kit.html'} or path.name.startswith('product-')):continue
            relative=path.relative_to(ROOT)
            target=OUT/relative;target.parent.mkdir(parents=True,exist_ok=True)
            text=transform(path.read_text(encoding='utf-8'))
            if path.name not in ['admin.html','checkout.html']:
                text=re.sub(r'<meta\s+name="robots"[^>]*>','',text)
                route='/'+relative.as_posix()
                route=route[:-10] if route.endswith('index.html') else route[:-5]
                text=re.sub(r'<link\s+rel="canonical"[^>]*>','',text)
                text=text.replace('</head>','<link rel="canonical" href="https://sinosolar.it'+route+'"></head>')
                urls.append('https://sinosolar.it'+route)
            target.write_text(text,encoding='utf-8')
    for path in (ROOT/'assets').rglob('*'):
        if path.is_file() and path.suffix.lower() in {'.webp','.png','.jpg','.jpeg','.svg','.ico','.woff2'}:
            target=OUT/path.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(str(path),str(target))
    for path in (ROOT/'styles').glob('*.css'):
        target=OUT/path.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(str(path),str(target))
    for name in PUBLIC_JS:
        target=OUT/'scripts'/name;target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(transform((ROOT/'scripts'/name).read_text(encoding='utf-8')),encoding='utf-8')
    data={'catalogue':json.loads((ROOT/'assets/products/catalogue.json').read_text(encoding='utf-8')),
          'priceReferences':json.loads((ROOT/'assets/products/pricing-reference.json').read_text(encoding='utf-8'))}
    private=ROOT/'production/data.js';private.parent.mkdir(exist_ok=True)
    private.write_text('\n'.join('export const '+k+'='+json.dumps(v,ensure_ascii=False)+';' for k,v in data.items())+'\n',encoding='utf-8')
    (OUT/'_routes.json').write_text(json.dumps({'version':1,'include':['/api/*'],'exclude':[]}),encoding='utf-8')
    (OUT/'_headers').write_text('''/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self' mailto: https://wa.me
/admin
  X-Robots-Tag: noindex, nofollow
/checkout
  X-Robots-Tag: noindex, nofollow
/it/checkout
  X-Robots-Tag: noindex, nofollow
''',encoding='utf-8')
    (OUT/'robots.txt').write_text('User-agent: *\nDisallow: /api/\nDisallow: /admin\nDisallow: /checkout\nDisallow: /it/checkout\nSitemap: https://sinosolar.it/sitemap.xml\n',encoding='utf-8')
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+escape(u)+'</loc></url>' for u in urls)+'</urlset>\n',encoding='utf-8')
    (OUT/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found | SinoSolar</title><body><main><h1>Page not found</h1><p><a href="/">Return to SinoSolar</a></p></main></body></html>',encoding='utf-8')
    forbidden=[p for p in OUT.rglob('*') if p.is_file() and (p.suffix in {'.py','.sqlite3','.txt'} and p.name!='robots.txt' or 'data' in p.relative_to(OUT).parts)]
    assert not forbidden,forbidden
    print('Built production allowlist:',len(urls),'public pages; credentials, database and source files excluded.')


if __name__=='__main__':build()
