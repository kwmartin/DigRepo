#!/usr/bin/env python3
"""overlay_boxes.py - draw the FLTR5B SFG with light bounding boxes around chosen objects, for diagnosis.

Not part of the flow: a one-off that renders dsp/fltr/fltr5b.yml's figure and outlines, in a light colour,
the bounding boxes I compute for k3 and the delay boxes D1/D2, so the designer can see exactly which boxes
I think each object occupies. Writes out/fltr5b_boxes.png. Run from the CarrySave root.
"""
import sys, math, cairo, yaml
from pathlib import Path
sys.path[:0] = ['lib', 'tools']
src = Path('tools/sfg_draw.py').read_text().split('if __name__')[0]
ns = {'__file__': str(Path('tools/sfg_draw.py').resolve()), '__name__': 'sfg'}
exec(compile(src, 'sfg', 'exec'), ns)
Fig, Pen, STYLE, gain_runs, draw, PT = ns['Fig'], ns['Pen'], ns['STYLE'], ns['gain_runs'], ns['draw'], ns['PT']

arch = yaml.safe_load(Path('dsp/fltr/fltr5b.yml').read_text())
fig = Fig(arch)
g = fig.g
coeffs = arch['coeffs']

# --- the boxes I think each object occupies (cm) ---
def delay_box(col):                      # a z^-1 box: size x size, centred on the node
    x, h = col * g, STYLE['delay']['size'] / 2
    return (x - h, 20 * g - h, x + h, 20 * g + h)
def label_box(name, gain_at=None, path=None):   # the real ink box of a k-label
    if gain_at:
        lx, ly = gain_at[0] * g, gain_at[1] * g
    else:
        hs = [(abs(c[0]-a[0]), a, c) for a, c in zip(path, path[1:]) if a[1] == c[1] and a != c]
        _, a, c = max(hs, key=lambda s: s[0]); lx, ly = (a[0]+c[0])/2, a[1] - STYLE['label']['above']
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 10, 10)
    return Pen(cairo.Context(surf)).rich(gain_runs(coeffs, name), STYLE['label']['pt'], lx, ly, 'centre', record=False)

k3_path = [(fig.points['P_In']['xy'])] + [(v[0]*g, v[1]*g) for v in next(b for b in fig.branches if b.get('gain')=='k3').get('via',[])] + [(fig.points['A2']['xy'])]
k3 = label_box('k3', gain_at=next(b for b in fig.branches if b.get('gain')=='k3')['gain_at'], path=k3_path)
D1 = delay_box(38)
D2 = delay_box(53)
print('k3 box (x0,y0,x1,y1) cm:', tuple(round(v,3) for v in k3))
print('D1 box:', tuple(round(v,3) for v in D1))
print('D2 box:', tuple(round(v,3) for v in D2))

# --- render the figure, then outline the three boxes in light colours ---
rec = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)
ctx = cairo.Context(rec); ctx.scale(PT, PT)
draw(ctx, fig)
x, y, w, h = rec.ink_extents()
m = STYLE['margin'] * PT
W, H = w + 2*m, h + 2*m
def outline(c, box, rgb):
    c.set_source_rgb(*rgb); c.set_line_width(0.02)
    x0, y0, x1, y1 = box
    c.rectangle(x0, y0, x1-x0, y1-y0); c.stroke()
def on(surface, k=1.0):
    c = cairo.Context(surface); c.scale(k, k)
    if STYLE.get('background'): c.set_source_rgb(*STYLE['background']); c.paint()
    c.translate(m - x, m - y); c.scale(PT, PT)
    draw(c, fig)
    outline(c, k3, (1.0, 0.0, 0.0))    # k3  -> red
    outline(c, D1, (0.0, 0.6, 0.0))    # D1  -> green
    outline(c, D2, (0.0, 0.0, 1.0))    # D2  -> blue
    return c
ki = STYLE['png_dpi'] / 72
img = cairo.ImageSurface(cairo.FORMAT_ARGB32, math.ceil(W*ki), math.ceil(H*ki))
on(img, ki)
Path('out').mkdir(exist_ok=True)
img.write_to_png('out/fltr5b_boxes.png')
# also a PDF, so the boxes sit next to the figure the designer opens
ps = cairo.PDFSurface('out/fltr5b_boxes.pdf', W, H)
ps.set_metadata(cairo.PDFMetadata.CREATE_DATE, '2026-01-01T00:00:00')
on(ps)
ps.finish()
print('wrote out/fltr5b_boxes.png and out/fltr5b_boxes.pdf  (red = k3, green = D1 first z^-1 after A1, blue = D2 second z^-1)')