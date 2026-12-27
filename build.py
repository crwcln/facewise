"""One page file (markup, styles and script together) plus the pictures and product data it uses."""
import shutil, os, glob
h=open('site/index.html',encoding='utf-8').read()
for f in ('match.js','bottles.js','packs.js','app.js'):
    j=open('site/'+f,encoding='utf-8').read(); assert '</script' not in j; t=f'<script src="{f}"></script>'; assert t in h; h=h.replace(t,'<script>\n'+j+'</script>')
shutil.rmtree('dist',ignore_errors=True); os.makedirs('dist/img/b'); open('dist/index.html','w',encoding='utf-8').write(h)
for f in glob.glob('site/img/**/*.webp',recursive=True)+['site/products.json','site/labels.json']: shutil.copy(f,f.replace('site/','dist/',1))
print(len(h)//1024,'KB page,',len(glob.glob('dist/**/*.*',recursive=True)),'files')
