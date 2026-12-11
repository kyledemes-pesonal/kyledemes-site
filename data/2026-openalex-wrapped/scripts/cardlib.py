"""The card design: colours, type and the card layouts. Each layout takes a small spec (a dict) and returns HTML.

Nothing here knows about any organization; cards.py fills the specs from the results files.
Two shapes: 'phone' (390 by 844 px, a phone screen) and 'post' (480 by 600 px, a 4:5 image for a social feed).
Charts are drawn 334 units wide and stretch to the width of the shape. Fonts load from Google Fonts: Fraunces, Inter, JetBrains Mono.
"""
import html, json, math, os
import worldmap

HERE = os.path.dirname(os.path.abspath(__file__))
# subfield ids in a fixed order; the first two digits of an id are its field
SUBS = sorted(s['id'] for s in json.load(open(os.path.join(os.path.dirname(HERE), 'results', 'world', 'subfields.json'))))

INK = '#121417'; PAPER = '#F5F2EA'; ORANGE = '#F68212'; COBALT = '#2B3FE0'
MARK_O = '#E8780C'; MARK_P = '#7E91F0'
# A set is drawn on four backgrounds: 'dark' (cover, twin, recap), 'light', 'strong' and 'bright'. Each has its text (fg), quiet text (mute),
# hairlines (rule), accent (acc: bars, lines, map dots) and faint map dots (dim). 'pair' colours the two spectra on the twin card, which sits
# on the dark background; 'stack' shades a stacked bar from full to faint.
THEMES = ('dark', 'light', 'strong', 'bright')
# The house colours: what a set gets when settings.COLOURS has nothing for it. They are nobody's brand.
HOUSE = {
    'dark':   dict(bg=INK, fg='#F5F2EA', mute='#A4A9B3', rule='#2B3038', acc=MARK_O, dim='#2E343D'),
    'light':  dict(bg=PAPER, fg=INK, mute='#5A5D63', rule='#D8D2C3', acc=COBALT, dim='#DDD6C6'),
    'strong': dict(bg=COBALT, fg='#FFFFFF', mute='#D3D9FF', rule='#5263EC', acc='#FFFFFF', dim='#4153E8'),
    'bright': dict(bg=ORANGE, fg=INK, mute='#3D2606', rule='#D46C06', acc=INK, dim='#E07509', stack=(INK, '#6B3A05', '#A85608')),
    'pair': (MARK_O, MARK_P),
}


# ---------- colours: mixing, contrast, and a palette from an organization's own colours ----------
def _rgb(c):
    c = c.lstrip('#')
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def mix(a, b, w):
    """Colour a with a share w of colour b mixed in."""
    return '#' + ''.join(f'{round(x + (y - x) * w):02X}' for x, y in zip(_rgb(a), _rgb(b)))


def luminance(c):
    return sum(k * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for k, v in zip((.2126, .7152, .0722), (x / 255 for x in _rgb(c))))


def contrast(a, b):
    """The WCAG contrast ratio of two colours: 1 when they are the same, 21 for black on white."""
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return round((hi + .05) / (lo + .05), 3)


def best_on(bg, *choices):
    """Whichever of the choices reads best on bg."""
    return max(choices, key=lambda c: contrast(c, bg))


QUIET = 5.5         # the quiet text keeps at least this contrast with its background (it is set as small as 10 px)


def theme(bg, fg, acc):
    """A background's colours from three: the background, the text and the accent. The quiet shades are mixed from the first two.
    The quiet text is the text colour pulled toward the background as far as it goes while small print stays readable."""
    mute = next((m for m in (mix(fg, bg, w / 100) for w in range(45, 0, -5)) if contrast(m, bg) >= QUIET), fg)
    return dict(bg=bg, fg=fg, mute=mute, rule=mix(bg, fg, .16), acc=acc, dim=mix(bg, fg, .09))


def palette(colours=None):
    """The colours for one set. colours: None for the house colours, or a dict with 'dark', 'light', 'strong' and 'bright', each
    (background, text, accent), and optionally 'pair': the two colours for the twin card's spectra (yours, your twin's)."""
    if not colours: return HOUSE
    p = {k: theme(*colours[k]) for k in THEMES}
    p['pair'] = tuple(colours.get('pair') or (p['dark']['acc'], mix(p['dark']['fg'], p['dark']['bg'], .35)))
    return p


