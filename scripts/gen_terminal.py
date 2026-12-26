"""Generate assets/terminal.svg: a terminal that types a few commands, then idles.

Every character sits on a fixed monospace grid (explicit x per glyph), so the
animation lines up whatever monospace font the viewer's system falls back to.
Usage (from the repo root): python scripts/gen_terminal.py assets/terminal.svg
Edit SCRIPT below to change what the terminal types.
"""
import sys
from xml.sax.saxutils import escape

CW, FS, LH = 9.0, 15, 24          # char width, font size, line height
X0, Y0 = 24, 70                   # first glyph x, first baseline y
W, H = 680, 268
TYPE, PAUSE, OUT_GAP = 0.075, 0.45, 0.12

AMBER, GRAY, GREEN, LIGHT, WHITE, BLUE = "#FFB547", "#9ca3af", "#4ade80", "#d1d5db", "#f9fafb", "#60a5fa"
PROMPT = [("jeric@portfolio", AMBER), (":~$ ", GRAY)]
PROMPT_LEN = sum(len(t) for t, _ in PROMPT)

SCRIPT = [
    ("cmd", "whoami"),
    ("out", [("Jeric Ashley Rulete", WHITE)]),
    ("out", [("full-stack web developer · Cebu City, Philippines", LIGHT)]),
    ("cmd", "cat status.txt"),
    ("out", [("[ OK ] ", GREEN), ("open to front-end and full-stack developer roles", LIGHT)]),
    ("cmd", "ls -a"),
    ("out", [(".  ..  ", LIGHT), (".secrets/", BLUE), ("  projects/  experience.log  skills.txt  ", LIGHT), ("hire-me*", GREEN)]),
    ("prompt", None),
]


def tspans(segments, start_col):
    """One tspan per coloured segment; spaces are just gaps on the grid."""
    out, col = [], start_col
    for text, colour in segments:
        xs, chars = [], []
        for ch in text:
            if ch != " ":
                xs.append(f"{X0 + col * CW:g}")
                chars.append(ch)
            col += 1
        if chars:
            weight = ' font-weight="700"' if colour == WHITE else ""
            out.append(f'<tspan x="{" ".join(xs)}" fill="{colour}"{weight}>{escape("".join(chars))}</tspan>')
    return "".join(out)


def text_el(line, inner, delay):
    y = Y0 + line * LH
    return f'<text class="a" y="{y}" style="animation-delay:{delay:.2f}s">{inner}</text>'


els, cursor = [], [(0.0, 0, 0)]   # cursor keyframes: (time, col, line)
t = 0.5
for line, (kind, payload) in enumerate(SCRIPT):
    if kind in ("cmd", "prompt"):
        els.append(text_el(line, tspans(PROMPT, 0), t))
        cursor.append((t, PROMPT_LEN, line))
        if kind == "prompt":
            break
        t += 0.3
        for i, ch in enumerate(payload):
            if ch != " ":
                x = X0 + (PROMPT_LEN + i) * CW
                els.append(f'<text class="a" x="{x:g}" y="{Y0 + line * LH}" fill="{GREEN}" '
                           f'style="animation-delay:{t:.2f}s">{escape(ch)}</text>')
            t += TYPE
            cursor.append((t, PROMPT_LEN + i + 1, line))
        t += PAUSE
    else:
        els.append(text_el(line, tspans(payload, 0), t))
        cursor.append((t, 0, line + 1))
        t += OUT_GAP
T = t


def cur_pos(col, line):
    return f"translate({X0 + col * CW:g}px,{Y0 + line * LH - FS + 2}px)"


frames = []
for time, col, line in cursor:
    pct = min(100.0, time / T * 100)
    frames.append(f"{pct:.2f}%{{transform:{cur_pos(col, line)}}}")
final = cur_pos(cursor[-1][1], cursor[-1][2])

css = f"""
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono','Liberation Mono',monospace;font-size:{FS}px}}
.a{{opacity:0;animation:show .01s linear forwards}}
@keyframes show{{to{{opacity:1}}}}
.cur{{transform:{final};animation:move {T:.2f}s step-end forwards,blink 1.06s step-end {T:.2f}s infinite}}
@keyframes move{{{''.join(frames)}}}
@keyframes blink{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.a{{animation:none;opacity:1}}.cur{{animation:none}}}}
"""

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">jeric@portfolio terminal</title>
<desc id="d">A terminal types whoami: Jeric Ashley Rulete, full-stack web developer in Cebu City, Philippines. Then cat status.txt: open to front-end and full-stack developer roles. Then ls -a, which lists a .secrets folder.</desc>
<style>{css}</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10" fill="#030712" stroke="#1f2937" stroke-width="2"/>
<path d="M1 11a10 10 0 0 1 10-10h{W - 22}a10 10 0 0 1 10 10v25H1z" fill="#111827"/>
<circle cx="22" cy="19" r="6" fill="#ff5f56"/><circle cx="42" cy="19" r="6" fill="#ffbd2e"/><circle cx="62" cy="19" r="6" fill="#27c93f"/>
<text x="{W / 2:g}" y="24" fill="{GRAY}" text-anchor="middle" style="font-size:13px">jeric@portfolio: ~</text>
{chr(10).join(els)}
<rect class="cur" x="0" y="0" width="{CW:g}" height="{FS + 3}" fill="{GREEN}" fill-opacity=".85"/>
</svg>
"""

with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
    f.write(svg)
print(f"wrote {sys.argv[1]}: {len(svg)} bytes, plays for {T:.1f}s")
