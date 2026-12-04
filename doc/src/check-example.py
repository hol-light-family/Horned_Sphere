#!/usr/bin/env python3
# A numerical check of the formulas of Section 5 of blueprint.tex: the
# template.  It samples points and tests the conditions (T4)-(T9) of
# Definition 4.1 on them.  It proves nothing; it is there to catch slips
# in the coordinates.  Run it without arguments; it ends with "all passed"
# or with the list of the tests that failed.

import cmath, math, random

random.seed(1)
EPS = 1e-9
fails = {}

def check(name, ok, info=None):
  if not ok:
    fails.setdefault(name, []).append(info)

def e(t):
  return cmath.exp(2j * math.pi * t)

def clamp(v, lo, hi):
  return max(lo, min(hi, v))

def near(p, q, tol=1e-6):
  return all(abs(s - t) <= tol for s, t in zip(p, q))

def cnear(v, w, tol=1e-6):
  return abs(v[0] - w[0]) <= tol and abs(v[1] - w[1]) <= tol

# ---- the commutator loop and the squares --------------------------------

def c(w):
  t = (cmath.phase(w) / (2 * math.pi)) % 1.0
  if t <= 0.25: return (e(4 * t), 1)
  if t <= 0.5: return (1, e(4 * t))
  if t <= 0.75: return (e(-4 * t), 1)
  return (1, e(-4 * t))

def sup(x, y):
  return max(abs(x), abs(y))

def on_square(x, y, cx, cy, h):
  return abs(sup(x - cx, y - cy) - h) <= EPS

def in_square(x, y, cx, cy, h, strict=False):
  d = sup(x - cx, y - cy)
  return d < h - EPS if strict else d <= h + EPS

def in_pants(x, y):
  return (in_square(x, y, 0, 0, 1) and
    not in_square(x, y, -0.8, 0, 0.1, True) and
    not in_square(x, y, 0.8, 0, 0.1, True))

# ---- the gap, the similarities, the pieces ------------------------------

def in_G(p, strict=False):
  x, y, z = p
  if strict: return sup(x, y) < 20 - EPS and abs(z) < 10 - EPS
  return sup(x, y) <= 20 + EPS and abs(z) <= 10 + EPS

def s0(p): return (p[2] / 10, p[1] / 10, 5 - p[0] / 10)
def s1(p): return (-p[1] / 10, p[2] / 10, p[0] / 10 - 5)
def s0inv(p): return (50 - 10 * p[2], 10 * p[1], 10 * p[0])
def s1inv(p): return (10 * p[2] + 50, -10 * p[0], 10 * p[1])
def rho(p): return (p[1], p[0], -p[2])

def in_G0(p, strict=False): return in_G(s0inv(p), strict)
def in_G1(p, strict=False): return in_G(s1inv(p), strict)

def in_P0(p):
  x, y, z = p
  if abs(z + 10) <= EPS and in_pants(x / 20, y / 20): return True
  tau = z + 10
  if tau < -EPS: return False
  q1 = x - tau
  if on_square(q1, y, -16, 0, 2) and tau <= -1 - q1 + EPS: return True
  q1 = x + tau
  if on_square(q1, y, 16, 0, 2) and tau <= q1 - 1 + EPS: return True
  return False

def in_P1(p): return in_P0(rho(p))

def g0(zx, zy):
  for cx, sgn in ((-0.8, 1), (0.8, -1)):
    r = sup(zx - cx, zy)
    if r <= 0.15:
      dx, dy = (zx - cx) / r, zy / r
      if r >= 0.125:
        rr = 2 * r - 0.15
        return (20 * (cx + rr * dx), 20 * rr * dy, -10)
      q1, q2 = 20 * (cx + dx / 10), 20 * dy / 10
      mu = 5 - 40 * r
      tau = mu * (-1 - q1) if sgn == 1 else mu * (q1 - 1)
      return (q1 + sgn * tau, q2, -10 + tau)
  return (20 * zx, 20 * zy, -10)

def gA(qx, qy, v):
  q1, q2 = 20 * qx, 20 * qy
  if v <= 1: t = v * (30 - q1); return (q1 + t, q2, -10 - t)
  if v <= 2: t = (v - 1) * (40 - q1); return (30 + t, q2, q1 - 40 + t)
  if v <= 3: t = (v - 2) * (40 - q1); return (70 - q1 - t, q2, t)
  t = (v - 3) * (30 - q1); return (30 - t, q2, 40 - q1 - t)