def inks(p):
    """Every background and text colour in a palette, and white: the choices for a label that sits on an accent-coloured bar."""
    return ['#FFFFFF'] + [p[k][x] for k in THEMES for x in ('bg', 'fg')]


def shades(t):
    """Three fills for a stacked bar on this background, from full to faint."""
    return t.get('stack') or (t['fg'], mix(t['fg'], t['bg'], .42), mix(t['fg'], t['bg'], .64))


def colour_problems(p):
    """What would be hard to read in a palette: text under 4.5 to 1 on its background, a bar or line under 3 to 1.
    The twin pair only has to show on the dark background: the two spectra are also told apart by position (above and below)."""
    out = []
    for k in THEMES:
        t = p[k]
        for what, a, b, floor in (('text', t['fg'], t['bg'], 4.5), ('quiet text', t['mute'], t['bg'], 4.5), ('accent', t['acc'], t['bg'], 3),
                                  ('label on an accent bar', best_on(t['acc'], *inks(p)), t['acc'], 4.5)):
            if contrast(a, b) < floor: out.append(f'{k}: {what} {a} on {b} has contrast {contrast(a, b):.1f} to 1; it needs {floor}')
        mid = shades(t)[2]
        if contrast(mid, t['bg']) < 1.5: out.append(f'{k}: the faintest stacked-bar shade {mid} is too close to the background {t["bg"]}')
    a, b = p['pair']; bg = p['dark']['bg']
    for c in (a, b):
        if contrast(c, bg) < 3: out.append(f'pair: {c} on the dark background {bg} has contrast {contrast(c, bg):.1f} to 1; it needs 3')
    if a.upper() == b.upper(): out.append(f'pair: the two colours are the same ({a})')
    return out


# w, h: the card in CSS px. inner: the width left for content. scale: the device scale render.py uses (780 by 1688 px and 1080 by 1350 px).
SHAPES = {
    'phone': dict(w=390, h=844, pad='38px 28px 24px', inner=334, gap_head=28, gap_foot=16, scale=2),
    'post': dict(w=480, h=600, pad='26px 30px 20px', inner=420, gap_head=18, gap_foot=12, scale=2.25),
}
# Sizes that change in the 4:5 shape: for every card, then by kind of card. A spec's own 'post' dict comes on top.
POST = dict(hero_size=84, lead_size=19)
POST_KIND = dict(cover=dict(title_size=40, h=104), cols=dict(h=112), mirror=dict(h=42, who_size=24, hero_size=76, lead_size=17.5),
                 groups=dict(columns=2, maxpx=74), recap=dict(columns=3), list=dict(hero_size=72, row_pad=5),
                 method=dict(title_size=22, step_size=11, step_pad=3, link_line=True))

SERIF = "'Fraunces',Georgia,'Times New Roman',serif"
SANS = "'Inter',system-ui,-apple-system,'Segoe UI',sans-serif"
MONO = "'JetBrains Mono',ui-monospace,Menlo,Consolas,monospace"
FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400..900;1,9..144,400..900'
         '&amp;family=Inter:wght@400;500;600;700&amp;family=JetBrains+Mono:wght@400;500&amp;display=swap" />')
FLUID = 'display:block;width:100%;height:auto'


def page(title, inner, width=390):
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width={width}">\n<title>{html.escape(title)}</title>\n'
            f'{FONTS}\n<style>body {{ margin: 0; }}</style>\n</head>\n<body>\n{inner}\n</body>\n</html>\n')


def kicker(t, text):
    return (f'<div style="display:flex;align-items:center;gap:8px;font-family:{MONO};font-size:11px;line-height:14px;letter-spacing:.14em;text-transform:uppercase;color:{t["mute"]}">'
            f'<span style="display:block;width:8px;height:8px;background:{t["acc"]}"></span><span>{text}</span></div>')


def hero(text, unit=None, size=112):
    h = f'<span style="font-family:{SERIF};font-weight:900;font-size:{size}px;line-height:.88;letter-spacing:-.035em">{text}</span>'
    if unit:
        h += f'<span style="font-family:{SERIF};font-weight:600;font-size:{round(size * .3)}px;line-height:1">{unit}</span>'
    return f'<div style="display:flex;align-items:baseline;gap:10px;margin-top:14px">{h}</div>'


