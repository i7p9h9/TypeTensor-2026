"""KiCad exports the bare board body without copper and mask. Restore the plate thickness and move it to the origin."""
import struct, sys
path, thick = sys.argv[1], float(sys.argv[2])
raw = open(path, "rb").read()
if b"facet" in raw[:400]:
    v = [tuple(map(float, l.split()[1:])) for l in raw.decode().splitlines() if l.strip().startswith("vertex")]
else:
    n = struct.unpack("<I", raw[80:84])[0]
    v = [struct.unpack_from("<3f", raw, 84 + 50*i + 12 + 12*k) for i in range(n) for k in range(3)]
lo = [min(p[i] for p in v) for i in range(3)]; hz = max(p[2] for p in v) - lo[2]
v = [(x - lo[0], y - lo[1], (z - lo[2]) * thick / hz) for x, y, z in v]
out = struct.pack("<80sI", b"SplitOrthoBoard plate, mm", len(v) // 3)
for i in range(0, len(v), 3):
    a, b, c = v[i:i+3]; p, q = [b[k]-a[k] for k in range(3)], [c[k]-a[k] for k in range(3)]
    n = (p[1]*q[2]-p[2]*q[1], p[2]*q[0]-p[0]*q[2], p[0]*q[1]-p[1]*q[0]); m = sum(t*t for t in n) ** .5 or 1
    out += struct.pack("<12fH", *(t/m for t in n), *a, *b, *c, 0)
open(path, "wb").write(out)
