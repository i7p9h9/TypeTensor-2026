"""Write docs/case.html (CASE=sunk or slim: docs/case-sunk.html, docs/case-slim.html), a page to turn the case around in a browser. It needs no network and no libraries: python case/viewer.py"""
import base64, struct
from render import *
GROUPS = {"cover": "Cover", "caps": "Keycaps", "switches": "Switches", "plate": "Plate", "board": "Board", "tray": "Tray"}
LIFT = {"cover": 2.6, "caps": 2, "switches": 1.4, "plate": 1.4, "screws": 1.4, "tray": 0, "magnets": 0}     # everything else moves with the board
PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>TypeTensor-2026: draft case</title><style>
html, body { margin: 0; height: 100%; overflow: hidden; font: 15px/1.4 Arial, Helvetica, sans-serif; color: #1d2f38; background: #f3f6f7 }
canvas { position: absolute; inset: 0; width: 100%; height: 100%; touch-action: none; cursor: grab } canvas:active { cursor: grabbing }
form { position: absolute; left: 12px; top: 12px; max-width: calc(100% - 48px); padding: 10px 14px; background: #fffffff0; border: 1px solid #c9d5d9; border-radius: 8px; display: flex; flex-wrap: wrap; gap: 6px 16px; align-items: center }
h1 { font-size: 16px; margin: 0; flex-basis: 100% } label { display: flex; gap: 6px; align-items: center; min-height: 28px } button { font: inherit; padding: 4px 10px; border: 1px solid #7d959b; border-radius: 6px; background: #fff; color: inherit; cursor: pointer }
p { position: absolute; left: 14px; bottom: 8px; margin: 0; color: #52666d; font-size: 13px }
</style></head><body><canvas aria-label="3D model of the case"></canvas>
<form onsubmit="return false"><h1>TypeTensor-2026: draft case</h1><span id="show" style="display:contents"></span>
<label>Take apart <input type="range" id="lift" min="0" max="30" step=".5" value="0"></label><label>Halves apart <input type="range" id="gap" min="0" max="60" step="1" value="14"></label>
<span><button data-v="-.35,.95">Front</button> <button data-v="0,1.5707">Top</button> <button data-v="2.75,.6">Rear</button> <button data-v="-.35,-.7">Below</button></span></form>
<p>Drag to turn, wheel or pinch to zoom, right button or Shift to move. Keycaps and electronics are plain blocks.</p>
<script>
const DATA = JSON_HERE, GROUPS = GROUPS_HERE;
const c = document.querySelector("canvas"), gl = c.getContext("webgl2", {antialias: true}), $ = i => document.getElementById(i), P = document.querySelector("p");
if (!gl) P.textContent = "This browser has no WebGL 2, so the model cannot be shown.";
else {
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw gl.getShaderInfoLog(o); return o }, pr = gl.createProgram();
  gl.attachShader(pr, sh(gl.VERTEX_SHADER, `#version 300 es
in vec3 p; uniform vec3 o, r, u, f, q; uniform vec2 s; out vec3 v; void main() { vec3 w = p*.01 + o - q; v = vec3(dot(w, r), dot(w, u), dot(w, f)); gl_Position = vec4(v.xy*s, -v.z*.001, 1.); }`));
  gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, `#version 300 es
precision highp float; in vec3 v; uniform vec3 k; out vec4 c; void main() { vec3 n = normalize(cross(dFdx(v), dFdy(v))); float d = max(dot(n, normalize(vec3(-.35, .55, .8))), 0.); c = vec4(k*(.48 + .47*d) + .03, 1.); }`));
  gl.linkProgram(pr); gl.useProgram(pr); const U = n => gl.getUniformLocation(pr, n), L = Object.fromEntries([..."orufqsk"].map(n => [n, U(n)])), raw = s => Uint8Array.from(atob(s), x => x.charCodeAt(0));
  for (const m of DATA) {
    m.a = gl.createVertexArray(); gl.bindVertexArray(m.a); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, raw(m.v), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, "p"); gl.vertexAttribPointer(gl.getAttribLocation(pr, "p"), 3, gl.SHORT, false, 0, 0);
    const i = raw(m.i); m.n = i.length/4; gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, i, gl.STATIC_DRAW)
  }
  for (const g in GROUPS) $("show").insertAdjacentHTML("beforeend", `<label><input type="checkbox" id="g-${g}" checked>${GROUPS[g]}</label>`);
  let yaw = -.35, tilt = .95, zoom = 1, q = [9, -46, 8], busy = false; const pts = new Map();
  const axes = () => { const a = Math.sin(yaw), b = Math.cos(yaw), s = Math.sin(tilt), t = Math.cos(tilt); return {r: [b, a, 0], u: [-a*s, b*s, t], f: [a*t, -b*t, s]} };
  const scale = () => { const w = c.clientWidth, h = c.clientHeight; return zoom*Math.min(w/410, h/250) };
  function draw() {
    busy = false; const d = devicePixelRatio || 1, w = c.clientWidth, h = c.clientHeight; c.width = w*d; c.height = h*d; gl.viewport(0, 0, c.width, c.height); gl.clearColor(.953, .965, .969, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST);
    const x = axes(), k = scale(), lift = +$("lift").value, gap = +$("gap").value/2; for (const n of "ruf") gl.uniform3fv(L[n], x[n]); gl.uniform3f(L.q, q[0], q[1], q[2] + lift*1.2); gl.uniform2f(L.s, 2*k/w, 2*k/h);
    for (const m of DATA) if ($("g-" + m.g).checked) { gl.uniform3f(L.o, m.s*gap, 0, m.l*lift); gl.uniform3fv(L.k, m.c); gl.bindVertexArray(m.a); gl.drawElements(gl.TRIANGLES, m.n, gl.UNSIGNED_INT, 0) }
  }
  const redraw = () => { if (!busy) { busy = true; requestAnimationFrame(draw) } };
  const move = (dx, dy) => { const x = axes(), k = scale(); q = q.map((v, i) => v - (x.r[i]*dx - x.u[i]*dy)/k) };
  const spread = () => { const [a, b] = [...pts.values()]; return Math.hypot(a[0] - b[0], a[1] - b[1]) };
  c.onpointerdown = e => { c.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]) };
  c.onpointermove = e => {
    const o = pts.get(e.pointerId); if (!o) return; const dx = e.clientX - o[0], dy = e.clientY - o[1], two = pts.size == 2, was = two && spread(); pts.set(e.pointerId, [e.clientX, e.clientY]);
    if (two) { zoom = Math.min(20, Math.max(.4, zoom*spread()/was)); move(dx/2, dy/2) } else if (e.buttons & 2 || e.shiftKey) move(dx, dy); else { yaw -= dx*.008; tilt = Math.min(1.5707, Math.max(-1.5707, tilt + dy*.008)) } redraw() };
  c.onpointerup = c.onpointercancel = e => pts.delete(e.pointerId); c.oncontextmenu = e => e.preventDefault();
  c.addEventListener("wheel", e => { e.preventDefault(); zoom = Math.min(20, Math.max(.4, zoom*Math.exp(-e.deltaY*.0015))); redraw() }, {passive: false});
  document.querySelectorAll("button").forEach(b => b.onclick = () => { [yaw, tilt] = b.dataset.v.split(",").map(Number); zoom = 1; q = [9, -46, 8]; redraw() });
  document.querySelector("form").oninput = redraw; addEventListener("resize", redraw); draw()
}
</script></body></html>
"""
def main():
    data = []; b64 = lambda f, v: base64.b64encode(struct.pack("<%d%s" % (len(v), f), *v)).decode()
    for half in HALVES:
        c = Case(half); parts = {"tray": c.tray(), "cover": c.cover(), **c.ghosts()}
        for k, s in parts.items():
            vs, ts = place(s, half).tessellate(.05, .3); assert max(abs(x) for v in vs for x in v) < 327
            data.append({"g": k if k in GROUPS else "tray" if k == "magnets" else "plate" if k == "screws" else "board", "s": -1 if half.left else 1, "l": LIFT.get(k, 1), "c": [round(int(COLOR[k][i:i + 2], 16)/255, 3) for i in (1, 3, 5)],
                         "v": b64("h", [round(x*100) for v in vs for x in v]), "i": b64("I", [i for t in ts for i in t])})
    path = os.path.join(HERE, "..", "docs", "case.html" if CASE == "flush" else "case-%s.html" % CASE); open(path, "w", encoding="utf-8").write(PAGE.replace("draft case", "draft case" + {"sunk": " for PCB v0.16", "slim": " for PCB v0.19"}.get(CASE, "")).replace("JSON_HERE", json.dumps(data)).replace("GROUPS_HERE", json.dumps(GROUPS))); print("%s, %d kB" % (os.path.basename(path), os.path.getsize(path)//1000))
if __name__ == "__main__": main()