def lead(text, size=20.5, mt=14):
    return f'<div style="font-family:{SERIF};font-weight:500;font-size:{size}px;line-height:1.27;margin-top:{mt}px;text-wrap:pretty">{text}</div>'


def note(t, text, mt=12):
    return f'<div style="font-size:12.5px;line-height:1.45;color:{t["mute"]};margin-top:{mt}px;text-wrap:pretty">{text}</div>'


def small_label(t, text, mb=10):
    return f'<div style="font-family:{MONO};font-size:10px;line-height:13px;letter-spacing:.1em;text-transform:uppercase;color:{t["mute"]};margin-bottom:{mb}px">{text}</div>'


def head(s, t, hero_size=112, lead_size=20.5):
    """The top of most cards: a small label, one big number, one sentence."""
    return kicker(t, s['kicker']) + hero(s['hero'], s.get('unit'), s.get('hero_size', hero_size)) + lead(s['lead'], s.get('lead_size', lead_size))


def hbars(t, rows, maxv, maxpx=208, bold_first=False, gap=7):
    """rows: (name, value, label beside the bar)"""
    out = []
    for i, (name, v, label) in enumerate(rows):
        w = max(2, round(maxpx * v / maxv))
        fw = 700 if (bold_first and i == 0) else 500
        out.append(f'<div><div style="font-size:12.5px;line-height:16px;font-weight:{fw}">{name}</div>'
                   f'<div style="display:flex;align-items:center;gap:8px;margin-top:3px"><div style="flex:none;width:{w}px;height:6px;background:{t["acc"]};border-radius:0 3px 3px 0"></div>'
                   f'<div style="font-family:{MONO};font-size:10.5px;line-height:12px;white-space:nowrap">{label}</div></div></div>')
    return f'<div style="display:flex;flex-direction:column;gap:{gap}px">' + ''.join(out) + '</div>'


def columns(t, items, maxv, h=150, gap=6):
    """items: (label below or '', value, label above or '')"""
    cols, labs = [], []
    for below, v, above in items:
        px = max(2, round(h * v / maxv))
        a = f'<div style="font-family:{MONO};font-size:11px;line-height:14px;margin-bottom:4px;white-space:nowrap">{above}</div>' if above else ''
        cols.append(f'<div style="flex:1;min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end">{a}'
                    f'<div style="width:100%;height:{px}px;background:{t["acc"]};border-radius:3px 3px 0 0"></div></div>')
        labs.append(f'<div style="flex:1;min-width:0;display:flex;justify-content:center;white-space:nowrap">{below}</div>')
    return (f'<div style="display:flex;align-items:flex-end;gap:{gap}px;height:{h + 20}px">' + ''.join(cols) + '</div>'
            f'<div style="height:1px;background:{t["fg"]}"></div>'
            f'<div style="display:flex;gap:{gap}px;margin-top:5px;font-family:{MONO};font-size:10px;line-height:13px;color:{t["mute"]}">' + ''.join(labs) + '</div>')


# ---------- the spectrum: one thin line per subfield, as tall as that subfield's share ----------
FIELD_LABELS = [('13', 'Biochemistry'), ('22', 'Engineering'), ('27', 'Medicine'), ('33', 'Social sciences')]


def _field_marks(t, y, W=334):
    step = W / len(SUBS); out = []
    for f, name in FIELD_LABELS:
        idx = [i for i, s in enumerate(SUBS) if s[:2] == f]
        x0, x1 = idx[0] * step, (idx[-1] + 1) * step
        out.append(f'<line x1="{x0:.1f}" y1="{y}" x2="{x1:.1f}" y2="{y}" style="stroke:{t["mute"]};stroke-width:1"></line>')
        half = len(name) * 5.75 / 2 + 1                      # keep the label inside the chart: the last field sits at the right edge
        xt = min(max((x0 + x1) / 2, half), W - half)
        out.append(f'<text x="{xt:.1f}" y="{y + 12}" style="font-family:{MONO};font-size:9.5px;fill:{t["mute"]};text-anchor:middle">{name}</text>')
    return ''.join(out)


def shares(d):
    tot = sum(d.values())
    return {k: v / tot for k, v in d.items()} if tot else {}


