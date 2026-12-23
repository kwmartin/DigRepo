"""Real geometry of generated schematic elements, shared by the placer and the layout scorer (plan
~/.claude/plans/simlib-generator-item15-layout.md step 7; CarrySave doc/dsp_generate.md item 15.8): label widths
from the real font (Sans via fc-match, as SimLib tools/dsp_schematic.py text_w() and CarrySave
tools/sch_review/layout_common.py), symbol bodies from the .sym, the title block. Rectangles are (x0, y0, x1, y1).
"""
import re
import subprocess
from functools import lru_cache
from pathlib import Path

SUPPLY = 'VDD,VSS'
TITLE_W = (-160, -40, 1020, 15)          # title.sym extent relative to its origin (item 10i)


@lru_cache(maxsize=1)
def _font():
  from PIL import ImageFont
  f = subprocess.run(['fc-match', '-f', '%{file}', 'Sans'], capture_output=True, text=True, check=True).stdout
  return ImageFont.truetype(f, 100)


def text_w(t, ts):
  """Width in g of text t at xschem text size ts (0.083 g per font unit at size 0.2)."""
  return _font().getlength(t) * 0.083 * ts / 0.2


@lru_cache(maxsize=None)
def sym_box(path):
  """Body extent of a symbol relative to its origin, from its B/L lines and the @name/@symname texts."""
  xs, ys = [], []
  for l in Path(path).read_text().split('\n'):
    m = re.match(r'([BL]) \d+ (\S+) (\S+) (\S+) (\S+)', l)
    if m:
      xs += [float(m.group(2)), float(m.group(4))]; ys += [float(m.group(3)), float(m.group(5))]
    t = re.match(r'T \{@(?:name|symname)\} (\S+) (\S+)', l)
    if t:
      ys += [float(t.group(2)) - 4, float(t.group(2)) + 12]
  return min(xs), min(ys), max(xs), max(ys)


def label_rect(x, y, lab, right):
  """Text rectangle of a lab_pin (lab_pin2 for VDD,VSS) label at (x, y); right: text to the right (flip 1)."""
  tw = text_w(lab, 0.2 if lab == SUPPLY else 0.33)
  return (x + 7.5, y - 10, x + 7.5 + tw, y + 6) if right else (x - 7.5 - tw, y - 10, x - 7.5, y + 6)


def port_rect(x, y, lab):
  """The ipin/opin symbol with its own name text at (x, y)."""
  return (x - 25 - text_w(lab, 0.33), y - 10, x + 10, y + 6)


def title_rect(x, y):
  return (x + TITLE_W[0], y + TITLE_W[1], x + TITLE_W[2], y + TITLE_W[3])


def bbox(rs):
  return min(r[0] for r in rs), min(r[1] for r in rs), max(r[2] for r in rs), max(r[3] for r in rs)
