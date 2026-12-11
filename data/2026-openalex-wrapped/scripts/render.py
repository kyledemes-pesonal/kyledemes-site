"""Render the card HTML to PNG and check that every card fits. Needs Playwright and Pillow (pip install playwright pillow; playwright install chromium).

    python3 render.py               every set, both shapes
    python3 render.py uvic          one set
    python3 render.py uvic post     one set, one shape ('phone' or 'post')

Writes figures/<slug>/<shape>/NN-name.png (phone: 780 by 1688 px; post: 1080 by 1350 px), figures/<slug>-sheet.png (the phone cards side by side)
and figures/<slug>-post-sheet.png (the 4:5 cards).
Prints, per card, the spare height between the top and bottom halves and anything that is clipped or runs past the edge. Run cards.py first.
"""
import os, sys
from playwright.sync_api import sync_playwright
import cardlib as C

ROOT = os.path.dirname(C.HERE)
MEASURE = """() => {
  const card = document.body.firstElementChild, [head, mid, foot] = card.children, [top, bottom] = mid.children;
  const c = card.getBoundingClientRect(), cs = getComputedStyle(card);
  let right = 0, worst = '';
  for (const el of card.querySelectorAll('*')) {
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    if (r.right > right) { right = r.right; worst = (el.textContent || el.tagName).trim().slice(0, 50); }
  }
  const clipped = [...card.querySelectorAll('div')].filter(d => getComputedStyle(d).overflow === 'hidden' && d !== card && d.scrollWidth > d.clientWidth + 1).map(d => d.textContent.trim().slice(0, 40));
  return { spare: Math.round(mid.clientHeight - top.offsetHeight - bottom.offsetHeight), right: Math.round(right - c.left), limit: Math.round(c.width - parseFloat(cs.paddingRight)),
           worst, clipped, fonts: [...document.fonts].filter(f => f.status === 'loaded').length };
}"""


def render(slug, shapes):
    bad = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        for shape in shapes:
            sh = C.SHAPES[shape]; src = os.path.join(ROOT, 'cards', slug, shape); out = os.path.join(ROOT, 'figures', slug, shape)
            os.makedirs(out, exist_ok=True)
            for f in os.listdir(out):
                if f.endswith('.png'): os.remove(os.path.join(out, f))
            pg = b.new_page(viewport={'width': sh['w'], 'height': sh['h']}, device_scale_factor=sh['scale'])
            for f in sorted(os.listdir(src)):
                if not f.endswith('.html'): continue
                pg.goto('file://' + os.path.join(src, f), wait_until='networkidle')
                pg.evaluate('() => document.fonts.ready')
                m = pg.evaluate(MEASURE)
                pg.screenshot(path=os.path.join(out, f[:-5] + '.png'))
                flag = []
                if m['spare'] < 0: flag.append(f'OVERFLOW by {-m["spare"]}px')
                if m['right'] > m['limit'] + 1: flag.append(f'runs past the right edge ({m["right"]} > {m["limit"]}): {m["worst"]!r}')
                if m['clipped']: flag.append(f'clipped text: {m["clipped"]}')
                if m['fonts'] < 3: flag.append(f'only {m["fonts"]} font faces loaded')
                bad += bool(flag)
                print(f'{slug:9s} {shape:5s} {f[:-5]:22s} spare {m["spare"]:4d}px  {" | ".join(flag)}')
            pg.close()
        b.close()
    return bad


def sheet(slug, shape='phone', per_row=6, scale=0.5, gap=16):
    """The cards of one shape side by side, for a quick look at the whole set."""
    from PIL import Image
    d = os.path.join(ROOT, 'figures', slug, shape); files = sorted(f for f in os.listdir(d) if f.endswith('.png'))
    ims = [Image.open(os.path.join(d, f)) for f in files]
    w, h = int(ims[0].width * scale), int(ims[0].height * scale); rows = -(-len(ims) // per_row); cols = min(per_row, len(ims))
    out = Image.new('RGB', (cols * w + (cols + 1) * gap, rows * h + (rows + 1) * gap), '#8A8A8A')
    for k, im in enumerate(ims):
        out.paste(im.resize((w, h), Image.LANCZOS), (gap + (k % per_row) * (w + gap), gap + (k // per_row) * (h + gap)))
    out.save(os.path.join(ROOT, 'figures', f'{slug}-sheet.png' if shape == 'phone' else f'{slug}-{shape}-sheet.png'))


if __name__ == '__main__':
    import settings as S
    args = sys.argv[1:]
    shapes = [a for a in args if a in C.SHAPES] or list(C.SHAPES)
    slugs = [a for a in args if a not in C.SHAPES] or list(S.EDITIONS)
    bad = 0
    for slug in slugs:
        bad += render(slug, shapes)
        for shape in shapes: sheet(slug, shape, per_row=6 if shape == 'phone' else 4)
    print('cards with a problem:', bad)