def nice_cap(*ss):
    """The top of the scale: the largest share, rounded up to the next 2.5%."""
    m = max((v for s in ss for v in s.values()), default=0) * 100
    return max(1, math.ceil(m / 2.5)) * 2.5 / 100


def cap_txt(cap):
    p = cap * 100
    return f'{p:.0f}%' if abs(p - round(p)) < 1e-6 else f'{p:.1f}%'


def _path(sh, cap, h, base, up, W=334):
    step = W / len(SUBS); parts = []
    for i, s in enumerate(SUBS):
        L = min(sh.get(s, 0) / cap, 1) * h
        if L < 0.3: continue
        parts.append(f'M{(i + .5) * step:.1f} {base}v{"-" if up else ""}{L:.1f}')
    return ''.join(parts)


def spectrum(t, sh, cap, cap_label, color, h=140, aria='Research spectrum'):
    top = 16; base = top + h
    return (f'<svg viewBox="0 0 334 {base + 22}" role="img" aria-label="{aria}" style="{FLUID}">'
            f'<line x1="0" y1="{top}.5" x2="334" y2="{top}.5" style="stroke:{t["rule"]};stroke-width:1"></line>'
            f'<text x="0" y="{top - 5}" style="font-family:{MONO};font-size:9.5px;fill:{t["mute"]}">{cap_label}</text>'
            f'<path d="{_path(sh, cap, h, base, True)}" style="stroke:{color};stroke-width:.95;fill:none"></path>'
            f'<line x1="0" y1="{base}.5" x2="334" y2="{base}.5" style="stroke:{t["mute"]};stroke-width:1"></line>'
            + _field_marks(t, base + 6) + '</svg>')


def strip(t, sh, cap, color, h=46, aria='Research spectrum'):
    return (f'<svg viewBox="0 0 334 {h + 1}" role="img" aria-label="{aria}" style="{FLUID}">'
            f'<path d="{_path(sh, cap, h, h, True)}" style="stroke:{color};stroke-width:.95;fill:none"></path>'
            f'<line x1="0" y1="{h}.5" x2="334" y2="{h}.5" style="stroke:{t["mute"]};stroke-width:1"></line></svg>')


def mirror(t, a, b, cap, cap_label, ca, cb, h=72, aria='Two research spectra, one above the axis and one below'):
    top = 16; b1 = top + h; b2 = b1 + 3; bot = b2 + h
    return (f'<svg viewBox="0 0 334 {bot + 22}" role="img" aria-label="{aria}" style="{FLUID}">'
            f'<line x1="0" y1="{top}.5" x2="334" y2="{top}.5" style="stroke:{t["rule"]};stroke-width:1"></line>'
            f'<line x1="0" y1="{bot}.5" x2="334" y2="{bot}.5" style="stroke:{t["rule"]};stroke-width:1"></line>'
            f'<text x="0" y="{top - 5}" style="font-family:{MONO};font-size:9.5px;fill:{t["mute"]}">{cap_label}</text>'
            f'<path d="{_path(a, cap, h, b1, True)}" style="stroke:{ca};stroke-width:.95;fill:none"></path>'
            f'<path d="{_path(b, cap, h, b2, False)}" style="stroke:{cb};stroke-width:.95;fill:none"></path>'
            + _field_marks(t, bot + 6) + '</svg>')


def chip(color, text):
    return (f'<div style="display:flex;align-items:center;gap:6px;font-size:12px;line-height:14px;font-weight:600">'
            f'<span style="display:block;width:10px;height:10px;border-radius:2px;background:{color}"></span><span>{text}</span></div>')


# ---------- card kinds: each returns the top and the bottom of a card ----------

def k_cover(s, t):
    top = kicker(t, s['kicker']) + (
        f'<div style="font-family:{SERIF};font-weight:800;font-size:{s.get("title_size", 44)}px;line-height:1.03;letter-spacing:-.02em;margin-top:16px;text-wrap:balance">{s["name"]}</div>')
    bottom = (small_label(t, s['spec_caption'], mb=8) + spectrum(t, s['sh'], s['cap'], s['cap_label'], t['acc'], h=s.get('h', 132), aria=s['aria'])
              + lead(s['hook'], size=s.get('hook_size', 23), mt=18))
    return top, bottom


