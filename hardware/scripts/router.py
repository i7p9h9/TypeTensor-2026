"""Two-layer grid router with exact-geometry clean-up.

A path is found on a grid (turns, layer changes and tight gaps cost extra), then straightened: any part that
can be replaced by a plain straight or 45-degree connection without losing clearance is replaced. After every
net is routed, each one is ripped up and routed again among the others, which removes detours left by the order.
Ground is not routed: both layers are poured and joined by the few vias that `stitch` finds necessary.
"""
import ctypes, math, os, random, subprocess

G = .254                                  # 1/10 of the header pitch: tracks fit exactly between header pads
TRACK, CLEAR, VIA, DRILL = .35, .2, .7, .3
WIDE_SIGNAL, WIDE_POWER = .5, .8
WANT = .75                                # half width + spare room beyond CLEAR a track tries to keep
TURN, VIA_COST = 5, 70                    # in grid steps
F, B = 0, 1
FREE, BLOCK = 0, -1

HERE = os.path.dirname(os.path.abspath(__file__)); BUILD = os.path.join(os.path.dirname(HERE), "build")
def load():
    """Compile router.c with the system C compiler when it has changed."""
    src, lib = os.path.join(HERE, "router.c"), os.path.join(BUILD, "router.so"); os.makedirs(BUILD, exist_ok=True)
    if not os.path.exists(lib) or os.path.getmtime(lib) < os.path.getmtime(src):
        subprocess.check_call([os.environ.get("CC", "cc"), "-O2", "-shared", "-fPIC", "-o", lib, src, "-lm"])
    c = ctypes.CDLL(lib); d, i, p = ctypes.c_double, ctypes.c_int, ctypes.c_void_p
    c.mark.argtypes = [p, i, i, d, d, d, d, d, d, i]; c.mark.restype = None
    c.search.argtypes = [i, p, p, p, p, i, i, p, i, p, p, p, ctypes.c_float, ctypes.c_float, p]
    return c

def d_pt(p, a, z):
    dx, dy = z[0]-a[0], z[1]-a[1]; ll = dx*dx + dy*dy
    k = max(0, min(1, ((p[0]-a[0])*dx + (p[1]-a[1])*dy) / ll)) if ll else 0
    return math.hypot(p[0]-a[0]-k*dx, p[1]-a[1]-k*dy)
def d_seg(a, z, c, e):
    side = lambda p, q, r: (q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])
    if side(a, z, c)*side(a, z, e) < 0 and side(c, e, a)*side(c, e, z) < 0: return 0
    return min(d_pt(a, c, e), d_pt(z, c, e), d_pt(c, a, z), d_pt(e, a, z))
def d_box(a, z, b):
    x0, y0, x1, y1 = b
    if any(x0 <= p[0] <= x1 and y0 <= p[1] <= y1 for p in (a, z)): return 0
    q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return min(d_seg(a, z, q[i], q[i-1]) for i in range(4))

def net_order(code, terms, seed):
    """Short local nets first, then power and buses, then the matrix; shuffled inside each group."""
    rnd = random.Random(seed); rank = lambda n: 0 if n[0] == "U" or n.startswith(("Net-(", "TALL")) else 2 if n[:3] in ("ROW", "COL") else 1
    return [code[n] for n in sorted((n for n in sorted(code) if n != "GND" and len(terms.get(code[n], [])) > 1), key=lambda n: (rank(n), rnd.random()))]