def in_A(p):
  x, y, z = p
  tests = (
    (x + z + 10, lambda q1: z <= -10 + EPS and x <= 30 + EPS),
    (70 - (x - z), lambda q1: x >= 30 - EPS and z <= EPS),
    (70 - (x + z), lambda q1: x >= 30 - EPS and z >= -EPS),
    (x - z + 10, lambda q1: z >= 10 - EPS and x <= 30 + EPS))
  return any(on_square(q1, y, 0, 0, 20) and ok(q1) for q1, ok in tests)

# ---- the maps ------------------------------------------------------------

def u(x):
  return clamp(8 - abs(x), -10, 7)

def a(p):
  return e((20 - p[1]) / 40) if abs(p[0] + 20) <= EPS else 1

def tnat(q1, q2):
  k = 19 / 20
  if abs(q1 + 20) <= EPS: return clamp((2 - k * q2) / 16, 0, 0.25)
  if abs(q2 + 20) <= EPS: return 0.25 + clamp((k * q1 + 2) / 16, 0, 0.25)
  if abs(q1 - 20) <= EPS: return 0.5 + clamp((k * q2 + 2) / 16, 0, 0.25)
  return 0.75 + clamp((2 - k * q1) / 16, 0, 0.25)

def ttgt(q1, q2):
  return (20 - q2) / 40 if abs(q1 + 20) <= EPS else 1

def theta(p):
  x, y, z = p
  r = sup(x, y)
  if r <= 19:
    t0 = e((2 - y) / 4) if abs(y) <= 2 and z >= u(x) else 1
    t1 = e((x + 2) / 4) if abs(x) <= 2 and -z >= u(y) else 1
    return (t0, t1)
  lam, q1, q2 = r - 19, 20 * x / r, 20 * y / r
  return c(e((1 - lam) * tnat(q1, q2) + lam * ttgt(q1, q2)))

def in_Phi(x, z):
  return (x > -20 and x + z > -30 and x - z < 90 and x + z < 90 and
    x - z > -30)

def theta_base(p):
  x, y, z = p
  return e((20 - y) / 40) if abs(y) <= 20 and not in_Phi(x, z) else 1

def gamma(t):
  w = e(t)
  n = sup(w.real, w.imag)
  return (35 * w.real / n, 35 * w.imag / n, 0)

def flift(t):
  if t <= 0.375: return 0
  if t >= 0.625: return 1
  return clamp((20 + 35 * math.tan(2 * math.pi * t)) / 40, 0, 1)

# ---- the region of a point: outside the pieces, or in which tube -------

def region(p):
  x, y, z = p
  if in_G0(p): return 'G0'
  if in_G1(p): return 'G1'
  for name, (X, Y, Z) in (('0', p), ('1', rho(p))):
    tau = Z + 10
    if tau >= 0:  # tau = 0: a point in a hole of the plate, the tube's mouth
      if in_square(X - tau, Y, -16, 0, 2, True) and X < -1:
        return 'tube' + name + '-'
      if in_square(X + tau, Y, 16, 0, 2, True) and X > 1:
        return 'tube' + name + '+'
  return 'out'

# ---- sampling ------------------------------------------------------------

XY = [0, 1, -1, 2, -2, 14, -14, 18, -18, 19, -19, 20, -20]
ZS = [3, -3, 7, -7, 10, -10]

def noise():
  # of every size between 1e-8 and 1e-2, so that pairs of points at
  # distance 1e-7 often lie on both sides of a special value
  return random.gauss(0, 10 ** random.uniform(-8, -2))

def coord(special, lo, hi):
  if random.random() < 0.5: return random.uniform(lo, hi)
  return clamp(random.choice(special) + noise(), lo, hi)

def sample_G():
  x, y = coord(XY, -20, 20), coord(XY, -20, 20)
  k = random.random()
  if k < 0.2: z = u(x) + noise()
  elif k < 0.4: z = -u(y) + noise()
  else: z = coord(ZS, -10, 10)
  return (x, y, clamp(z, -10, 10))

