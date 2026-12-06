"""Draw docs/assets/mlops-reference-architecture.svg: the MLOps reference architecture from the
Snowflake docs (https://docs.snowflake.com/en/developer-guide/snowflake-ml/mlops), with the parts
this lab uses in Snowflake blue and the rest in grey."""

from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs" / "assets" / "mlops-reference-architecture.svg"

BLUE, BLUE_FILL, BLUE_TEXT = "#29B5E8", "#E9F7FD", "#11567F"
GREY, GREY_FILL, GREY_TEXT = "#CFCFCF", "#F5F5F5", "#8A999E"
LINE, LINE_USED = "#B9B9B9", "#5A8FAE"
FONT = "font-family:Lato,Helvetica,Arial,sans-serif"

parts = []


def box(x, y, w, h, title, sub, used):
    stroke, fill, text = (BLUE, BLUE_FILL, BLUE_TEXT) if used else (GREY, GREY_FILL, GREY_TEXT)
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{1.6 if used else 1}"/>')
    cx = x + w / 2
    parts.append(f'<text x="{cx}" y="{y + h / 2 - 2}" text-anchor="middle" style="{FONT};font-size:13px;font-weight:700" fill="{text}">{title}</text>')
    parts.append(f'<text x="{cx}" y="{y + h / 2 + 14}" text-anchor="middle" style="{FONT};font-size:10.5px" fill="{text}">{sub}</text>')


def diamond(cx, cy, w, h, title, sub, used):
    stroke, fill, text = (BLUE, BLUE_FILL, BLUE_TEXT) if used else (GREY, GREY_FILL, GREY_TEXT)
    pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
    parts.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
    parts.append(f'<text x="{cx}" y="{cy - 2}" text-anchor="middle" style="{FONT};font-size:13px;font-weight:700" fill="{text}">{title}</text>')
    parts.append(f'<text x="{cx}" y="{cy + 13}" text-anchor="middle" style="{FONT};font-size:10.5px" fill="{text}">{sub}</text>')


def database(x, y, title, sub):
    parts.append(f'<g fill="none" stroke="{GREY}" stroke-width="1.2">'
                 f'<ellipse cx="{x + 10}" cy="{y + 4}" rx="10" ry="4"/>'
                 f'<path d="M{x} {y + 4} v20 a10 4 0 0 0 20 0 v-20"/></g>')
    parts.append(f'<text x="{x + 30}" y="{y + 12}" style="{FONT};font-size:12.5px;font-weight:700" fill="{GREY_TEXT}">{title}</text>')
    parts.append(f'<text x="{x + 30}" y="{y + 27}" style="{FONT};font-size:10.5px" fill="{GREY_TEXT}">{sub}</text>')


def panel(x, y, w, h, title, note, used, dashed=False):
    stroke = BLUE if used else GREY
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#FFFFFF" stroke="{stroke}" stroke-width="1.4"{dash}/>')
    color = BLUE_TEXT if used else GREY_TEXT
    parts.append(f'<text x="{x + 14}" y="{y + 20}" style="{FONT};font-size:12px;font-weight:800;letter-spacing:.5px" fill="{color}">{title}</text>')
    if note:
        parts.append(f'<text x="{x + w - 12}" y="{y + 20}" text-anchor="end" style="{FONT};font-size:10.5px" fill="{GREY_TEXT}">{note}</text>')


def arrow(points, used=False, dashed=False, label=None, label_at=None):
    color = LINE_USED if used else LINE
    d = "M" + " L".join(f"{x} {y}" for x, y in points)
    dash = ' stroke-dasharray="4 3"' if dashed else ""
    marker = "url(#ah-used)" if used else "url(#ah)"
    parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.3"{dash} marker-end="{marker}"/>')
    if label:
        lx, ly = label_at
        parts.append(f'<text x="{lx}" y="{ly}" style="{FONT};font-size:10.5px" fill="{BLUE_TEXT if used else GREY_TEXT}">{label}</text>')


