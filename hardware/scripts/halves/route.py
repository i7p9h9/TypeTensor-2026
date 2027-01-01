"""Route both halves with many random net orders: python3 halves/route.py [seeds] [left|right]. Best results first in build/routes-half-*.pkl"""
import multiprocessing as mp, pickle, random, signal, time
from model import *
from router import Router, d_box, load as compile_router
def load(name): return pickle.load(open(os.path.join(BUILD, "half-%s.pkl" % name), "rb"))
def go(name, seed):
    d = load(name); code, gnd = d["code"], d["code"][d["gnd"]]
    r = Router(d["w"], d["h"], d["pads"], d["cuts"], d["keep"], {code[n] for n in d["power"] if n in code}, d["fixed"])
    # Left to do: every net with a pad that its fixed tracks do not reach.
    hit = lambda n, p: any(l in p[6] and d_box(a, z, (p[1]-p[3]*.5, p[2]-p[4]*.5, p[1]+p[3]*.5, p[2]+p[4]*.5)) < .01 for l, a, z, _ in d["fixed"].get(n, []))
    back = {v: k for k, v in code.items()}; done = lambda n: n in d["fixed"] and (back[n].startswith("Net-") or "_COL" in back[n]) and all(hit(n, p) for p in r.terms[n] if len(p[6]) == 2 and p[3] > .75)
    o = [n for n in sorted(r.terms) if n != gnd and not done(n) and len(r.terms[n]) > 1 and not all(hit(n, p) for p in r.terms[n])]
    random.Random(seed).shuffle(o); f = r.run(o, tries=14, passes=2, log=lambda s: None)
    if f: return 1e6 + len(f), seed, [back[n] for n in f], None
    isl = r.stitch(gnd)
    return sum(r.cost(n) for n in o) + 5*isl, seed, (sum(len(r.vias[n]) for n in o), round(isl), len(r.vias[gnd]), len(o)), ({back[n]: r.segs[n] for n in o}, {back[n]: r.vias[n] for n in o + [gnd]})
def safe(a):
    def stop(*_): raise TimeoutError
    signal.signal(signal.SIGALRM, stop); signal.alarm(150)
    try: return go(*a)
    except TimeoutError: return 2e6, a[1], "timeout", None
    finally: signal.alarm(0)
if __name__ == "__main__":
    compile_router()                                                  # once, before the workers start
    for half in [h for h in HALVES if h.name in (sys.argv[2:] or ("left", "right"))]:
        with mp.Pool(7) as p: res = sorted(p.imap_unordered(safe, [(half.name, s) for s in range(int(sys.argv[1]) if len(sys.argv) > 1 else 60)]), key=lambda t: t[0])
        print(half.name, "failed", sum(t[0] >= 1e6 for t in res), "of", len(res))
        for t in res[:4]: print("  ", round(t[0]), *t[1:3])
        pickle.dump(res[:12], open(os.path.join(BUILD, "routes-half-%s.pkl" % half.name), "wb")); sys.stdout.flush()
