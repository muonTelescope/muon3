"""Ten million telescopes as satellites: mass, launches, collisions, counting rate, cost.   python3 sim/orbit_swarm.py (no packages needed)
Collisions use the simple gas model: random orbits spread evenly through a shell, 10 km/s closing speed, nobody steering."""
import math, random
N, Re, YR = 1e7, 6371., 3.156e7
def shell(lo, hi): return 4 / 3 * math.pi * ((Re + hi) ** 3 - (Re + lo) ** 3)                    # km3
area = lambda a, b: (math.sqrt(a) + math.sqrt(b)) ** 2 * 1e-6                                    # km2, from mean projected areas in m2
for lo, hi in ((500, 600), (400, 900)):
    n = N / shell(lo, hi); own = n * area(.015, .015) * 10 * YR
    print(f"{lo}-{hi} km: {n:.2e} per km3, mean spacing {n ** (-1 / 3):.0f} km, hits among themselves {own * N / 2:.0f} a year = {own * N / 2 / 365:.1f} a day, chance per satellite {own * 100:.2f} % a year")
    for name, A in (("large broadband satellite, 25 m2", 25), ("space station, 3000 m2", 3000)): print(f"   {name}: hit {n * area(.015, A) * 10 * YR:.2f} times a year")
for k in (1e2, 1e3, 1e4, 1e5, 1e6): n = k / shell(500, 600); print(f"{k:.0e} satellites: {n * area(.015, .015) * 10 * YR * k / 2:.2g} own collisions a year")
random.seed(1); L, g, c, M = 9., 6., 0, 400000
for _ in range(M):
    ct = math.sqrt(random.random()); t = math.sqrt(1 - ct * ct) / ct; f = random.uniform(0, 2 * math.pi); x, y = random.uniform(0, L) + g * t * math.cos(f), random.uniform(0, L) + g * t * math.sin(f); c += 0 < x < L and 0 < y < L
G = math.pi * L * L * c / M * 2; print(f"acceptance through first and last 9 cm panel, both directions: {G:.0f} cm2 sr")
for I in (.03, .1): print(f"   at {I} per cm2 s sr: {I * G * 60:.0f} a minute")
for m in (.5, 1.): print(f"{m} kg each: {N * m / 1e3:.0f} t; launches at 17 t: {N * m / 17e3:.0f}, at 100 t: {N * m / 1e5:.0f}; launch cost $bn at 200, 1500, 3000, 7000 per kg:", [N * m * p / 1e9 for p in (200, 1500, 3000, 7000)])
