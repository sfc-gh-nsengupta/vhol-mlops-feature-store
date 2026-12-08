"""Draw the MLOps architecture on Snowflake.

Experimentation sits at the top and the automated production pipeline below it. Every box is
labelled with the Snowflake capability that fills it.

- docs/assets/mlops-architecture.svg: the welcome-page view. Parts the lab uses are blue.
- docs/assets/flow-<step>.svg: one view per lab step. The step's own parts are blue, parts
  from earlier steps are faded blue, and everything else is grey.
"""

from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "docs" / "assets"

BLUE, BLUE_FILL, BLUE_TEXT = "#29B5E8", "#E9F7FD", "#11567F"
DONE, DONE_FILL, DONE_TEXT = "#A9DDF3", "#F4FBFE", "#6C9AB4"
GREY, GREY_FILL, GREY_TEXT = "#CFCFCF", "#F5F5F5", "#8A999E"
LINE, LINE_USED = "#B9B9B9", "#5A8FAE"
FONT = "font-family:Lato,Helvetica,Arial,sans-serif"

# Parts of the architecture that the lab uses.
IN_LAB = {"explore", "train", "explain", "fs", "dataset", "train_p", "experiments", "validate",
          "lineage", "registry", "serve", "monitor"}

# Lab step -> the parts it covers. Earlier steps' parts are shown as done.
STEPS = [
    ("2-3", {"explore"}),
    ("2-5", {"fs"}),
    ("2-6", {"dataset"}),
    ("2-7", {"train", "train_p", "experiments"}),
    ("2-8", {"validate", "registry", "explain"}),
    ("2-9", {"serve"}),
    ("2-10", {"lineage"}),
    ("2-11", {"monitor"}),
]