def sample_J():
  s = random.uniform(-1, 1)
  if random.random() < 0.3: s = random.choice([-1, 1, 0.1, -0.1, 0])
  return random.choice([(s, 1), (s, -1), (1, s), (-1, s)])

def sample_side():
  qx, qy = sample_J()
  return (20 * qx, 20 * qy, random.uniform(-9.999, 9.999))

# ---- (T4), (T5): the pieces ---------------------------------------------

seen = {}
N = 400
for i in range(N + 1):
  for j in range(N + 1):
    zx, zy = -1 + 2 * i / N, -1 + 2 * j / N
    if not in_pants(zx, zy): continue
    p = g0(zx, zy)
    key = tuple(round(t, 7) for t in p)
    check('g0 injective', key not in seen, (zx, zy, seen.get(key)))
    seen[key] = (zx, zy)
    check('g0 into P0', in_P0(p), p)
    check('P0 in G', in_G(p), p)
    if not in_G(p, True):
      check('P0 meets fr G in D0 only', abs(p[2] + 10) <= EPS, p)
    r0 = min(sup(zx + 0.8, zy), sup(zx - 0.8, zy))
    check('P0 meets G0 in the cuffs only',
      in_G0(p) == (abs(r0 - 0.1) <= 1e-9), (zx, zy, p))
    check('P0 misses G1', not in_G1(p), p)
    check('P0 misses P1', not in_P1(p), p)
    q = rho(p)
    check('P1 in G', in_G(q), q)
    check('P1 meets G1 in the cuffs only',
      in_G1(q) == (abs(r0 - 0.1) <= 1e-9), q)
    check('P1 misses G0', not in_G0(q), q)

for _ in range(20000):
  qx, qy = sample_J()
  check('waist of P0', near(g0(qx, qy), (20 * qx, 20 * qy, -10)), (qx, qy))
  for cx, sd in ((-0.8, 0), (0.8, 1)):
    p = g0(cx + qx / 10, qy / 10)
    rim = s0((20 * qx, 20 * qy, -10 + 20 * sd))
    check('cuff of P0 is an end of G0 as a set',
      abs(p[0] - rim[0]) <= 1e-9 and on_square(p[1], p[2], 0, 5, 2), p)
    p1 = rho(p)
    rim = s1((20 * qx, 20 * qy, -10 + 20 * sd))
    check('cuff of P1 is an end of G1 as a set',
      abs(p1[1] - rim[1]) <= 1e-9 and on_square(p1[0], p1[2], 0, -5, 2),
      p1)

# ---- (T6): the walls -----------------------------------------------------

for _ in range(400000):
  p = sample_G()
  if in_P0(p) or in_P1(p): continue
  r = region(p)
  th = theta(p)
  check('walls in the wedge', abs(th[0] - 1) < 1e-9 or abs(th[1] - 1) < 1e-9,
    p)
  if r in ('G0', 'G1'): continue
  if r != 'out':
    check('walls are 1 inside the tubes', cnear(th, (1, 1)), (p, r))
  d = tuple(random.gauss(0, 1e-7) for _ in range(3))
  p2 = tuple(clamp(s + t, -m, m) for s, t, m in zip(p, d, (20, 20, 10)))
  if in_P0(p2) or in_P1(p2) or region(p2) != r: continue
  check('walls continuous', cnear(th, theta(p2), 1e-3), (p, p2))

for _ in range(100000):
  p = sample_side()
  ca = c(a(p))
  check('walls on the side of G', cnear(theta(p), ca), p)
  for i, s in ((0, s0), (1, s1)):
    q = s(p)
    th = theta(q)
    check('wall i on the side of G_i', abs(th[i] - a(p)) <= 1e-6, (i, p, q))
    check('other wall on the side of G_i', abs(th[1 - i] - 1) <= 1e-6,
      (i, p, q))
    # a point just outside G_i, next to q
    n = (math.copysign(1e-6, p[0]) if abs(abs(p[0]) - 20) <= EPS else 0,
      math.copysign(1e-6, p[1]) if abs(abs(p[1]) - 20) <= EPS else 0, 0)
    out = s(tuple(t + d for t, d in zip(p, n)))
    if region(out) == 'out' and not in_P0(out) and not in_P1(out):
      check('walls continuous at the side of G_i',
        cnear(th, theta(out), 1e-3), (i, q, out))