def k_bars(s, t):
    """Horizontal bars, with a dot map above them when the spec has one (beside them in the 4:5 shape)."""
    bottom = small_label(t, s['label']) if s.get('label') else ''
    if s.get('map'):
        svg, th, rad = worldmap.dotmap(t, s['map'], aria=s['map_aria'])
        key = worldmap.legend(t, th, rad, s.get('map_unit', 'Per country').split(' ')[0] if t['post'] else s.get('map_unit', 'Per country'), MONO)
        rows = s['rows'][:s.get('max_rows', 4)]
        if t['post']:
            bottom += (f'<div style="display:flex;gap:20px;align-items:flex-start"><div style="flex:1;min-width:0">{svg}{key}</div>'
                       f'<div style="flex:none;width:{s.get("side_w", 126)}px">{hbars(t, rows, s["maxv"], s.get("side_px", 66))}</div></div>')
        else:
            bottom += svg + key + '<div style="height:16px"></div>' + hbars(t, rows, s['maxv'], s.get('maxpx', 250))
    else:
        bottom += hbars(t, s['rows'][:s.get('max_rows', 5)], s['maxv'], round(s.get('maxpx', 208) * t['k']), s.get('bold_first', False))
    if s.get('note'): bottom += note(t, s['note'])
    return head(s, t), bottom


def k_cols(s, t):
    bottom = (small_label(t, s['label'], mb=4) if s.get('label') else '') + columns(t, s['items'], s['maxv'], s.get('h', 140), s.get('gap', 6))
    if s.get('note'): bottom += note(t, s['note'])
    return head(s, t), bottom


def k_stairs(s, t):
    """One bar per partner, starting at the year the unbroken run began."""
    y0 = s['y0']; span = max(1, s['year'] - y0); W = t['inner'] - 42; rows = ''
    txt = best_on(t['acc'], *t['inks'])
    for y, name, tag in s['rows'][:s.get('max_rows', 8)]:
        off = round(W * (y - y0) / span)
        tg = f' <span style="font-weight:400;opacity:.85">· {tag}</span>' if tag else ''
        rows += (f'<div style="display:flex;align-items:center;gap:6px"><div style="width:36px;font-family:{MONO};font-size:11px;line-height:14px">{y}</div>'
                 f'<div style="flex:1;min-width:0"><div style="margin-left:{off}px;height:22px;background:{t["acc"]};border-radius:3px 0 0 3px;color:{txt};font-size:12px;line-height:22px;font-weight:600;padding-left:8px;white-space:nowrap;overflow:hidden">{name}{tg}</div></div></div>')
    bottom = (small_label(t, s['label']) if s.get('label') else '') + f'<div style="display:flex;flex-direction:column;gap:4px">{rows}</div>'
    if s.get('note'): bottom += note(t, s['note'])
    return head(s, t), bottom


def k_groups(s, t):
    """Two or more short lists of bars, stacked (or side by side when 'columns' is set), and an optional aside."""
    n = s.get('columns', 1); blocks = ''
    for i, (label, rows) in enumerate(s['groups']):
        blocks += (f'<div style="min-width:0;margin-top:{0 if (i == 0 or n > 1) else 14}px">' + small_label(t, label, mb=7)
                   + hbars(t, rows[:s.get('max_rows', 3)], s['maxv'], s.get('maxpx', 208), gap=6) + '</div>')
    bottom = f'<div style="display:grid;grid-template-columns:repeat({n}, minmax(0, 1fr));gap:0 20px">{blocks}</div>' if n > 1 else blocks
    if s.get('aside'):
        hd, text = s['aside']
        bottom += (f'<div style="margin-top:14px;padding-top:10px;border-top:1px solid {t["rule"]};font-size:12.5px;line-height:1.45;text-wrap:pretty">'
                   f'<span style="font-weight:700">{hd}</span> {text}</div>')
    return head(s, t, 104, 20), bottom


