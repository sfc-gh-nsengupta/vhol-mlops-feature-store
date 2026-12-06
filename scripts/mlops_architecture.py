"""Draw docs/assets/mlops-architecture.svg: an MLOps architecture on Snowflake.

Experimentation sits at the top and the automated production pipeline below it. Every box is
labelled with the Snowflake capability that fills it. Parts this lab uses are in Snowflake
blue; the rest are grey."""

from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs" / "assets" / "mlops-architecture.svg"

BLUE, BLUE_FILL, BLUE_TEXT = "#29B5E8", "#E9F7FD", "#11567F"
GREY, GREY_FILL, GREY_TEXT = "#CFCFCF", "#F5F5F5", "#8A999E"
LINE, LINE_USED = "#B9B9B9", "#5A8FAE"
FONT = "font-family:Lato,Helvetica,Arial,sans-serif"

parts = []


def colours(used):
    return (BLUE, BLUE_FILL, BLUE_TEXT) if used else (GREY, GREY_FILL, GREY_TEXT)


def label(cx, cy, title, sub, colour, size=13):
    if sub:
        parts.append(f'<text x="{cx}" y="{cy - 3}" text-anchor="middle" style="{FONT};font-size:{size}px;font-weight:700" fill="{colour}">{title}</text>')
        parts.append(f'<text x="{cx}" y="{cy + 13}" text-anchor="middle" style="{FONT};font-size:10.5px" fill="{colour}">{sub}</text>')
    else:
        parts.append(f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" style="{FONT};font-size:{size}px;font-weight:700" fill="{colour}">{title}</text>')


def box(x, y, w, h, title, sub, used, rx=6):
    stroke, fill, text = colours(used)
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{1.6 if used else 1}"/>')
    label(x + w / 2, y + h / 2, title, sub, text)


def store(x, y, w, h, title, sub, used):
    """A cylinder, for things that hold state: the Feature Store and the Model Registry."""
    stroke, fill, text = colours(used)
    ry = 9
    parts.append(f'<path d="M{x} {y + ry} v{h - 2 * ry} a{w / 2} {ry} 0 0 0 {w} 0 v{-(h - 2 * ry)}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
    parts.append(f'<ellipse cx="{x + w / 2}" cy="{y + ry}" rx="{w / 2}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
    label(x + w / 2, y + h / 2 + 4, title, sub, text)


def pill(x, y, w, h, title, sub, used):
    box(x, y, w, h, title, sub, used, rx=h / 2)


def arrow(points, used=False, dashed=False):
    color = LINE_USED if used else LINE
    d = "M" + " L".join(f"{x} {y}" for x, y in points)
    dash = ' stroke-dasharray="4 3"' if dashed else ""
    marker = "url(#ah-used)" if used else "url(#ah)"
    parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.4"{dash} marker-end="{marker}"/>')


def note(x, y, text, anchor="start", colour=GREY_TEXT, weight=400, size=11):
    parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" style="{FONT};font-size:{size}px;font-weight:{weight}" fill="{colour}">{text}</text>')


W, H = 980, 560
parts.append(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')

# Experimentation.
note(40, 34, "EXPERIMENT", weight=800, colour=BLUE_TEXT, size=12)
box(150, 58, 150, 54, "Explore the data", "Notebooks", True)
box(340, 58, 190, 54, "Train and compare models", "Experiments", True)
box(370, 4, 130, 36, "Explain models", "Explainability", True)
box(570, 58, 150, 54, "Commit the code", "Git, Workspaces", False)
box(760, 58, 180, 54, "Build, test and deploy", "CI/CD", False)
arrow([(300, 85), (336, 85)], used=True)
arrow([(435, 58), (435, 44)], used=True)
arrow([(530, 85), (566, 85)])
arrow([(720, 85), (756, 85)])

# Divider between experimentation and production.
parts.append(f'<path d="M150 150 H940" stroke="{GREY}" stroke-width="1.2" stroke-dasharray="6 5"/>')
note(160, 143, "development")
note(160, 166, "production")
note(40, 196, "RUN IN PRODUCTION", weight=800, colour=BLUE_TEXT, size=12)

# Feature Store feeds experimentation, training and scoring.
store(36, 214, 96, 150, "Feature", "Store", True)
arrow([(84, 214), (84, 85), (146, 85)], used=True)

# The training pipeline, run on a schedule by a task graph.
parts.append(f'<rect x="168" y="214" width="560" height="112" rx="8" fill="#FFFFFF" stroke="{GREY}" stroke-width="1.2"/>')
note(182, 234, "Training pipeline, run on a schedule by a task graph")
steps = [("Build a Dataset", "point-in-time"), ("Train", "candidate models"),
         ("Evaluate", "on held-out data"), ("Validate", "beat production?")]
for i, (title, sub) in enumerate(steps):
    x = 184 + i * 134
    box(x, 250, 118, 54, title, sub, True)
    if i:
        arrow([(x - 16, 277), (x - 4, 277)], used=True)
arrow([(132, 277), (180, 277)], used=True)
arrow([(940, 112), (940, 190), (448, 190), (448, 210)])

# What the pipeline records.
box(168, 350, 560, 40, "Lineage and run history", "ML Lineage, Experiments", True)
arrow([(448, 326), (448, 346)], used=True)

# Registry, serving, applications.
store(770, 214, 170, 112, "Model Registry", "versions + PRODUCTION alias", True)
arrow([(728, 277), (766, 277)], used=True)
box(770, 352, 170, 54, "Serve predictions", "batch or real-time", True)
arrow([(855, 326), (855, 348)], used=True)
box(770, 432, 170, 44, "Applications", "dashboards, apps, APIs", True)
arrow([(855, 406), (855, 428)], used=True)

# Monitoring closes the loop.
box(470, 432, 220, 54, "Monitor drift and performance", "ML Observability", True)
arrow([(770, 454), (694, 454)], used=True)
note(732, 447, "predictions", anchor="middle", colour=BLUE_TEXT, size=10.5)
pill(228, 438, 150, 42, "Retrain", "schedule or alert", False)
arrow([(470, 459), (382, 459)])
arrow([(303, 438), (303, 330)])
arrow([(84, 364), (84, 520), (958, 520), (958, 379), (944, 379)], used=True)
note(520, 536, "the same features feed scoring", anchor="middle", colour=BLUE_TEXT)

# Legend.
parts.append(f'<rect x="36" y="410" width="20" height="13" rx="3" fill="{BLUE_FILL}" stroke="{BLUE}" stroke-width="1.6"/>')
note(62, 421, "Used in this lab", colour=BLUE_TEXT, size=11.5)
parts.append(f'<rect x="36" y="432" width="20" height="13" rx="3" fill="{GREY_FILL}" stroke="{GREY}"/>')
note(62, 443, "Not covered", size=11.5)

defs = (f'<defs>'
        f'<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="{LINE}"/></marker>'
        f'<marker id="ah-used" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="{LINE_USED}"/></marker>'
        f'</defs>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
       f'aria-label="An MLOps architecture on Snowflake, with the parts used in this lab highlighted">'
       + defs + "".join(parts) + "</svg>\n")
OUT.write_text(svg)
print(f"Wrote {OUT}")
