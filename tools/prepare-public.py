from pathlib import Path
import shutil, subprocess, sys, re, json
source=Path(sys.argv[1])
root=Path.cwd()
allowed={'.html','.js','.css','.json','.gz','.png','.jpg','.jpeg','.svg','.webp','.gif','.ico','.woff','.woff2','.ttf','.webmanifest','.txt'}
for name in subprocess.check_output(['git','ls-files','-z'],cwd=source).decode().split('\0'):
    if not name: continue
    p=Path(name)
    if p.parts[0] in {'.github','tools','tests','sync'} or name in {'README.md','package.json','package-lock.json','tailwind.config.cjs'}: continue
    if p.suffix.lower() not in allowed and name!='.nojekyll': continue
    target=root/p
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(source/p,target)
(root/'sync/state.js').write_text((source/'sync/state.js').read_text())
(root/'sync/sync.css').write_text('/* Public edition has no cloud account controls. */\n')
(root/'calendar/roster.json').write_text(json.dumps({'version':1,'events':[],'months':{}},ensure_ascii=False)+'\n')
for p in list(root.rglob('*.js'))+list(root.rglob('*.html')):
    if '.git' in p.parts or 'tools' in p.parts or 'sync' in p.parts: continue
    text=p.read_text()
    # Keep the existing synchronous storage API while isolating all visitor state.
    text=re.sub(r'\b(?:window\.)?localStorage\b','window.ScholarStorage',text)
    text=text.replace('window.ScholarSync.status().user','window.ScholarSync.status().localSession')
    text=text.replace('並跨裝置同步','（本次頁面）').replace('雲端個案','本次頁面個案')
    if p.suffix == '.html':
        text=re.sub(r'<script\\b[^>]*data-cloud-seed[^>]*>.*?</script>', '', text, flags=re.S)
    for before,after in [["登入後儲存至私人雲端。","資料僅暫存於本次頁面，重新整理後清空。"],["已儲存至雲端。","已暫存於本次頁面。"],["雲端儲存未確認","暫存未完成"],["雲端刪除未確認","刪除未完成"],["已重新讀取雲端個案。","已重新讀取本次頁面個案。"]]:
        text=text.replace(before,after)
    p.write_text(text)
html=root/'index.html'
text=html.read_text()
text=re.sub(r'<script\b[^>]*data-cloud-seed[^>]*>.*?</script>','',text,flags=re.S)
text=text.replace('<title>Scholar Wordle</title>','<title>Scholar 公開版</title>')
html.write_text(text)
assert 'firebase' not in (root/'sync/client.js').read_text().lower().replace('no firebase','')
assert not (root/'sync/firebase-config.js').exists()
assert json.loads((root/'calendar/roster.json').read_text())['events']==[]
print('Prepared independent public workspace; no source history or account configuration copied.')