def draw(state, legend):
    """state(key) returns 'current', 'done', 'lab' or 'off'."""
    parts = []

    def colours(key):
        s = state(key)
        if s in ("current", "lab"):
            return BLUE, BLUE_FILL, BLUE_TEXT, 1.8 if s == "current" else 1.6
        if s == "done":
            return DONE, DONE_FILL, DONE_TEXT, 1.4
        return GREY, GREY_FILL, GREY_TEXT, 1

    def label(cx, cy, title, sub, colour):
        if sub:
            parts.append(f'<text x="{cx}" y="{cy - 3}" text-anchor="middle" style="{FONT};font-size:13px;font-weight:700" fill="{colour}">{title}</text>')
            parts.append(f'<text x="{cx}" y="{cy + 13}" text-anchor="middle" style="{FONT};font-size:10.5px" fill="{colour}">{sub}</text>')
        else:
            parts.append(f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" style="{FONT};font-size:13px;font-weight:700" fill="{colour}">{title}</text>')

    def box(key, x, y, w, h, title, sub, rx=6):
        stroke, fill, text, sw = colours(key)
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        label(x + w / 2, y + h / 2, title, sub, text)

    def store(key, x, y, w, h, title, sub):
        stroke, fill, text, sw = colours(key)
        ry = 9
        parts.append(f'<path d="M{x} {y + ry} v{h - 2 * ry} a{w / 2} {ry} 0 0 0 {w} 0 v{-(h - 2 * ry)}" '
                     f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        parts.append(f'<ellipse cx="{x + w / 2}" cy="{y + ry}" rx="{w / 2}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        label(x + w / 2, y + h / 2 + 4, title, sub, text)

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
    box("explore", 150, 58, 150, 54, "Explore the data", "Notebooks")
    box("train", 340, 58, 190, 54, "Train and compare models", "Experiments")
    box("explain", 370, 4, 130, 36, "Explain models", "Explainability")
    box("commit", 570, 58, 150, 54, "Commit the code", "Git, Workspaces")
    box("cicd", 760, 58, 180, 54, "Build, test and deploy", "CI/CD")
    arrow([(300, 85), (336, 85)], used=True)
    arrow([(435, 58), (435, 44)], used=True)
    arrow([(530, 85), (566, 85)])
    arrow([(720, 85), (756, 85)])

    parts.append(f'<path d="M150 150 H940" stroke="{GREY}" stroke-width="1.2" stroke-dasharray="6 5"/>')
    note(160, 143, "development")
    note(160, 166, "production")
    note(40, 196, "RUN IN PRODUCTION", weight=800, colour=BLUE_TEXT, size=12)

    store("fs", 36, 214, 96, 150, "Feature", "Store")
    arrow([(84, 214), (84, 85), (146, 85)], used=True)

    parts.append(f'<rect x="168" y="214" width="432" height="112" rx="8" fill="#FFFFFF" stroke="{GREY}" stroke-width="1.2"/>')
    note(182, 234, "Training pipeline, run on a schedule by a task graph")
    steps = [("dataset", "Build a Dataset", "point-in-time"), ("train_p", "Train and evaluate", "candidate models"),
             ("validate", "Validate", "beat production?")]
    for i, (key, title, sub) in enumerate(steps):
        x = 182 + i * 140
        box(key, x, 250, 124, 54, title, sub)
        if i:
            arrow([(x - 16, 277), (x - 4, 277)], used=True)
    arrow([(132, 277), (178, 277)], used=True)
    arrow([(940, 112), (940, 190), (384, 190), (384, 210)])

    store("experiments", 620, 214, 122, 112, "Experiments", "runs and metrics")
    arrow([(600, 277), (616, 277)], used=True)

    box("lineage", 168, 350, 472, 40, "Trace lineage", "ML Lineage")
    arrow([(384, 326), (384, 346)], used=True)

    store("registry", 770, 214, 170, 112, "Model Registry", "versions + PRODUCTION alias")
    arrow([(742, 277), (766, 277)], used=True)
    note(756, 268, "logs", anchor="middle", colour=BLUE_TEXT, size=10)
    box("serve", 770, 352, 170, 54, "Serve predictions", "batch or real-time")
    arrow([(855, 326), (855, 348)], used=True)
    arrow([(855, 406), (855, 426)], dashed=True)
    note(855, 442, "to applications, dashboards and APIs", anchor="middle", size=10.5)

    box("monitor", 470, 432, 220, 54, "Monitor drift and performance", "ML Observability")
    arrow([(770, 318), (752, 318), (752, 340), (660, 340), (660, 428)], used=True)
    note(706, 356, "on a model version", anchor="middle", colour=BLUE_TEXT, size=10.5)
    arrow([(770, 400), (720, 400), (720, 459), (694, 459)], used=True)
    note(745, 394, "predictions", anchor="middle", colour=BLUE_TEXT, size=10.5)
    box("retrain", 228, 438, 150, 42, "Retrain", "schedule or alert", rx=21)
    arrow([(470, 459), (382, 459)])
    arrow([(303, 438), (303, 330)])
    arrow([(84, 364), (84, 520), (958, 520), (958, 379), (944, 379)], used=True)
    note(520, 536, "the same features feed scoring", anchor="middle", colour=BLUE_TEXT)

    y = 410
    for stroke, fill, text, name in legend:
        parts.append(f'<rect x="36" y="{y}" width="20" height="13" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
        note(62, y + 11, name, colour=text, size=11.5)
        y += 22

    defs = (f'<defs>'
            f'<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="{LINE}"/></marker>'
            f'<marker id="ah-used" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="{LINE_USED}"/></marker>'
            f'</defs>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="An MLOps architecture on Snowflake">' + defs + "".join(parts) + "</svg>\n")


welcome = draw(lambda k: "lab" if k in IN_LAB else "off",
               [(BLUE, BLUE_FILL, BLUE_TEXT, "Used in this lab"), (GREY, GREY_FILL, GREY_TEXT, "Not covered")])
(ASSETS / "mlops-architecture.svg").write_text(welcome)

done = set()
for name, current in STEPS:
    svg = draw(lambda k, c=current, d=frozenset(done): "current" if k in c else "done" if k in d else "off",
               [(BLUE, BLUE_FILL, BLUE_TEXT, "This step"), (DONE, DONE_FILL, DONE_TEXT, "Earlier steps"),
                (GREY, GREY_FILL, GREY_TEXT, "Later or not covered")])
    (ASSETS / f"flow-{name}.svg").write_text(svg)
    done |= current

print("Wrote mlops-architecture.svg and", len(STEPS), "flow diagrams")
