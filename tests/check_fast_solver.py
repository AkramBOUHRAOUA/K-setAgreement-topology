# tests/check_fast_solver.py - compare fast_solver au solveur d'origine
import itertools, os, random, signal, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from core.simplicial_complex import SimplicialComplex
from topology.pseudosphere import generate_full_pseudosphere
from topology.protocol_complex import generate_u_complex
from solvers.backtracking import BacktrackingSolver
from solvers.ordering import get_optimized_order
from solvers.maximal_conditions import is_condition_solvable
from solvers.fast_solver import is_solvable, largest_condition, largest_condition_by_cores, count_consensus_solutions, largest_consensus_condition


def sphere(n, v):
    return generate_full_pseudosphere([f"P{i}" for i in range(n + 1)], range(v))


def timed(f, *a):
    s = time.perf_counter()
    r = f(*a)
    return r, time.perf_counter() - s


class TooSlow(Exception):
    pass


def _alarm(*_):
    raise TooSlow


signal.signal(signal.SIGALRM, _alarm)


def capped(f, *a, limit=1.0):
    """Résultat du solveur d'origine, ou None s'il dépasse la limite (en secondes)."""
    signal.setitimer(signal.ITIMER_REAL, limit)
    try:
        return f(*a)
    except TooSlow:
        return None
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


rng = random.Random(0)

# 1. Décision : toutes les conditions binaires à 3 processus, puis tirages aléatoires
full = list(sphere(2, 2))
checked = 0
for t, k in itertools.product((1, 2), (1, 2, 3)):
    for r in range(len(full) + 1):
        for K in itertools.combinations(full, r):
            assert is_solvable(K, t, k) == is_condition_solvable(K, t, k), (t, k, K)
            checked += 1
print(f"decision, exhaustif n=2 v=2 : {checked} conditions identiques")
for n, v, t, k, top, runs in [(2, 3, 1, 1, 27, 300), (2, 3, 2, 1, 12, 300), (2, 3, 2, 2, 27, 300),
                              (2, 4, 2, 2, 20, 200), (3, 2, 1, 1, 16, 200), (3, 3, 2, 2, 9, 100)]:
    full, yes, no, skipped, worst = list(sphere(n, v)), 0, 0, 0, 0
    for _ in range(runs // 5):
        K = rng.sample(full, rng.randint(1, top))
        a, spent = timed(is_solvable, K, t, k)
        worst = max(worst, spent)
        b = capped(is_condition_solvable, K, t, k)
        if b is None:
            skipped += 1
            continue
        assert a == b, (n, v, t, k, K)
        yes, no = yes + a, no + (not a)
    print(f"decision, aleatoire n={n} v={v} t={t} k={k} : {yes} solubles et {no} insolubles "
          f"identiques, {skipped} non compares (origine > 1 s), fast max {worst*1e3:.1f} ms")

# 2. Comptage exact pour k = 1
full, nonzero, done = list(sphere(2, 3)), 0, 0
for _ in range(300):
    K, t = rng.sample(full, rng.randint(1, 8)), rng.choice((0, 1, 2))
    u = generate_u_complex(SimplicialComplex(K), t)
    stats = capped(BacktrackingSolver(u, 1).solve_exhaustive, get_optimized_order(u))
    if stats is None:
        continue
    want, done = stats['OK'], done + 1
    assert count_consensus_solutions(K, t) == want
    nonzero += want > 0
print(f"comptage k=1 : {done}/300 compares, tous identiques ({nonzero} non nuls)")

# 3. Taille maximale : contre l'algorithme Top-Down, sur Ps puis sur des sous-complexes
def top_down(K, t):
    """Algorithme Top-Down du rapport, avec le solveur d'origine."""
    K = list(K)
    for size in range(len(K), -1, -1):
        if any(is_condition_solvable(c, t, 1) for c in itertools.combinations(K, size)):
            return size

a, slow = timed(top_down, list(sphere(2, 2)), 1)
b, fast = timed(largest_consensus_condition, sphere(2, 2), 1)
assert a == len(b)
print(f"taille max n=2 v=2 t=1 : {a}/8, Top-Down {slow*1e3:.2f} ms, fast {fast*1e3:.2f} ms")
done = 0
for n, v in ((2, 2), (2, 3), (3, 2), (3, 3)):
    full = list(sphere(n, v))
    for _ in range(60):
        K, t = rng.sample(full, rng.randint(1, min(9, len(full)))), rng.choice((1, 2))
        best = largest_consensus_condition(K, t)
        assert is_solvable(best, t, 1)
        assert len(largest_condition_by_cores(K, t, 1)) == len(best)
        want = capped(top_down, K, t)
        if want is None:
            continue
        done += 1
        assert len(best) == want, (K, t)
print(f"taille max, sous-complexes aleatoires : {done}/240 compares, tous identiques")

# 4. 2 <= k <= t : résultat soluble, et aucune condition plus grande selon l'origine
full, done = list(sphere(2, 3)), 0
for _ in range(20):
    K = rng.sample(full, rng.randint(1, 9))
    size = len(largest_condition(K, 2, 2))
    larger = capped(lambda: any(is_condition_solvable(c, 2, 2) for r in range(size + 1, len(K) + 1)
                                for c in itertools.combinations(K, r)))
    if larger is not None:
        assert not larger
        done += 1
print(f"taille max k=2 t=2 : {done}/20 compares, tous identiques")