def k_mirror(s, t):
    """Two spectra on one axis: yours above, your twin's below."""
    top = (kicker(t, s['kicker']) + hero(s['hero'], None, s.get('hero_size', 100))
           + f'<div style="font-family:{SERIF};font-weight:700;font-size:{s.get("who_size", 28)}px;line-height:1.1;margin-top:8px">{s["who"]}</div>'
           + lead(s['lead'], s.get('lead_size', 18.5), 10))
    ca, cb = t['pair']
    bottom = (f'<div style="display:flex;gap:16px;margin-bottom:8px">{chip(ca, s["la"] + " (above)")}{chip(cb, s["lb"] + " (below)")}</div>'
              + mirror(t, s['a'], s['b'], s['cap'], s['cap_label'], ca, cb, h=s.get('h', 62), aria=s['aria'])
              + note(t, s['then'], mt=10))
    return top, bottom


def k_list(s, t):
    rows = ''
    for y, title, src in s['rows'][:s.get('max_rows', 5)]:
        sr = f'<div style="font-size:11px;line-height:14px;color:{t["mute"]};margin-top:1px">{src}</div>' if src else ''
        rows += (f'<div style="display:flex;gap:12px;align-items:baseline;padding:{s.get("row_pad", 7)}px 0;border-top:1px solid {t["rule"]}"><div style="width:40px;flex:none;font-family:{SERIF};font-weight:800;font-size:17px;line-height:20px;color:{t["acc"]}">{y}</div>'
                 f'<div style="min-width:0"><div style="font-family:{SERIF};font-style:italic;font-weight:500;font-size:15px;line-height:19px">{title}</div>{sr}</div></div>')
    bottom = (small_label(t, s['label'], mb=6) if s.get('label') else '') + f'<div>{rows}</div>' + (note(t, s['note'], mt=8) if s.get('note') else '')
    return head(s, t), bottom


def k_recap(s, t):
    top = kicker(t, s['kicker']) + f'<div style="font-family:{SERIF};font-weight:800;font-size:{s.get("title_size", 30)}px;line-height:1.08;letter-spacing:-.015em;margin-top:12px;text-wrap:balance">{s["name"]}</div>'
    cells = ''
    for label, value, sub in s['stats']:
        cells += (f'<div><div style="font-family:{MONO};font-size:10px;line-height:13px;letter-spacing:.1em;text-transform:uppercase;color:{t["mute"]}">{label}</div>'
                  f'<div style="font-family:{SERIF};font-weight:800;font-size:31px;line-height:34px;letter-spacing:-.02em;margin-top:2px">{value}</div>'
                  f'<div style="font-size:11.5px;line-height:15px;margin-top:2px;text-wrap:pretty">{sub}</div></div>')
    grid = f'<div style="display:grid;grid-template-columns:repeat({s.get("columns", 2)}, minmax(0, 1fr));gap:16px 18px;margin-top:20px">{cells}</div>'
    bottom = strip(t, s['sh'], s['cap'], t['acc'], h=s.get('h', 46), aria=s['aria']) + note(t, s['foot'], mt=12)
    return top + grid, bottom


def k_stack(s, t):
    """One bar cut into shares. segs: (label, percent, shade). shade: 0, 1 or 2 from full to faint, or None for an outline with no fill."""
    fills = shades(t); segs = leg = ''
    look = lambda sh: f'background:{fills[sh]};' if sh is not None else f'background:transparent;border:1.5px solid {t["fg"]};'
    for label, pct, sh in s['segs']:
        segs += f'<div title="{label} {pct}%" style="width:{pct}%;min-width:3px;height:30px;box-sizing:border-box;{look(sh)}"></div>'
        leg += (f'<div style="display:flex;align-items:center;gap:8px;font-size:12.5px;line-height:16px"><span style="display:block;flex:none;width:11px;height:11px;box-sizing:border-box;{look(sh)}"></span>'
                f'<span style="flex:1">{label}</span><span style="font-family:{MONO};font-size:11.5px">{pct}%</span></div>')
    bottom = (small_label(t, s['label']) + f'<div role="img" aria-label="{s["aria"]}" style="display:flex;gap:2px">{segs}</div>'
              + f'<div style="display:flex;flex-direction:column;gap:6px;margin-top:14px">{leg}</div>' + (note(t, s['note']) if s.get('note') else ''))
    return head(s, t), bottom


