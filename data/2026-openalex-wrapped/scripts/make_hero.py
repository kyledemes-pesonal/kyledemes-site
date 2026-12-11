"""The note's lead image: one phone card from each of the four sets, side by side (figures/hero.png, 1700 by 900 px).

  python3 make_hero.py        (after render.py; needs Pillow)
"""
import os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICKS = [('uvic', '01-cover'), ('ubc', '05-friendship'), ('csp', '02-home-turf'), ('wellcome', '04-open')]
W, H, GAP = 390, 844, 28
out = Image.new('RGB', (len(PICKS) * W + (len(PICKS) + 1) * GAP, H + 2 * GAP), '#ECE9E1')
for k, (slug, card) in enumerate(PICKS):
    im = Image.open(os.path.join(ROOT, 'figures', slug, 'phone', card + '.png')).convert('RGB').resize((W, H), Image.LANCZOS)
    out.paste(im, (GAP + k * (W + GAP), GAP))
out.save(os.path.join(ROOT, 'figures', 'hero.png'), optimize=True)
print(out.size, os.path.getsize(os.path.join(ROOT, 'figures', 'hero.png')))
