"""Dot-grid world map for the cards. Reads world_dots.csv (made by make_world_dots.py); standard library only.

A country's dots are sized by the bin its count falls in (powers of ten); countries with no works keep a faint dot.
"""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
_GRID = None


def grid():
    global _GRID
    if _GRID is None:
        with open(os.path.join(HERE, 'world_dots.csv'), newline='') as f:
            r = csv.reader(f); head = next(r)
            info = dict(h.split('=') for h in head[3:])
            _GRID = ([(float(x), float(y), c) for x, y, c in r], float(info['width']), float(info['height']), float(info['pitch']))
    return _GRID


def thresholds(counts):
    """Powers of ten: the top bin starts at the largest power of ten that at least three countries reach."""
    vals = sorted((v for v in counts.values() if v > 0), reverse=True)
    top = 10 ** int(math.floor(math.log10(vals[min(2, len(vals) - 1)])))
    return [1] + [t for t in (top // 100, top // 10, top) if t > 1]


def _radii(n, pitch):
    big = pitch * 0.46
    return {1: [big * .72], 2: [big * .5, big], 3: [big * .4, big * .68, big], 4: [big * .36, big * .56, big * .78, big]}[n]


def dotmap(t, counts, aria='World map'):
    """SVG map, its thresholds and dot radii. counts: {country code: count}. t: a theme with 'acc' and 'dim' colours."""
    cells, width, height, pitch = grid()
    th = thresholds(counts); rad = _radii(len(th), pitch)
    groups = {i: [] for i in range(len(th))}; base = []
    for x, y, code in cells:
        v = counts.get(code, 0)
        (groups[max(i for i, lim in enumerate(th) if v >= lim)] if v > 0 else base).append(f'M{x:.1f} {y:.1f}h.01')
    H = math.ceil(height)
    svg = f'<svg viewBox="0 0 {width:.0f} {H}" role="img" aria-label="{aria}" style="display:block;width:100%;height:auto">'
    if base: svg += f'<path d="{"".join(base)}" style="fill:none;stroke:{t["dim"]};stroke-width:{2 * rad[0]:.2f};stroke-linecap:round"></path>'
    for i in range(len(th)):
        if groups[i]: svg += f'<path d="{"".join(groups[i])}" style="fill:none;stroke:{t["acc"]};stroke-width:{2 * rad[i]:.2f};stroke-linecap:round"></path>'
    return svg + '</svg>', th, rad


def legend(t, th, rad, unit, mono):
    items = ''
    for x, r in zip(th, rad):
        d = 2 * r
        items += (f'<div style="display:flex;align-items:center;gap:5px"><span style="display:block;width:{d:.1f}px;height:{d:.1f}px;border-radius:50%;background:{t["acc"]}"></span>'
                  f'<span>{x:,}+</span></div>')
    return (f'<div style="display:flex;align-items:center;gap:12px;margin-top:6px;font-family:{mono};font-size:9.5px;line-height:12px;color:{t["mute"]}">'
            f'<span style="white-space:nowrap">{unit}</span>{items}</div>')
