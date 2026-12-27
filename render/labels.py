"""Print the word on each bottle: white-on-black masks used as ink maps in Blender."""
from PIL import Image, ImageDraw, ImageFont
import os
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'fonts', 'Bricolage-600.ttf')

def label(word, w, h, size, cy, out):
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, size)
    l, t, r, b = d.textbbox((0, 0), word, font=f)
    d.text(((w - (r - l)) / 2 - l, cy - (b - t) / 2 - t), word, fill=255, font=f)
    im.save(os.path.join(HERE, out))

# u runs once round the bottle (w), v runs up its height (h)
label('wash',  4096, 2412, 400, 1330, 'l_wash.png')
label('treat', 4096, 2045, 520, 1160, 'l_treat.png')
label('cream', 4096, 565,  300, 300,  'l_cream.png')
label('sun',   4096, 3150, 480, 1560, 'l_sun.png')
label('shave', 4096, 3100, 410, 1500, 'l_shave.png')
label('balm',  4096, 595,  330, 300,  'l_balm.png')
print('labels ok')