def k_method(s, t):
    top = (kicker(t, s.get('kicker', 'How we did it'))
           + f'<div style="font-family:{SERIF};font-weight:800;font-size:{s.get("title_size", 28)}px;line-height:1.1;letter-spacing:-.015em;margin-top:12px;text-wrap:balance">{s["headline"]}</div>'
           + f'<div style="font-size:12.5px;line-height:1.45;margin-top:12px;text-wrap:pretty">{s["intro"]}</div>')
    rows = ''; fs = s.get('step_size', 11.5)
    for name, how in s['steps']:
        rows += (f'<div style="font-size:{fs}px;line-height:{fs + 4}px;padding:{s.get("step_pad", 6)}px 0;border-top:1px solid {t["rule"]};text-wrap:pretty">'
                 f'<span style="font-weight:700">{name}.</span> <span style="color:{t["mute"]}">{how}</span></div>')
    icon = ('<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true" style="flex:none;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round">'
            '<path d="M8 7l-5 5 5 5"></path><path d="M16 7l5 5-5 5"></path><path d="M13.5 5l-3 14"></path></svg>')
    code = (f'<div style="display:flex;align-items:center;gap:12px;margin-top:10px;padding:{s.get("box_pad", 10)}px 14px;border:1px solid {t["mute"]};border-radius:12px">{icon}'
            f'<div style="min-width:0"><div style="font-size:12.5px;line-height:16px;font-weight:600">{s["repo_head"]}</div>'
            f'<div style="font-size:11px;line-height:14px;color:{t["mute"]};margin-top:1px;text-wrap:pretty">{s["repo"]}</div></div></div>')
    if s.get('link_line'):      # the 4:5 shape has no room for the box
        code = f'<div style="margin-top:9px;font-size:12px;line-height:16px"><span style="font-weight:700">{s["repo_head"]}:</span> {s["repo"]}</div>'
    return top, f'<div style="border-bottom:1px solid {t["rule"]}">{rows}</div>' + code


KINDS = dict(method=k_method, cover=k_cover, bars=k_bars, cols=k_cols, stairs=k_stairs, groups=k_groups, mirror=k_mirror, list=k_list, recap=k_recap, stack=k_stack)


def _esc(x):
    """Every string in a spec made safe to put in HTML: an organization can be called "Texas A&M University"."""
    if isinstance(x, str): return html.escape(x)
    if isinstance(x, dict): return {k: _esc(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return type(x)(_esc(v) for v in x)
    return x


def card_inner(spec, idx, total, shape='phone', pal=None):
    """One card as a block of HTML. A spec can carry a 'phone' or 'post' dict with values for that shape only. pal: from palette().
    The spec holds plain text: it is escaped here, so nothing in it is read as HTML."""
    pal = pal or HOUSE
    sh = SHAPES[shape]; post = shape == 'post'
    s = _esc({**(POST if post else {}), **(POST_KIND.get(spec['kind'], {}) if post else {}), **spec, **spec.get(shape, {})})
    t = dict(pal[s['theme']], pair=pal['pair'], inks=inks(pal), inner=sh['inner'], k=sh['inner'] / 334, post=post)
    top, bottom = KINDS[s['kind']](s, t)
    counter = s.get('counter') or f'{idx:02d} / {total:02d}'
    return (f'<div style="width:{sh["w"]}px;height:{sh["h"]}px;box-sizing:border-box;padding:{sh["pad"]};display:flex;flex-direction:column;background:{t["bg"]};color:{t["fg"]};font-family:{SANS};overflow:hidden">'
            f'<div style="display:flex;justify-content:space-between;align-items:baseline;font-size:12px;line-height:16px"><div><span style="font-weight:700">OpenAlex</span> Wrapped {s["year"]}</div>'
            f'<div style="font-family:{MONO};font-size:11px;color:{t["mute"]}">{counter}</div></div>'
            f'<div style="flex:1;min-height:0;display:flex;flex-direction:column;margin-top:{sh["gap_head"]}px"><div>{top}</div><div style="margin-top:auto;padding-top:14px">{bottom}</div></div>'
            f'<div style="margin-top:{sh["gap_foot"]}px;display:flex;justify-content:space-between;font-family:{MONO};font-size:10px;line-height:14px;letter-spacing:.1em;text-transform:uppercase;color:{t["mute"]}">'
            f'<span>{s.get("foot_left", "Mock-up")}</span><span>{s["foot_right"]}</span></div></div>')


def card(spec, idx, total, shape='phone', pal=None):
    return page(spec['title'], card_inner(spec, idx, total, shape, pal), SHAPES[shape]['w'])
