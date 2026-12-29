"""Look for the controller pin assignment that routes with the fewest vias and the shortest tracks.

Firmware does not care which GPIO serves which row or column, so the pins can follow the layout.
Usage: gen_pcb.py NETLIST --dump FILE, then assign_pins.py FILE SECONDS. Copy the result into common.py.
"""
import multiprocessing as mp, pickle, random, sys, time
from router import Router, net_order
W, H, PADS, CUTS, KEEP, CODE, HOLES, INDEX, FIXED = pickle.load(open(sys.argv[1], "rb"))
FREE_HOLES = list(range(5, 14))            # the columns are laid out by hand, see matrix_tracks.py
power = {CODE[n] for n in ("VBAT", "VBAT_SW", "VCC", "GND")}
def score(job):
    nets, seed = job; pads = list(PADS)
    for n, name in zip(FREE_HOLES, nets): pads[INDEX[n]] = (CODE[name],) + pads[INDEX[n]][1:]
    r = Router(W, H, pads, CUTS, KEEP, power, FIXED)
    order = net_order(CODE, r.terms, seed); failed = r.run(order, tries=8, passes=2, log=lambda s: None)
    if failed: return 1e6 + len(failed), 0, job
    return sum(r.cost(n) for n in order), sum(map(len, r.vias.values())), job
if __name__ == "__main__":
    end = time.time() + float(sys.argv[2]); now = [HOLES[n] for n in FREE_HOLES]; best = None; tick = 0
    with mp.Pool(max(2, mp.cpu_count() - 2)) as pool:
        k = pool._processes
        while time.time() < end:
            jobs = [(now, tick*100 + i + 1) for i in range(3 if best else 3*k)]
            while len(jobs) < 2*k:
                a = list(now)
                for _ in range(random.choice((1, 1, 2, 3))): i, j = random.sample(range(len(a)), 2); a[i], a[j] = a[j], a[i]
                jobs.append((a, tick*100 + len(jobs)))
            top = min(pool.map(score, jobs, 1), key=lambda t: t[0]); tick += 1
            if not best or top[0] < best[0]: best = top; now = top[2][0]; print("%.0f, %d vias" % best[:2], dict(zip(FREE_HOLES, now)), "seed", best[2][1], flush=True)
