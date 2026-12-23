# Rerun from the repo root after editing: python scripts/gen_banner.py  (rewrites assets/banner-dark.svg and assets/banner-light.svg)
"""Generate the terminal banner SVGs for the profile README.

Layout is a fixed character grid: every text line gets textLength = chars * PITCH
(lengthAdjust="spacing", the default, so glyphs are never stretched), so line
width never depends on which monospace fallback font loads. Typing is done by
sliding a background-coloured cover rect right in steps(n), one step per
character (PITCH units each).

Default styles describe the FINAL frame; the CSS animations only describe how
the banner gets there, so reduced motion (or a renderer without CSS animation)
shows the finished terminal.
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

W = 830
FS = 29            # font size; 29 * 358/830 ≈ 12.5px on a 390px-wide phone
PITCH = 17.9       # char cell ≈ 0.617em, wider than common mono advances (0.55-0.60em)
X0 = 40            # left text margin
TITLE_H = 40
LH = 42            # line height
Y0 = TITLE_H + 50  # first baseline
GAP = 12           # extra space before each new prompt
PROMPTS_AFTER_FIRST = (3, 6)   # line indexes that get GAP above them

THEMES = {
    "dark": dict(body="#11161d", bar="#161b22", border="#30363d", text="#c9d1d9",
                 faint="#6e7681", accent="#5fb878",
                 dots=("#c4665f", "#c4a052", "#5fb878")),
    "light": dict(body="#f6f8fa", bar="#eaeef2", border="#d0d7de", text="#24292f",
                  faint="#8c959f", accent="#2f7d46",
                  dots=("#d27a72", "#cfa652", "#3f9a5a")),
}

# (segments, typed); segments = [(css class, text)]; typed lines type everything after "$ "
LINES = [
    ([("p", "$"), ("t", " whoami")], True),
    ([("n", "Lakkitha Niwunhella")], False),
    ([("t", "Software Engineer"), ("d", " · "), ("a", "AI/ML")], False),
    ([("p", "$"), ("t", " cat focus.txt")], True),
    ([("t", "Building practical machine learning")], False),
    ([("t", "and AI-powered apps")], False),
    ([("p", "$")], False),
]

# timeline (seconds)
T1_START, T1_DUR = 0.6, 0.8      # type "whoami"
OUT1 = 1.7                        # name + role appear
P2 = 2.1                          # second prompt appears
T2_START, T2_DUR = 2.5, 1.2      # type "cat focus.txt"
OUT2 = 4.0                        # focus text appears
P3 = 4.3                          # final prompt + resting cursor
SHOW = [0, OUT1, OUT1, P2, OUT2, OUT2, P3]

FINAL = len(LINES) - 1


def line_y(i):
    return Y0 + i * LH + GAP * sum(1 for j in PROMPTS_AFTER_FIRST if i >= j)


H = line_y(FINAL) + 40


def build(theme: str) -> str:
    c = THEMES[theme]
    cmd1 = len("whoami")
    cmd2 = len("cat focus.txt")
    css = f"""
    text {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
           font-size: {FS}px; white-space: pre; }}
    .title {{ font-size: 16px; fill: {c['faint']}; }}
    .p {{ fill: {c['accent']}; font-weight: 600; }}
    .t {{ fill: {c['text']}; }}
    .n {{ fill: {c['text']}; font-weight: 600; }}
    .d {{ fill: {c['faint']}; }}
    .a {{ fill: {c['accent']}; }}
    .cur {{ fill: {c['accent']}; opacity: .85; animation: blink 1.1s steps(1, end) infinite; }}

    /* Default styles are the FINAL frame; animations only describe how we got there. */
    .show {{ animation: show 1ms linear both; }}
    .ty1 {{ transform: translateX({cmd1 * PITCH:g}px);
            animation: ty1 {T1_DUR}s steps({cmd1}, end) {T1_START}s both; }}
    .ty2 {{ transform: translateX({cmd2 * PITCH:g}px);
            animation: ty2 {T2_DUR}s steps({cmd2}, end) {T2_START}s both; }}
    .life1 {{ opacity: 0; animation: life1 {OUT1}s steps(1, end) both; }}
    .life2 {{ opacity: 0; animation: life2 {OUT2}s steps(1, end) both; }}

    @keyframes show  {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @keyframes ty1   {{ from {{ transform: translateX(0); }} to {{ transform: translateX({cmd1 * PITCH:g}px); }} }}
    @keyframes ty2   {{ from {{ transform: translateX(0); }} to {{ transform: translateX({cmd2 * PITCH:g}px); }} }}
    @keyframes life1 {{ from {{ opacity: 1; }} to {{ opacity: 0; }} }}
    @keyframes life2 {{ 0% {{ opacity: 0; }} {P2 / OUT2 * 100:.2f}% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
    @keyframes blink {{ 0% {{ opacity: .85; }} 50% {{ opacity: 0; }} }}

    @media (prefers-reduced-motion: reduce) {{
      *, .cur {{ animation: none !important; }}
    }}"""

    out = []
    a = out.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
      'role="img" aria-labelledby="t d">')
    a('<title id="t">Lakkitha Niwunhella, Software Engineer · AI/ML</title>')
    a('<desc id="d">A terminal window. $ whoami prints Lakkitha Niwunhella, Software Engineer · AI/ML. '
      '$ cat focus.txt prints: Building practical machine learning and AI-powered apps.</desc>')
    a(f'<style>{css}\n  </style>')

    # window chrome
    a(f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="10" fill="{c["body"]}" stroke="{c["border"]}"/>')
    a(f'<path d="M.5 {TITLE_H} V10.5 a10 10 0 0 1 10-10 H{W-10.5} a10 10 0 0 1 10 10 V{TITLE_H} Z" '
      f'fill="{c["bar"]}"/>')
    a(f'<line x1=".5" y1="{TITLE_H}" x2="{W-.5}" y2="{TITLE_H}" stroke="{c["border"]}"/>')
    for i, col in enumerate(c["dots"]):
        a(f'<circle cx="{24 + i*24}" cy="{TITLE_H/2}" r="7" fill="{col}"/>')
    a(f'<text class="title" x="{W/2}" y="{TITLE_H/2 + 5.5}" text-anchor="middle">lakkitha@github: ~</text>')

    # text lines
    for i, (segs, typed) in enumerate(LINES):
        y = line_y(i)
        n = sum(len(s) for _, s in segs)
        tl = f' textLength="{n * PITCH:g}"' if n > 1 else ""
        spans = "".join(f'<tspan class="{k}">{escape(s)}</tspan>' for k, s in segs)
        style = f' style="animation-delay:{SHOW[i]}s"' if SHOW[i] else ""
        cls = ' class="show"' if SHOW[i] else ""
        a(f'<g{cls}{style}>')
        a(f'  <text x="{X0}" y="{y}"{tl}>{spans}</text>')
        if typed:
            k = 1 if i == 0 else 2
            cmd = n - 2
            # cover hides the not-yet-typed command; slides right one cell per step
            a(f'  <rect class="ty{k}" x="{X0 + 2*PITCH:g}" y="{y - FS - 2}" width="{cmd*PITCH + 4:g}" '
              f'height="{FS + 11}" fill="{c["body"]}"/>')
        a('</g>')

    # cursors: one per prompt; outer g = when it exists, middle g = typing position, rect = blink
    def cursor(i, life_cls, ty_cls):
        y = line_y(i)
        rect = (f'<rect class="cur" x="{X0 + 2*PITCH + 1:g}" y="{y - FS + 3}" '
                f'width="{PITCH - 2:g}" height="{FS + 4}" rx="2"/>')
        if ty_cls:
            rect = f'<g class="{ty_cls}">{rect}</g>'
        return f'<g class="{life_cls}">{rect}</g>' if life_cls else rect

    a(cursor(0, "life1", "ty1"))
    a(cursor(3, "life2", "ty2"))
    a(f'<g class="show" style="animation-delay:{P3}s">{cursor(FINAL, None, None)}</g>')
    a('</svg>')
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for th in THEMES:
        (OUT / f"banner-{th}.svg").write_text(build(th), encoding="utf-8", newline="\n")
        print("wrote", OUT / f"banner-{th}.svg")
