"""One page file (markup, styles and script together) plus the pictures it uses."""
import shutil, os, glob
h=open('site/index.html').read(); j=open('site/app.js').read(); assert '</script' not in j
h=h.replace('<script src="app.js"></script>','<script>\n'+j+'</script>'); open('dist/index.html','w').write(h)
os.makedirs('dist/img',exist_ok=True)
for f in glob.glob('site/img/*.webp'): shutil.copy(f,'dist/img/')
print(len(h)//1024,'KB page,',sum(os.path.getsize(f) for f in glob.glob('dist/img/*'))//1024,'KB pictures', len(glob.glob('dist/img/*')))
