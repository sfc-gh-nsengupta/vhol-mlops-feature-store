"""Generate the step-by-step lifecycle diagram for the guide (lifecycle-1.svg ... lifecycle-6.svg).

Every stage uses the same layout. Parts added in earlier steps are muted, the part added in this
step is drawn at full strength, and later parts are not drawn yet.
"""

OUT = "/Users/nsengupta/projects/vhol-online-feature-store/docs/assets"

STAGES = {
    1: ("2.6", "Build a versioned training Dataset"),
    2: ("2.7", "Each experiment run logs a model version"),
    3: ("2.8", "The PRODUCTION alias marks the version in production"),
    4: ("2.9", "Batch scoring reads the model through the alias"),
    5: ("2.10", "ML Lineage links every step"),
    6: ("2.11", "The model monitor watches the production version"),
}

# Each part: (stage it appears in, SVG markup)
PARTS = [
    (1, '''
  <text class="cap" x="30" y="36">DATASET</text>
  <text class="sub" x="30" y="56">Immutable, versioned</text>
  <rect x="30" y="96" width="190" height="48" rx="10" fill="#FFFFFF" stroke="#C9D6DE" stroke-width="2"/>
  <text class="card" x="125" y="126" text-anchor="middle" style="fill:#8A99A4">Version 1</text>
  <rect x="30" y="172" width="190" height="48" rx="10" fill="#11567F"/>
  <text class="card" x="125" y="202" text-anchor="middle" style="fill:#FFFFFF">Version 2</text>'''),
    (2, '''
  <text class="cap" x="300" y="36">EXPERIMENT</text>
  <text class="sub" x="300" y="56">One run per attempt</text>
  <rect x="300" y="96" width="250" height="64" rx="12" fill="#EAF8FD" stroke="#29B5E8" stroke-width="2"/>
  <rect x="300" y="186" width="250" height="64" rx="12" fill="#EAF8FD" stroke="#29B5E8" stroke-width="2"/>
  <text class="card" x="320" y="124">Run 1</text>
  <text class="axis" x="320" y="144">parameters and test metrics</text>
  <text class="card" x="320" y="214">Run 2</text>
  <text class="axis" x="320" y="234">parameters and test metrics</text>
  <path class="link" marker-end="url(#head)" d="M222 196 C 260 196, 262 128, 296 128"/>
  <path class="link" marker-end="url(#head)" d="M222 196 C 260 196, 262 218, 296 218"/>
  <text class="axis" x="258" y="166" text-anchor="middle">trains</text>
  <text class="cap" x="640" y="36">MODEL</text>
  <text class="sub" x="640" y="56">Immutable versions</text>
  <rect x="640" y="96" width="230" height="64" rx="12" fill="#FFFFFF" stroke="#29B5E8" stroke-width="2"/>
  <rect x="640" y="186" width="230" height="64" rx="12" fill="#FFFFFF" stroke="#29B5E8" stroke-width="2"/>
  <text class="card" x="755" y="124" text-anchor="middle">Model version A</text>
  <text class="axis" x="755" y="144" text-anchor="middle">signatures, metrics</text>
  <text class="card" x="755" y="214" text-anchor="middle">Model version B</text>
  <text class="axis" x="755" y="234" text-anchor="middle">signatures, metrics</text>
  <path class="link" marker-end="url(#head)" d="M552 128 H636"/>
  <path class="link" marker-end="url(#head)" d="M552 218 H636"/>
  <text class="axis" x="594" y="118" text-anchor="middle">logs</text>
  <text class="axis" x="594" y="208" text-anchor="middle">logs</text>'''),
    (3, '''
  <rect x="640" y="186" width="230" height="64" rx="12" fill="none" stroke="#11567F" stroke-width="3"/>
  <rect x="680" y="284" width="150" height="36" rx="18" fill="#11567F"/>
  <text class="pill" x="755" y="308" text-anchor="middle">PRODUCTION</text>
  <line x1="755" y1="284" x2="755" y2="256" class="link" marker-end="url(#head)"/>
  <text class="axis" x="845" y="342" text-anchor="middle">alias: moves only to a better version</text>'''),
    (4, '''
  <text class="cap" x="970" y="36">CONSUMERS</text>
  <text class="sub" x="970" y="56">Use the alias</text>
  <rect x="970" y="186" width="200" height="52" rx="12" fill="#EAF8FD" stroke="#29B5E8" stroke-width="2"/>
  <text class="card" x="1070" y="218" text-anchor="middle">Batch scoring</text>
  <path class="link" marker-end="url(#head)" d="M832 302 H900 V212 H966"/>
  <text class="axis" x="936" y="178" text-anchor="middle">read through</text>
  <text class="axis" x="936" y="194" text-anchor="middle">the alias</text>'''),
    (5, '''
  <line x1="30" y1="380" x2="1170" y2="380" stroke="#29B5E8" stroke-width="3"/>
  <g fill="#29B5E8"><circle cx="125" cy="380" r="6"/><circle cx="425" cy="380" r="6"/><circle cx="755" cy="380" r="6"/><circle cx="1070" cy="380" r="6"/></g>
  <text class="cap" x="30" y="410" style="font-size:15px">ML LINEAGE</text>
  <text class="sub" x="30" y="428">Records every link, so any prediction traces back to its model version, run and Dataset version.</text>'''),
    (6, '''
  <rect x="970" y="262" width="200" height="52" rx="12" fill="#EAF8FD" stroke="#29B5E8" stroke-width="2"/>
  <text class="card" x="1070" y="294" text-anchor="middle">Model monitor</text>
  <path class="link" marker-end="url(#head)" d="M900 288 H966"/>'''),
]

HEAD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 445" role="img" aria-labelledby="title desc" font-family="Lato, Helvetica, Arial, sans-serif">
  <title id="title">{title}</title>
  <desc id="desc">{desc}</desc>
  <defs>
    <marker id="head" viewBox="0 0 10 10" refX="8" refY="5" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="12" orient="auto"><path d="M0 0 L10 5 L0 10Z" fill="#11567F"/></marker>
    <style>
      .cap{{font-size:16px;font-weight:700;fill:#11567F;letter-spacing:.5px}}
      .sub{{font-size:13px;fill:#5B6B77}}
      .axis{{font-size:12px;fill:#5B6B77}}
      .card{{font-size:15px;font-weight:700;fill:#24323D}}
      .pill{{font-size:14px;font-weight:700;fill:#FFFFFF;letter-spacing:.5px}}
      .link{{fill:none;stroke:#11567F;stroke-width:2.5}}
    </style>
  </defs>
'''

DESC = ("An immutable, versioned Dataset trains the runs of an experiment. Each run logs its model as an "
        "immutable model version. A PRODUCTION alias points at the version in production. Batch scoring and "
        "the model monitor read the model through the alias. ML Lineage records every link.")

for stage, (step, title) in STAGES.items():
    body = []
    for part_stage, markup in PARTS:
        if part_stage < stage:
            body.append(f'  <g opacity=".38">{markup}\n  </g>')
        elif part_stage == stage:
            body.append(f'  <g>{markup}\n  </g>')
    svg = HEAD.format(title=f"Step {step}: {title}", desc=DESC) + "\n".join(body) + "\n</svg>\n"
    open(f"{OUT}/lifecycle-{stage}.svg", "w").write(svg)
print("wrote 6 stages")
