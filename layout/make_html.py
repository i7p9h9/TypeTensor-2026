"""Draw layout-kle.json as docs/layout.html and docs/img/layout.svg, and variants/*.json as layout/variants.html: python3 layout/make_html.py

On screen both halves are side by side; printed at 100 % each half takes its own A4 page at 1:1 (19 mm pitch).
"""
import glob, html, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); PITCH, HALF = 19, 8
HOME = set("ASDFJKL:")
def keys(path):
    """Yield side, x, y, w, h, label, suggested; x counts from the left edge of the half."""
    for y, row in enumerate(json.load(open(path, encoding="utf-8"))[1:]):
        x, w, h, g = 0, 1, 1, False
        for k in row:
            if isinstance(k, dict): x += k.get("x", 0); w, h, g = k.get("w", 1), k.get("h", 1), k.get("g", False); continue
            side = int(x >= HALF); yield side, x - side*(HALF + 2), y, w, h, k, g
            x += w; w, h, g = 1, 1, False
def draw(path, old=None):
    """Both halves; keys that are not in `old` are marked. Returns the html and the key counts (1u, 2u) of each half."""
    halves, count, width = ["", ""], [[0, 0], [0, 0]], [HALF, HALF]; known = {k[:6] for k in keys(old)} if old else None
    for side, x, y, w, h, k, g in keys(path):
        up, _, low = k.partition("\n")
        cls = "key" + (" fn" if len(up) > 1 else "") + (" home" if up in HOME and len(up) == 1 else "") + (" bump" if up in ("F", "J") else "")
        if known is not None and (side, x, y, w, h, k) not in known: cls += " idea" if g else " new"
        text = "<small>%s</small><b>%s</b>" % (html.escape(up), html.escape(low)) if low else "<b>%s</b>" % html.escape(up)
        # MBK caps: 17.5 x 16.5 mm for 1u, the rest of the pitch is the gap
        halves[side] += '<div class="%s" style="--x:%g;--y:%g;--w:%g;--h:%g">%s</div>\n' % (cls, x*PITCH + .75, y*PITCH + 1.25, w*PITCH - 1.5, h*PITCH - 2.5, text)
        count[side][w*h > 1] += 1; width[side] = max(width[side], x + w)
    section = lambda name, i: '<section><h2>%s <span>%d keys</span></h2>\n<div class="half" style="--cols:%d">\n%s</div></section>\n' % (name, sum(count[i]), width[i], halves[i])
    return "<main>\n" + section("Left half", 0) + section("Right half", 1) + "</main>\n", count
page = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>TypeTensor-2026: key layout</title>
<style>
:root { --u: min(.285vw, 5px); --ink: #1d2f38; --line: #7d959b; --teal: #1f6e67 }
* { box-sizing: border-box }
body { margin: 0; padding: 28px 2vw; background: #fff; color: var(--ink); font-family: Arial, Helvetica, sans-serif }
h1 { margin: 0 0 6px; font-size: 26px } p { margin: 0 0 26px; color: #52666d }
main { display: flex; justify-content: center; gap: calc(var(--u)*9) }
h2 { margin: 0 0 10px; font-size: 16px; color: var(--teal) } h2 span { color: #52666d; font-weight: normal }
.half { position: relative; width: calc(var(--u)*var(--cols)*19); height: calc(var(--u)*114) }
.key { position: absolute; left: calc(var(--u)*var(--x)); top: calc(var(--u)*var(--y)); width: calc(var(--u)*var(--w)); height: calc(var(--u)*var(--h));
  display: flex; flex-direction: column; align-items: center; justify-content: center; border: 1px solid var(--line); border-radius: calc(var(--u)*1.8); background: #fff }
.key b { font-size: calc(var(--u)*5) } .key small { font-size: calc(var(--u)*3.4); color: #52666d }
.fn { background: #f0f2f4 } .fn b { font-size: calc(var(--u)*3.6); font-weight: normal }
.home { background: #ebf5f3 } .bump { background: #cdeae5; border-color: var(--teal) }
.new { background: #ffe3b3; border-color: #b36b00 } .idea { background: #fff6e4; border: 2px dashed #b36b00 }
.variant { margin: 0 0 56px } .variant h1 { font-size: 21px } .variant p { max-width: 900px; margin-bottom: 16px }
.bump::after { content: ""; position: absolute; bottom: 13%; width: 24%; border-bottom: 2px solid var(--teal) }
@media (max-width: 760px) { :root { --u: .55vw } main { flex-direction: column; align-items: center; gap: 28px } }
@media print {
  @page { size: A4 landscape; margin: 12mm } :root { --u: 1mm } body { padding: 0 } h1, p { display: none } main { display: block }
  section { break-inside: avoid } section + section { break-before: page } .key { print-color-adjust: exact; -webkit-print-color-adjust: exact }
}
</style></head><body>
BODY</body></html>
"""
def save(name, body): open(os.path.join(HERE, name), "w", encoding="utf-8").write(page.replace("BODY", body))
MAIN = os.path.join(HERE, "layout-kle.json"); body, count = draw(MAIN)
save("../docs/layout.html", "<h1>TypeTensor-2026</h1><p>%d keys, 19 × 19 mm pitch. Printed on A4 at 100%%, each half comes out full size on its own sheet.</p>\n" % sum(map(sum, count)) + body)
NOTES = {
    "1": "The starting point: 8 columns on each half. The wide Alt on the left half is in all variants.",
    "2": "One tall Shift on the right half in place of \\ and Shift. There is no separate \\ | key any more; it has to move to the Fn layer.",
    "3a": "Nine columns on the right half. The tall Shift is in the new column, one row higher. Ctrl takes the old place of the up arrow, so Home ends up left of ←.",
    "3b": "<b>Chosen for the board.</b> The same, but Home and End are on both sides of the up arrow, and Ctrl moved to the bottom row.",
}
body = "<h1>Layout variants</h1><p>Orange marks what differs from variant 1; dashed keys are suggestions for the free places.</p>\n"
for path in sorted(glob.glob(os.path.join(HERE, "variants", "*.json"))):
    v = os.path.basename(path)[:-5]; part, count = draw(path, os.path.join(HERE, "variants", "1.json")); one, two = (sum(c[i] for c in count) for i in (0, 1))
    body += '<div class="variant"><h1>%s</h1><p>%s %d keys, %d of them 2u.</p>\n%s</div>\n' % (json.load(open(path, encoding="utf-8"))[0]["name"], NOTES.get(v, ""), one + two, two, part); print(v, count, one, two)
save("variants.html", body)

def picture(path, gap=8, pad=7):
    """Both halves side by side as they sit on the desk, for the README. Dimensions in mm, from hardware/scripts/halves/model.py."""
    W, H, STRIP = (160.05, 179.05), 136, 22; left = (pad, pad + W[0] + gap); total = left[1] + W[1] + pad; bottom = pad + H + 15
    out = []; add = out.append
    def rect(x, y, w, h, r, fill, line="none", extra=""): add('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="%g" fill="%s" stroke="%s" stroke-width=".35"%s/>' % (x, y, w, h, r, fill, line, extra))
    def text(s, x, y, size, color="#1d2f38", weight="normal", anchor="middle"): add('<text x="%.2f" y="%.2f" font-size="%g" fill="%s" font-weight="%s" text-anchor="%s">%s</text>' % (x, y + size*.36, size, color, weight, anchor, html.escape(s)))
    rect(0, 0, total, bottom, 5, "#ffffff")
    for side in (0, 1):
        x0 = left[side]; rect(x0, pad, W[side], H, 4, "#dfe6e8", "#7d959b")
        # electronics strip behind the keys: controller at the outer edge, battery next to it
        for name, a, z in (("controller", .5, 34), ("battery", 41.2 if side == 0 else 60.2, 134.8 if side == 0 else 153.8)):
            x = x0 + (a if side == 0 else W[1] - z); rect(x, pad + 2, z - a, 18, 1.5, "none", "#9fb0b5", ' stroke-dasharray="1.4 1"'); text(name, x + (z - a)/2, pad + 11, 4, "#6c8188")
        inner = x0 + W[0] if side == 0 else x0
        for y in (-9, 14, 62, 100): rect(inner - 3.4 if side == 0 else inner + .4, pad + STRIP + y - 5, 3, 10, .8, "#d9772b")   # MAGNET_Y in case/params.py
        for i in range(6): add('<circle cx="%.2f" cy="%.2f" r=".85" fill="#b8901f"/>' % (inner + (-2.67 if side == 0 else 2.67), pad + STRIP + 31.72 + 2.54*i))
    for side, x, y, w, h, k, _ in keys(path):
        up, _, low = k.partition("\n"); wide = len(up) > 1; home = up in HOME and not wide
        kx, ky, kw, kh = left[side] + (2.2, 5.85)[side] + x*PITCH + .75, pad + STRIP + y*PITCH + 1.25, w*PITCH - 1.5, h*PITCH - 2.5
        rect(kx, ky, kw, kh, 1.8, "#cdeae5" if up in ("F", "J") else "#ebf5f3" if home else "#f0f2f4" if wide else "#ffffff", "#7d959b"); cx, cy = kx + kw/2, ky + kh/2
        if low: text(up, cx, cy - 3.6, 4, "#52666d"); text(low, cx, cy + 2.6, 5.4, weight="bold")
        else: text(up, cx, cy, 4.3 if wide else 5.8, weight="normal" if wide else "bold")
    y = pad + H + 7.5; mid = left[1] - gap/2
    rect(mid - 58, y - 2, 6, 4, .8, "#d9772b"); text("magnets (planned)", mid - 50, y, 4.6, "#52666d", anchor="start")
    for i in range(3): add('<circle cx="%.2f" cy="%.2f" r="1" fill="#b8901f"/>' % (mid + 8 + 2.6*i, y))
    text("6-pin port", mid + 17, y, 4.6, "#52666d", anchor="start")
    open(os.path.join(HERE, "..", "docs", "img", "layout.svg"), "w", encoding="utf-8").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %.2f %.2f" width="%d" font-family="Arial, Helvetica, sans-serif">\n<title>TypeTensor-2026 key layout, both halves joined</title>\n%s\n</svg>\n' % (total, bottom, 1400, "\n".join(out)))
picture(MAIN)
