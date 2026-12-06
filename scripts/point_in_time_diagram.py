"""Draw docs/assets/point-in-time.svg: how a point-in-time join builds a training row.

Each feature lives on its own timeline and changes at its own pace. A transaction is a
moment; the training row is the slice through every feature at that moment. The future is
fogged, and reaching into it is data leakage."""

import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs" / "assets" / "point-in-time.svg"

BLUE, BLUE_DARK, BLUE_FILL = "#29B5E8", "#11567F", "#E9F7FD"
ROSE, ROSE_TEXT = "#D45B90", "#A23C6A"
INK, MUTED, RULE = "#24323D", "#8A999E", "#DDE3E8"
FONT = "font-family:Lato,Helvetica,Arial,sans-serif"

W, H = 960, 560
X0, X1, NOW = 210, 930, 600
parts = []


def text(x, y, s, size=12, weight=400, colour=INK, anchor="start", italic=False):
    style = f"{FONT};font-size:{size}px;font-weight:{weight}" + (";font-style:italic" if italic else "")
    parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" style="{style}" fill="{colour}">{s}</text>')


parts.append(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')

# Lane labels.
lanes = [(78, "Credit score", "changes rarely"),
         (172, "Spend, last 24 hours", "changes all the time"),
         (262, "Transactions", "the spine: one moment each")]
for y, title, sub in lanes:
    text(30, y - 2, title, size=13, weight=700, colour=BLUE_DARK)
    text(30, y + 15, sub, size=11, colour=MUTED, italic=True)
    parts.append(f'<path d="M{X0} {y + 28} H{X1}" stroke="{RULE}" stroke-width="1"/>')

# Credit score: a step that drops after the fraud is confirmed.
CHANGE = 770
parts.append(f'<path d="M{X0} 70 H{CHANGE} V104 H{X1}" fill="none" stroke="{BLUE}" stroke-width="3" stroke-linejoin="round"/>')

# Spend in the last 24 hours: a busy line.
random.seed(7)
pts, x = [], X0
while x <= X1:
    y = 180 - 22 * (0.5 + 0.5 * math.sin(x / 37.0)) - random.uniform(0, 14)
    pts.append((x, y))
    x += 9
now_y = min(pts, key=lambda p: abs(p[0] - NOW))[1]
area = f"M{X0} 196 " + " ".join(f"L{px:.0f} {py:.1f}" for px, py in pts) + f" L{X1} 196 Z"
line = "M" + " L".join(f"{px:.0f} {py:.1f}" for px, py in pts)
parts.append(f'<path d="{area}" fill="{BLUE_FILL}"/>')
parts.append(f'<path d="{line}" fill="none" stroke="{BLUE}" stroke-width="2" stroke-linejoin="round"/>')

# Transactions: every dot is a moment in the spine.
random.seed(3)
for i in range(34):
    tx = X0 + 12 + i * 21 + random.uniform(-5, 5)
    if abs(tx - NOW) > 14:
        parts.append(f'<circle cx="{tx:.0f}" cy="262" r="4" fill="#FFFFFF" stroke="{MUTED}" stroke-width="1.4"/>')

# The future is fogged.
parts.append(f'<rect x="{NOW}" y="34" width="{X1 - NOW + 14}" height="262" fill="url(#fog)"/>')
text(X1, 50, "the future: not known yet", size=11, colour=MUTED, anchor="end", italic=True)
text(CHANGE + 10, 96, "410", size=12.5, weight=800, colour=ROSE_TEXT)
text(CHANGE + 10, 124, "lowered after the fraud is confirmed", size=10.5, weight=700, colour=ROSE_TEXT)

# The moment of the transaction: a beam through every lane.
parts.append(f'<rect x="{NOW - 7}" y="34" width="14" height="262" rx="7" fill="{BLUE}" opacity="0.12"/>')
parts.append(f'<path d="M{NOW} 34 V296" stroke="{BLUE_DARK}" stroke-width="2"/>')
text(NOW, 24, "12 Nov, 14:05: this transaction", size=12, weight=700, colour=BLUE_DARK, anchor="middle")

# Where the beam crosses each lane.
crossings = [(NOW, 70, "720"), (NOW, now_y, "450"), (NOW, 262, None)]
for cx, cy, val in crossings:
    parts.append(f'<circle cx="{cx}" cy="{cy:.1f}" r="7" fill="{BLUE_DARK}" stroke="#FFFFFF" stroke-width="2.5"/>')
    if val:
        text(cx - 12, cy - 10, val, size=12.5, weight=800, colour=BLUE_DARK, anchor="end")
text(NOW - 12, 290, "2,300 · risky merchant", size=11.5, weight=700, colour=BLUE_DARK, anchor="end")

# The training row is the slice.
ROW_Y = 400
cols = [("Time", "12 Nov 14:05"), ("Amount", "2,300"), ("Risky merchant", "1"),
        ("Spend, 24h", "450"), ("Credit score", "720"), ("IS_FRAUD", "1")]
cw, rx0 = 140, 60
for i, (head, val) in enumerate(cols):
    x = rx0 + i * cw
    parts.append(f'<rect x="{x}" y="{ROW_Y}" width="{cw}" height="28" fill="#F2F5F9" stroke="{RULE}"/>')
    text(x + cw / 2, ROW_Y + 19, head, size=11.5, weight=700, colour=MUTED, anchor="middle")
    parts.append(f'<rect x="{x}" y="{ROW_Y + 28}" width="{cw}" height="36" fill="#FFFFFF" stroke="{RULE}"/>')
    text(x + cw / 2, ROW_Y + 52, val, size=14, weight=800 if i in (3, 4) else 600, colour=BLUE_DARK, anchor="middle")
text(rx0, ROW_Y + 88, "THE TRAINING ROW: EVERY FEATURE AS IT WAS AT THAT MOMENT", size=11.5, weight=800, colour=BLUE_DARK)

# Each crossing drops into its column.
def flow(x1, y1, x2, y2, colour, dashed=False, width=1.6):
    dash = ' stroke-dasharray="5 4"' if dashed else ""
    mid = (y1 + y2) / 2
    parts.append(f'<path d="M{x1} {y1} C{x1} {mid}, {x2} {mid}, {x2} {y2}" fill="none" stroke="{colour}" '
                 f'stroke-width="{width}"{dash} opacity="0.9"/>')

flow(NOW, 300, rx0 + 0.5 * cw, ROW_Y - 2, BLUE)
flow(NOW, 300, rx0 + 1.5 * cw, ROW_Y - 2, BLUE)
flow(NOW, 300, rx0 + 2.5 * cw, ROW_Y - 2, BLUE)
flow(NOW, 300, rx0 + 3.5 * cw, ROW_Y - 2, BLUE)
flow(NOW, 300, rx0 + 4.5 * cw, ROW_Y - 2, BLUE)
flow(NOW, 300, rx0 + 5.5 * cw, ROW_Y - 2, BLUE)

# Leakage: reaching into the fog for a value from after the moment.
lx, ly = rx0 + 5 * cw - 22, ROW_Y + 60
parts.append(f'<path d="M{CHANGE + 30} 108 C{CHANGE + 40} 240, {lx + 30} 330, {lx + 4} {ly - 26}" fill="none" '
             f'stroke="{ROSE}" stroke-width="1.8" stroke-dasharray="6 5"/>')
parts.append(f'<circle cx="{lx + 4}" cy="{ly - 14}" r="11" fill="#FFFFFF" stroke="{ROSE}" stroke-width="2"/>')
parts.append(f'<path d="M{lx - 1} {ly - 19} l10 10 M{lx + 9} {ly - 19} l-10 10" stroke="{ROSE}" stroke-width="2.2" stroke-linecap="round"/>')
text(950, 318, "Using 410 here would be", size=11.5, weight=700, colour=ROSE_TEXT, anchor="end")
text(950, 334, "data leakage: a value", size=11.5, colour=ROSE_TEXT, anchor="end")
text(950, 350, "from after the moment", size=11.5, colour=ROSE_TEXT, anchor="end")

text(rx0, ROW_Y + 108, "Every dot in the spine gets its own slice, so the same features give a different row for every transaction.",
     size=12, colour=MUTED, italic=True)

defs = (f'<defs><linearGradient id="fog" x1="0" x2="1" y1="0" y2="0">'
        f'<stop offset="0" stop-color="#FFFFFF" stop-opacity="0.15"/>'
        f'<stop offset="0.12" stop-color="#EEF2F5" stop-opacity="0.78"/>'
        f'<stop offset="1" stop-color="#E6EBEF" stop-opacity="0.9"/></linearGradient></defs>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
       f'aria-label="How a point-in-time join builds a training row">' + defs + "".join(parts) + "</svg>\n")
OUT.write_text(svg)
print(f"Wrote {OUT}")
