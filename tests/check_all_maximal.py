# tests/check_all_maximal.py - toutes les conditions maximales, contre une énumération brute
# de tous les sous-ensembles avec le solveur d'origine
import itertools, os, random, signal, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from topology.pseudosphere import pseudosphere_facets
from solvers.maximal_conditions import is_condition_solvable
from solvers.fast_solver import all_maximal_conditions, _maximal_conditions_by_cores


class TooSlow(Exception):
    pass


def _alarm(*_):
    raise TooSlow


signal.signal(signal.SIGALRM, _alarm)


def brute_force(facets, t, k):
    """Teste tous les sous-ensembles, du plus grand au plus petit."""
    maximal = []
    for size in range(len(facets), -1, -1):
        for subset in map(frozenset, itertools.combinations(facets, size)):
            if not any(subset < m for m in maximal) and is_condition_solvable(list(subset), t, k):
                maximal.append(subset)
    return set(maximal)


def listed(generator):
    found = [frozenset(c) for c in generator]
    assert len(found) == len(set(found)), "condition produite deux fois"
    return set(found)


def sphere(n, v):
    return pseudosphere_facets([f"P{i}" for i in range(n + 1)], range(v))


for t, k in itertools.product((1, 2), (1, 2)):
    want = brute_force(sphere(2, 2), t, k)
    assert listed(all_maximal_conditions(sphere(2, 2), t, k)) == want
    assert listed(_maximal_conditions_by_cores(sphere(2, 2), t, k)) == want
    print(f"n=2 v=2 t={t} k={k} : {len(want)} conditions maximales, identiques à la force brute")

rng = random.Random(1)
for n, v, t, k in ((2, 3, 1, 1), (3, 2, 1, 1), (4, 2, 1, 1), (2, 3, 2, 2)):
    same = skipped = several = 0
    for _ in range(25):
        facets = rng.sample(sphere(n, v), rng.randint(4, 8))
        signal.setitimer(signal.ITIMER_REAL, 0.6)
        try:
            want = brute_force(facets, t, k)
        except TooSlow:
            skipped += 1
            continue
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
        assert listed(all_maximal_conditions(facets, t, k)) == want
        assert listed(_maximal_conditions_by_cores(facets, t, k)) == want
        same, several = same + 1, several + (len(want) > 1)
    print(f"sous-complexes n={n} v={v} t={t} k={k} : {same} identiques "
          f"(dont {several} avec plusieurs conditions), {skipped} non comparés (> 0.6 s)")

for n, v, t in ((2, 3, 1), (3, 2, 1), (3, 2, 2)):
    a = listed(all_maximal_conditions(sphere(n, v), t, 1))
    assert a == listed(_maximal_conditions_by_cores(sphere(n, v), t, 1))
    print(f"n={n} v={v} t={t} k=1 : {len(a)} conditions, les deux méthodes concordent")