class Router:
    def __init__(self, w, h, pads, cuts, keep, power=(), fixed=None):
        """pads: (net or -1, x, y, hx, hy, round, layers, smd, clearance); cuts, keep: boxes x0, y0, x1, y1."""
        self.w, self.h, self.pads, self.cuts, self.keep, self.power, self.fixed = w, h, pads, cuts, keep, power, fixed or {}
        self.nx, self.ny = int(w/G) + 1, int(h/G) + 1; self.n = self.nx * self.ny
        self.segs, self.vias, self.terms = {}, {}, {}      # per net: [layer, a, z, half width], (x, y)
        for p in pads:
            if p[0] > 0: self.terms.setdefault(p[0], []).append(p)
        self.c = load(); self.base = None; self.reset()
    # --- grid ---------------------------------------------------------------------------
    def mark(self, arr, l, x, y, hx, hy, rad, net):
        self.c.mark(ctypes.addressof(arr) + 4*l*self.n, self.nx, self.ny, G, x, y, hx, hy, rad, net)
    def claim(self, layers, x, y, hx, hy, rad, net, clear=CLEAR):
        """rad: rounding radius of the copper itself."""
        for l in layers:
            self.mark(self.own, l, x, y, hx, hy, rad + TRACK/2 + clear + .02, net)
            self.mark(self.near, l, x, y, hx, hy, rad + clear + .45, net)
            self.mark(self.far, l, x, y, hx, hy, rad + clear + WANT + .1, net)
        self.mark(self.ownv, 0, x, y, hx, hy, rad + VIA/2 + clear + .02, net)
    def claim_seg(self, s, net):
        l, a, z, hw = s; dx, dy = z[0]-a[0], z[1]-a[1]
        if abs(dx) < 1e-6 or abs(dy) < 1e-6:
            self.claim((l,), (a[0]+z[0])/2, (a[1]+z[1])/2, abs(dx)/2, abs(dy)/2, hw, net)
        else:
            k = max(1, math.ceil(math.hypot(dx, dy) / G))
            for i in range(k + 1): self.claim((l,), a[0]+dx*i/k, a[1]+dy*i/k, 0, 0, hw, net)
    def reset(self):
        if self.base is None:
            self.own, self.near, self.far = ((ctypes.c_int * (2*self.n))() for _ in range(3)); self.ownv = (ctypes.c_int * self.n)()
            for net, x, y, hx, hy, rnd, layers, smd, cl in self.pads:
                r = min(hx, hy) if rnd else 0
                self.claim(layers, x, y, hx-r, hy-r, r, net, cl)
                if smd: self.mark(self.ownv, 0, x, y, hx, hy, VIA/2 + CLEAR, BLOCK)
            for x0, y0, x1, y1 in self.cuts: self.claim((F, B), (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2, 0, BLOCK, .35)
            for x0, y0, x1, y1 in self.keep: self.claim((F, B), (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2, 0, BLOCK, .05)
            for j in range(self.ny):
                for i in range(self.nx):
                    d = min(i*G, j*G, self.w - i*G, self.h - j*G); q = j*self.nx + i
                    if d < .35 + TRACK/2: self.own[q] = self.own[self.n + q] = BLOCK
                    if d < .35 + VIA/2: self.ownv[q] = BLOCK
            self.base = [type(a).from_buffer_copy(a) for a in (self.own, self.near, self.far, self.ownv)]
        self.own, self.near, self.far, self.ownv = (type(a).from_buffer_copy(a) for a in self.base)
        for net in self.segs:
            for s in self.segs[net]: self.claim_seg(s, net)
            for v in self.vias[net]: self.claim((F, B), *v, 0, 0, VIA/2, net)
    # --- exact clearance ------------------------------------------------------------------
    def around(self, net, layer, box, m=2):
        """Obstacles near a box, so that many candidate segments can be tested quickly."""
        x0, y0, x1, y1 = box[0]-m, box[1]-m, box[2]+m, box[3]+m; res = []
        for n, x, y, hx, hy, rnd, layers, _, cl in self.pads:
            if n == net or layer not in layers or x+hx < x0 or x-hx > x1 or y+hy < y0 or y-hy > y1: continue
            r = min(hx, hy) if rnd else 0
            res.append(((x-hx+r, y-hy+r, x+hx-r, y+hy-r), None, r + cl))
        for b, c in [(b, .35) for b in self.cuts] + [(b, .05) for b in self.keep]:
            if b[2] >= x0 and b[0] <= x1 and b[3] >= y0 and b[1] <= y1: res.append((b, None, c))
        for n in self.segs:
            if n == net: continue
            for l, a, z, hw in self.segs[n]:
                if l == layer and max(a[0], z[0]) >= x0 and min(a[0], z[0]) <= x1 and max(a[1], z[1]) >= y0 and min(a[1], z[1]) <= y1: res.append((None, (a, z), hw + CLEAR))
            for v in self.vias[n]:
                if x0 <= v[0] <= x1 and y0 <= v[1] <= y1: res.append((None, (v, v), VIA/2 + CLEAR))
        return res
    def room(self, a, z, obst):
        """Largest half width that keeps every clearance."""
        r = min(min(p[0], p[1], self.w - p[0], self.h - p[1]) for p in (a, z)) - .35
        for box, seg, c in obst:
            r = min(r, (d_box(a, z, box) if box else d_seg(a, z, *seg)) - c)
            if r < TRACK/2 - .01: return r
        return r
    # --- search -----------------------------------------------------------------------------
    def search(self, net, src, dst, tht):
        nx, N = self.nx, self.n; xs = [q % N % nx for q in dst]; ys = [q % N // nx for q in dst]
        to, th = bytearray(2*N), bytearray(N)
        for q in dst: to[q] = 1
        for q in tht: th[q] = 1
        out = (ctypes.c_int * (4*N))()
        k = self.c.search(net, self.own, self.near, self.far, self.ownv, nx, self.ny, (ctypes.c_int * len(src))(*src), len(src), bytes(to), bytes(th),
                          (ctypes.c_int * 4)(min(xs), max(xs), min(ys), max(ys)), TURN, VIA_COST, out)
        return out[:k][::-1]
    # --- clean-up ---------------------------------------------------------------------------
    @staticmethod
    def links(a, z):
        """Straight or 45-degree connections between two points."""
        dx, dy = z[0]-a[0], z[1]-a[1]; k = min(abs(dx), abs(dy))
        if k < .03 or abs(abs(dx) - abs(dy)) < .03: return [[a, z]]
        sx, sy = math.copysign(1, dx), math.copysign(1, dy)
        ux, uy = (sx, 0) if abs(dx) > abs(dy) else (0, sy); rest = abs(abs(dx) - abs(dy))
        at = lambda s, d: (a[0] + ux*s + sx*d, a[1] + uy*s + sy*d)
        return [[a, at(0, k), z], [a, at(rest, 0), z], [a, at(rest/2, 0), at(rest/2, k), z], [a, at(0, k/2), at(rest, k/2), z]]
    def straighten(self, pts, net, layer):
        box = min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)
        obst = self.around(net, layer, box); memo = {}
        def room(a, z):
            if (a, z) not in memo: memo[a, z] = self.room(a, z, obst)
            return memo[a, z]
        ln = lambda p: sum(math.dist(a, z) for a, z in zip(p, p[1:]))
        def bad(p):
            """Length, bends and tight stretches of a polyline."""
            c = ln(p) + 2*(len(p) - 2)
            for a, b, z in zip(p, p[1:], p[2:]):
                u, v = (b[0]-a[0], b[1]-a[1]), (z[0]-b[0], z[1]-b[1]); m = math.hypot(*u)*math.hypot(*v)
                if m and (u[0]*v[0] + u[1]*v[1])/m < .1: c += 2       # right angle or sharper
            for a, z in zip(p, p[1:]):
                r = room(a, z)
                if r < TRACK/2 - .001: return 1e9
                c += 1.5*max(0, WANT - r)*(1 + math.dist(a, z)/2)
            return c
        for _ in range(8):
            best = None
            for i in range(len(pts) - 1):
                for j in range(i + 1, len(pts)):
                    old = bad(pts[max(0, i-1):j+2])
                    for new in self.links(pts[i], pts[j]):
                        if len(new) - 1 > j - i + 1: continue
                        gain = old - bad(pts[max(0, i-1):i] + new + pts[j+1:j+2])
                        if gain > .02 and (not best or gain > best[0]): best = gain, i, j, new
            if not best: break
            _, i, j, new = best; pts = pts[:i] + new + pts[j+1:]
        return pts, room
    # --- nets -------------------------------------------------------------------------------
    def rip(self, net): self.segs[net] = [list(s) for s in self.fixed.get(net, [])]; self.vias[net] = []
    def grow(self, s, net, tree, exact):
        """Any point of a track can take the next branch."""
        l, a, z, _ = s; k = max(1, round(math.dist(a, z)/G))
        for i in range(k + 1):
            q = (a[0] + (z[0]-a[0])*i/k, a[1] + (z[1]-a[1])*i/k); c = l*self.n + round(q[1]/G)*self.nx + round(q[0]/G)
            if self.own[c] == net: tree.add(c); exact.setdefault(c, q)
    def route(self, net):
        """Join all pads of a net. Returns the number of pads left out."""
        N, nx = self.n, self.nx; cell = lambda x, y: round(y/G)*nx + round(x/G)
        self.rip(net); pts = list(self.terms[net]); exact, tree = {}, set()
        tht = {cell(p[1], p[2]) for p in pts if len(p[6]) == 2}
        for p in pts:
            for l in p[6]: exact[l*N + cell(p[1], p[2])] = (p[1], p[2])
        # Start from the pad nearest to the middle of the net.
        if self.segs[net]:                                      # tracks laid out beforehand
            for s in self.segs[net]:
                self.claim_seg(s, net); self.grow(s, net, tree, exact)
            touched = lambda p: any(l in p[6] and d_box(a, z, (p[1]-p[3]*.5, p[2]-p[4]*.5, p[1]+p[3]*.5, p[2]+p[4]*.5)) < .01 for l, a, z, _ in self.segs[net])
            for p in [p for p in pts if touched(p)]: pts.remove(p); tree |= {l*N + cell(p[1], p[2]) for l in p[6]}
        else: first = pts.pop(0); tree |= {l*N + cell(first[1], first[2]) for l in first[6]}
        while pts:
            goal = {l*N + cell(p[1], p[2]): p for p in pts for l in p[6]}
            path = self.search(net, tree, goal, tht)
            if not path: return len(pts)
            pts.remove(goal[path[-1]])
            runs, cur = [], [path[0]]
            for a, b in zip(path, path[1:]):
                if a // N != b // N:
                    runs.append(cur); cur = [b]
                    if a % N not in tht:
                        v = (a % N % nx * G, a % N // nx * G); self.vias[net].append(v); self.claim((F, B), *v, 0, 0, VIA/2, net)
                else: cur.append(b)
            runs.append(cur)
            for run in runs:
                l = run[0] // N; p = [(q % N % nx * G, q % N // nx * G) for q in run]
                for k in (0, -1): p[k] = exact.get(run[k], p[k])
                if len(p) < 2: continue
                p = p[:1] + [b for a, b, z in zip(p, p[1:], p[2:]) if abs((b[0]-a[0])*(z[1]-b[1]) - (b[1]-a[1])*(z[0]-b[0])) > 1e-6] + p[-1:]
                p, room = self.straighten(p, net, l)
                hw = min(room(a, z) for a, z in zip(p, p[1:]))
                hw = min(hw - .003, (WIDE_POWER if net in self.power else WIDE_SIGNAL)/2)
                for a, z in zip(p, p[1:]):
                    if math.dist(a, z) < 1e-6: continue
                    s = [l, a, z, math.floor(hw*40 + 1e-6)/40]; self.segs[net].append(s); self.claim_seg(s, net)
                    self.grow(s, net, tree, exact)
            tree |= {l*N + cell(p[1], p[2]) for p in self.terms[net] if p not in pts for l in p[6]}
        return 0
    def cost(self, net): return sum(math.dist(a, z) for _, a, z, _ in self.segs[net]) + 15*len(self.vias[net]) + 1*len(self.segs[net])
    def run(self, order, tries=25, passes=2, log=print):
        for attempt in range(tries):
            self.segs, self.vias = {}, {}
            for n in set(order) | set(self.fixed): self.rip(n)
            self.reset(); failed = [n for n in order if self.route(n)]
            log("attempt %d: %d nets failed" % (attempt, len(failed)))
            if not failed: break
            order = failed + [n for n in order if n not in failed]
        else: return failed
        for k in range(passes):
            for net in sorted(order, key=self.cost, reverse=True):
                old = self.segs[net], self.vias[net], self.cost(net)
                self.rip(net); self.reset()
                if self.route(net) or self.cost(net) > old[2] - .01: self.segs[net], self.vias[net] = old[:2]
            log("pass %d: %.0f mm, %d vias" % (k + 1, sum(math.dist(a, z) for n in order for _, a, z, _ in self.segs[n]), sum(len(self.vias[n]) for n in order)))
        for net in order: self.prune(net)
        self.reset(); return []
    def prune(self, net):
        """Drop stubs that lead nowhere."""
        while True:
            for s in self.segs[net]:
                if s in self.fixed.get(net, []): continue
                loose = lambda e: not (any(o is not s and o[0] == s[0] and d_pt(e, o[1], o[2]) < .02 for o in self.segs[net]) or any(math.dist(e, v) < .02 for v in self.vias[net])
                                       or any(s[0] in p[6] and abs(e[0]-p[1]) <= p[3] and abs(e[1]-p[2]) <= p[4] for p in self.terms[net]))
                if loose(s[1]) or loose(s[2]): self.segs[net].remove(s); break
            else: return
    # --- ground -----------------------------------------------------------------------------
    def stitch(self, gnd, smallest=2.0):
        """Fewest vias that tie every poured area larger than `smallest` mm2 to the rest."""
        N, nx = self.n, self.nx; comp = [[-1]*N, [-1]*N]; size = []
        for l in (F, B):
            o = self.own[l*N:(l+1)*N]
            for s in range(N):
                if comp[l][s] >= 0 or o[s] not in (FREE, gnd): continue
                k = len(size); size.append(0); comp[l][s] = k; st = [s]
                while st:
                    q = st.pop(); size[k] += 1; i = q % nx
                    for t in ([q-1] if i else []) + ([q+1] if i < nx-1 else []) + [q-nx, q+nx]:
                        if 0 <= t < N and comp[l][t] < 0 and o[t] in (FREE, gnd): comp[l][t] = k; st.append(t)
        up = list(range(len(size)))
        def find(a):
            while up[a] != a: a = up[a]
            return a
        def join(q):
            a, b = comp[F][q], comp[B][q]
            if a >= 0 and b >= 0: up[find(a)] = find(b)
        for p in self.terms[gnd]:
            if len(p[6]) == 2: join(round(p[2]/G)*nx + round(p[1]/G))
        self.rip(gnd); left = {k for k in range(len(size)) if size[k]*G*G >= smallest}
        cand = {}
        for q in range(N):
            a, b = comp[F][q], comp[B][q]
            if a >= 0 and b >= 0 and self.ownv[q] in (FREE, gnd): cand.setdefault((a, b), []).append(q)
        # Spanning tree over the poured areas, then drop branches that serve only tiny ones.
        tree = []
        for a, b in sorted(cand, key=lambda k: -min(size[k[0]], size[k[1]])):
            if find(a) != find(b): tree.append((a, b)); up[find(a)] = find(b)
        main = find(max(range(len(size)), key=size.__getitem__)); tree = [e for e in tree if find(e[0]) == main]
        fixed = {c for p in self.terms[gnd] if len(p[6]) == 2 for c in (comp[F][round(p[2]/G)*nx + round(p[1]/G)], comp[B][round(p[2]/G)*nx + round(p[1]/G)])}
        while True:
            deg = {}
            for e in tree:
                for c in e: deg[c] = deg.get(c, 0) + 1
            keep = [e for e in tree if not any(deg[c] == 1 and c not in left and c not in fixed for c in e)]
            if len(keep) == len(tree): break
            tree = keep
        for a, b in tree:
            qs = cand[a, b]                                       # the roomiest spot: far from both layers' copper
            pick = min(qs, key=lambda q: (sum(m[l*N + q] not in (FREE, gnd) for m in (self.near, self.far) for l in (F, B)), abs(q - qs[len(qs)//2])))
            self.vias[gnd].append((pick % nx * G, pick // nx * G))
        return sum(size[k]*G*G for k in left if find(k) != main)