for _ in range(50000):
  x, y = random.uniform(-19.99, 19.99), random.uniform(-19.99, 19.99)
  for z in (-10, 10):
    p = (x, y, z)
    if not in_P0(p) and not in_P1(p):
      check('walls on the ends of G', cnear(theta(p), (1, 1)), p)
    for s in (s0, s1):
      check('walls on the ends of G_i', cnear(theta(s(p)), (1, 1)), p)

# ---- (T7)-(T9): the first piece -----------------------------------------

seenA = {}
for _ in range(100000):
  qx, qy = sample_J()
  v = random.choice([random.uniform(0, 4), 0, 1, 2, 3, 4])
  p = gA(qx, qy, v)
  check('gA into A', in_A(p), (qx, qy, v, p))
  check('A meets G in the two circles only',
    in_G(p) == (v == 0 or v == 4), (qx, qy, v, p))
  key = tuple(round(t, 6) for t in p)
  old = seenA.get(key)
  check('gA injective', old is None or near(old, (qx, qy, v), 1e-5),
    (old, (qx, qy, v)))
  seenA[key] = (qx, qy, v)
  if v == 0: check('gA at the bottom', near(p, (20 * qx, 20 * qy, -10)), p)
  if v == 4: check('gA at the top', near(p, (20 * qx, 20 * qy, 10)), p)

def in_domain(p):
  return not in_A(p) and not in_G(p, True)

for _ in range(300000):
  if random.random() < 0.5:
    p = (random.uniform(-40, 110), coord([20, -20], -40, 40),
      random.uniform(-80, 80))
  else:
    s = random.uniform(0, 1)
    k = random.choice(range(5))
    V = [(-20, -10), (30, -60), (90, 0), (30, 60), (-20, 10), (-20, -10)]
    x = V[k][0] + s * (V[k + 1][0] - V[k][0]) + noise()
    z = V[k][1] + s * (V[k + 1][1] - V[k][1]) + noise()
    p = (x, coord([20, -20, 0], -40, 40), z)
  if not in_domain(p): continue
  d = tuple(random.gauss(0, 1e-7) for _ in range(3))
  p2 = tuple(s + t for s, t in zip(p, d))
  if not in_domain(p2): continue
  # theta_base may only jump across the surface A: if the two points are
  # on different sides of the frontier of Phi, the point where the segment
  # between them crosses it has to be on A
  if (in_Phi(p[0], p[2]) != in_Phi(p2[0], p2[2]) and abs(p[1]) < 20 and
      abs(p2[1]) < 20):
    lo, hi = p, p2
    for _ in range(60):
      m = tuple((s + t) / 2 for s, t in zip(lo, hi))
      if in_Phi(m[0], m[2]) == in_Phi(lo[0], lo[2]): lo = m
      else: hi = m
    # or on the face x = -20 of G, when one of the two points is in G
    check('theta_base jumps only across A',
      in_A(m) or (in_G(m) and abs(m[0] + 20) <= EPS), (p, p2, m))
    continue
  check('theta_base continuous',
    abs(theta_base(p) - theta_base(p2)) <= 1e-3, (p, p2))

for _ in range(50000):
  p = sample_side()
  check('theta_base on the side of G', abs(theta_base(p) - a(p)) <= 1e-6, p)
  x, y = random.uniform(-19.99, 19.99), random.uniform(-19.99, 19.99)
  for z in (-10, 10):
    check('theta_base on the ends of G', abs(theta_base((x, y, z)) - 1)
      <= 1e-6, (x, y, z))

for k in range(100001):
  t = k / 100000
  p = gamma(t)
  check('gamma misses A and G', not in_A(p) and not in_G(p), (t, p))
  check('lift of theta_base on gamma',
    abs(theta_base(p) - e(flift(t))) <= 1e-6, (t, p))
check('the lift winds once', flift(1) - flift(0) == 1)
for k in range(1000):
  p = (-35 - k, 0, 0)
  check('ray to infinity', not in_A(p) and not in_G(p), p)

if fails:
  for name, infos in fails.items():
    print('FAILED %s (%d times), e.g. %r' % (name, len(infos), infos[0]))
else:
  print('all passed')
