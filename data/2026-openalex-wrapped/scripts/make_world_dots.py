"""Make world_dots.csv, the dot grid behind the map on the "worldwide" cards. Only needed if you want a different grid.

  python3 make_world_dots.py [path to ne_110m_admin_0_countries.geojson]

Needs numpy and matplotlib (every other script is standard library). Without a path it downloads Natural Earth's 1:110m
countries file (public domain, naturalearthdata.com). One dot per cell of a staggered grid that falls on land, in the Equal Earth
projection. A country too small to catch a cell gets the nearest free cell, or borrows one from a neighbour with four or more.
"""
import csv, json, math, os, sys, urllib.request
import numpy as np
from matplotlib.path import Path

HERE = os.path.dirname(os.path.abspath(__file__))
URL = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson'
A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796
M = math.sqrt(3) / 2
XMAX = math.pi / (M * A1)                      # projected x at longitude 180 on the equator
FIX = {'N. Cyprus': 'CY', 'Somaliland': 'SO'}  # shapes without a code of their own: shown with the country their institutions are coded to
WIDTH, PITCH, LAT_MIN, LAT_MAX = 334, 3.7, -56.5, 83.8


def _y(theta):
    t2 = theta * theta; t6 = t2 * t2 * t2
    return theta * (A1 + A2 * t2 + t6 * (A3 + A4 * t2))


def _dy(theta):
    t2 = theta * theta; t6 = t2 * t2 * t2
    return A1 + 3 * A2 * t2 + t6 * (7 * A3 + 9 * A4 * t2)


def forward(lon, lat):
    theta = math.asin(M * math.sin(math.radians(lat)))
    return math.radians(lon) * math.cos(theta) / (M * _dy(theta)), _y(theta)


def inverse(X, Y):
    theta = Y / A1
    for _ in range(12): theta = theta - (_y(theta) - Y) / _dy(theta)
    lat = np.degrees(np.arcsin(np.clip(np.sin(theta) / M, -1, 1)))
    lon = np.degrees(M * X * _dy(theta) / np.cos(theta))
    return lon, lat


def code_of(p):
    if p['NAME'] in FIX: return FIX[p['NAME']]
    c = p.get('ISO_A2')
    if c in (None, '-99') or '-' in c: c = p.get('ISO_A2_EH')
    return c


def cells(features, width=WIDTH, pitch=PITCH, lat_min=LAT_MIN, lat_max=LAT_MAX):
    s = width / (2 * XMAX)
    ytop = forward(0, lat_max)[1]; ybot = forward(0, lat_min)[1]
    height = (ytop - ybot) * s
    rowh = pitch * math.sqrt(3) / 2
    pts = []; r = 0; y = pitch / 2
    while y < height - pitch / 4:
        x = pitch / 2 + (pitch / 2 if r % 2 else 0)
        while x < width - pitch / 4:
            pts.append((x, y)); x += pitch
        y += rowh; r += 1
    P = np.array(pts)
    lon, lat = inverse((P[:, 0] - width / 2) / s, ytop - P[:, 1] / s)
    ok = np.abs(lon) <= 180
    ll = np.column_stack([lon, lat])
    owner = np.full(len(P), '', dtype=object)
    rep = {}                                   # code -> a point inside its largest polygon, in px
    for f in features:
        code = code_of(f['properties'])
        if not code or code == 'AQ': continue
        g = f['geometry']
        polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        best = None
        for poly in polys:
            ext = np.array(poly[0])
            inside = Path(ext).contains_points(ll) & ok
            for hole in poly[1:]: inside &= ~Path(np.array(hole)).contains_points(ll)
            owner[inside & (owner == '')] = code
            x0, y0 = ext[:-1, 0], ext[:-1, 1]; x1, y1 = np.roll(x0, -1), np.roll(y0, -1)
            cr = x0 * y1 - x1 * y0; a = cr.sum() / 2
            if abs(a) > 1e-9 and (best is None or abs(a) > best[0]):
                best = (abs(a), ((x0 + x1) * cr).sum() / (6 * a), ((y0 + y1) * cr).sum() / (6 * a))
        if best and code not in rep:
            X, Y = forward(best[1], best[2])
            rep[code] = (width / 2 + X * s, (ytop - Y) * s)
    out = [(float(P[i, 0]), float(P[i, 1]), owner[i]) for i in range(len(P)) if owner[i]]
    have = {c for _, _, c in out}
    free = [(float(P[i, 0]), float(P[i, 1])) for i in range(len(P)) if not owner[i] and ok[i]]
    for code, (cx, cy) in sorted(rep.items()):          # small countries: the nearest free cell
        if code in have or not (0 <= cy <= height): continue
        cand = sorted(free, key=lambda q: (q[0] - cx) ** 2 + (q[1] - cy) ** 2)[:1]
        if cand and (cand[0][0] - cx) ** 2 + (cand[0][1] - cy) ** 2 <= (1.6 * pitch) ** 2:
            out.append((cand[0][0], cand[0][1], code)); free.remove(cand[0]); have.add(code)
    n = {}
    for _, _, c in out: n[c] = n.get(c, 0) + 1
    for code, (cx, cy) in sorted(rep.items()):          # still nothing: borrow a cell from a neighbour with four or more
        if code in have or not (0 <= cy <= height): continue
        cand = sorted((i for i, (x, y, c) in enumerate(out) if n[c] >= 4), key=lambda i: (out[i][0] - cx) ** 2 + (out[i][1] - cy) ** 2)[:1]
        if cand and (out[cand[0]][0] - cx) ** 2 + (out[cand[0]][1] - cy) ** 2 <= (2.2 * pitch) ** 2:
            x, y, c = out[cand[0]]; out[cand[0]] = (x, y, code); n[c] -= 1; n[code] = 1; have.add(code)
    return out, height, sorted(c for c in set(rep) - have if 0 <= rep[c][1] <= height)


if __name__ == '__main__':
    if len(sys.argv) > 1: data = json.load(open(sys.argv[1]))
    else: data = json.loads(urllib.request.urlopen(URL, timeout=120).read())
    out, height, lost = cells(data['features'])
    with open(os.path.join(HERE, 'world_dots.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['x', 'y', 'country_code', f'width={WIDTH}', f'height={height:.2f}', f'pitch={PITCH}'])
        for x, y, c in out: w.writerow([f'{x:.2f}', f'{y:.2f}', c])
    print(len(out), 'dots,', len({c for _, _, c in out}), 'countries; without a dot:', lost)