W, H = 960, 800
parts.append(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')

# Git and CI/CD.
panel(28, 32, 908, 135, "GIT + CI/CD (FOR EXAMPLE, GITHUB ACTIONS)", None, False)
row = [("Feature branch", "code + config", 44), ("Pull request", "lint + unit tests", 192),
       ("Merge to main", "triggers deploy", 340), ("PROD approval", "required reviewer", 487),
       ("Release tag", "on success", 634), ("Rollback", "restore prior model", 781)]
for title, sub, x in row:
    box(x, 58, 130, 44, title, sub, False)
for (_, _, a), (_, _, b) in zip(row[:-2], row[1:-1]):
    arrow([(a + 130, 80), (b - 4, 80)])
box(192, 112, 130, 44, "Scheduled retrain", "fresh data", False)
box(781, 112, 130, 44, "Traffic change", "committed weights", False)

# Environments.
panel(28, 192, 210, 412, "DEV", "experiment", True)
panel(255, 192, 278, 412, "STAGE", "trains on PROD data", False)
panel(550, 192, 386, 412, "PROD", "serve the approved model", False)

box(44, 226, 177, 44, "Notebooks", "explore + iterate", True)
box(44, 290, 177, 44, "Feature Store", "dev feature views", True)
box(44, 354, 177, 44, "Experiments", "params + metrics", True)
box(44, 418, 177, 44, "Run on demand", "full pipeline", True)
database(48, 548, "DEV database", "own warehouse + pool")

box(271, 226, 168, 44, "Feature Store", "features from PROD data", True)
box(271, 290, 168, 44, "Train model", "ML Job, task graph", False)
diamond(355, 376, 150, 50, "Gate", "vs PROD", True)
box(456, 354, 64, 44, "Alert", "", False)
box(271, 418, 168, 44, "Register model", "STAGE registry", True)
box(271, 482, 168, 44, "Validate serving", "batch + monitor check", False)
database(275, 548, "STAGE database", "own warehouse + pool")
arrow([(355, 270), (355, 286)], used=True, label="dataset", label_at=(362, 282))
arrow([(355, 334), (355, 347)])
arrow([(355, 401), (355, 414)], used=True, label="pass", label_at=(362, 411))
arrow([(430, 376), (452, 376)], label="fail", label_at=(433, 369))
arrow([(355, 462), (355, 478)])

box(567, 226, 352, 44, "Promote approved model", "copy from STAGE registry", True)
box(567, 290, 172, 44, "Feature Store", "prod feature views", True)
box(748, 290, 171, 44, "Real-time service", "SPCS, per version", False)
box(567, 354, 172, 44, "Batch scoring task", "scheduled", True)
box(748, 354, 171, 44, "Gateway", "stable URL, traffic split", False)
box(567, 418, 172, 44, "Scored tables", "model version per row", True)
box(748, 418, 171, 44, "REST endpoint", "HTTPS, per method", False)
box(567, 482, 352, 44, "Model monitor", "drift + performance alerts", True)
database(571, 548, "PROD database", "source data, warehouse + pool")
arrow([(653, 334), (653, 350)], used=True, label="features", label_at=(660, 346))
arrow([(653, 398), (653, 414)], used=True)
arrow([(653, 462), (653, 478)], used=True)
arrow([(833, 270), (833, 286)])
arrow([(833, 334), (833, 350)])
arrow([(833, 398), (833, 414)])
arrow([(833, 462), (833, 478)])
arrow([(439, 440), (545, 440), (545, 248), (563, 248)], used=True, label="promote", label_at=(462, 433))

arrow([(109, 102), (109, 222)], dashed=True, label="develop", label_at=(116, 182))
arrow([(257, 156), (257, 176), (330, 176), (330, 222)], dashed=True, label="retrain", label_at=(286, 188))
arrow([(405, 102), (405, 222)], label="deploy STAGE", label_at=(412, 182))
arrow([(552, 102), (552, 172), (743, 172), (743, 222)], label="deploy PROD", label_at=(652, 186))
arrow([(911, 134), (926, 134), (926, 376), (923, 376)], label="update traffic %", label_at=(830, 186))

parts.append(f'<path d="M60 604 v20 h520 v-20" fill="none" stroke="{LINE}" stroke-width="1.1" stroke-dasharray="4 3"/>')
parts.append(f'<text x="482" y="640" text-anchor="middle" style="{FONT};font-size:10.5px" fill="{GREY_TEXT}">PROD source data is read-only to DEV and STAGE; each environment writes only to its own database</text>')

panel(28, 656, 908, 86, "GOVERNANCE (ALL ENVIRONMENTS)", None, False, dashed=True)
gov = [("Role per environment", "least-privilege grants", False), ("OIDC sign-in", "no stored secrets", False),
       ("Approval gates", "protected environments", False), ("Lineage + audit", "model to data + commit", True)]
for i, (title, sub, used) in enumerate(gov):
    box(44 + i * 223, 684, 207, 44, title, sub, used)

parts.append(f'<rect x="28" y="762" width="22" height="14" rx="3" fill="{BLUE_FILL}" stroke="{BLUE}" stroke-width="1.6"/>')
parts.append(f'<text x="58" y="773" style="{FONT};font-size:12px" fill="{BLUE_TEXT}">Used in this lab</text>')
parts.append(f'<rect x="178" y="762" width="22" height="14" rx="3" fill="{GREY_FILL}" stroke="{GREY}"/>')
parts.append(f'<text x="208" y="773" style="{FONT};font-size:12px" fill="{GREY_TEXT}">Not covered in this lab</text>')

defs = (f'<defs>'
        f'<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="{LINE}"/></marker>'
        f'<marker id="ah-used" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="{LINE_USED}"/></marker>'
        f'</defs>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
       f'aria-label="MLOps reference architecture on Snowflake with DEV, STAGE and PROD environments, with the parts used in this lab highlighted">'
       + defs + "".join(parts) + "</svg>\n")
OUT.write_text(svg)
print(f"Wrote {OUT}")
