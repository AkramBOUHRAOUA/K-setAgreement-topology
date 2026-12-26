# tests/benchmark_fast_solver.py - passage à l'échelle : recherche d'origine contre fast_solver
import itertools, os, signal, statistics, sys, time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from topology.pseudosphere import pseudosphere_facets
from solvers.maximal_conditions import is_condition_solvable
from solvers.fast_solver import is_solvable, largest_consensus_condition

LIMIT = 30  # secondes par mesure
BLUE, ORANGE, INK, MUTED = "#257de0", "#f47230", "#191919", "#666666"
TEXT = {
    "fr": dict(x="Nombre de facettes de la pseudosphère", y="Temps (s)",
               a="Décision (k = 1, t = 1, 3 valeurs)", b="Plus grande condition (k = 1, t = 1, 2 valeurs)",
               old_a="Recherche facette par facette", new_a="Composantes connexes",
               old_b="Top-Down", new_b="Couplage biparti", cap="au-delà : > {} s"),
    "en": dict(x="Number of facets of the pseudosphere", y="Time (s)",
               a="Decision (k = 1, t = 1, 3 values)", b="Largest condition (k = 1, t = 1, 2 values)",
               old_a="Facet-first search", new_a="Connected components",
               old_b="Top-Down", new_b="Bipartite matching", cap="beyond: > {} s"),
}


class TooSlow(Exception):
    pass


def _alarm(*_):
    raise TooSlow


signal.signal(signal.SIGALRM, _alarm)


def measure(func, *args, runs=3):
    """Médiane de plusieurs mesures, ou None au-delà de LIMIT secondes."""
    times = []
    for _ in range(runs):
        signal.alarm(LIMIT)
        try:
            start = time.perf_counter()
            func(*args)
            times.append(time.perf_counter() - start)
        except TooSlow:
            return None
        finally:
            signal.alarm(0)
    return statistics.median(times)


def top_down(facets, t):
    for size in range(len(facets), -1, -1):
        if any(is_condition_solvable(c, t, 1) for c in itertools.combinations(facets, size)):
            return size


def series(old, new, v, dims):
    old_pts, new_pts, old_alive = [], [], True
    for n in dims:
        facets = pseudosphere_facets([f"P{i}" for i in range(n + 1)], range(v))
        if old_alive:
            spent = measure(old, facets)
            old_alive = spent is not None
            if old_alive:
                old_pts.append((len(facets), spent))
        new_pts.append((len(facets), measure(new, facets)))
        print(f"n={n} v={v} facettes={len(facets)} origine={old_pts[-1][1] if old_alive else None} "
              f"rapide={new_pts[-1][1]:.6f}", flush=True)
    return old_pts, new_pts


def draw(panels, lang):
    text = TEXT[lang]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    for ax, (old_pts, new_pts), key in zip(axes, panels, "ab"):
        for pts, color, marker, name in ((old_pts, ORANGE, "s", text["old_" + key]),
                                         (new_pts, BLUE, "o", text["new_" + key])):
            ax.plot(*zip(*pts), color=color, marker=marker, lw=2, ms=7, mec="white", label=name)
        ax.annotate(text["cap"].format(LIMIT), old_pts[-1], xytext=(10, 4),
                    textcoords="offset points", color=MUTED, fontsize=9)
        ax.set(xscale="log", yscale="log", xlabel=text["x"])
        ax.set_title(text[key], loc="left", fontsize=11, color=INK)
        ax.grid(True, which="major", color="#e6e6e6", lw=0.8)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(frameon=False, loc="upper right", fontsize=9)
        ax.set_ylim(1e-5, 500)
    axes[0].set_ylabel(text["y"])
    fig.tight_layout()
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", f"fast_solver_scaling_{lang}.png")
    fig.savefig(path, dpi=160)
    print(path)


if __name__ == "__main__":
    panels = [series(lambda f: is_condition_solvable(f, 1, 1), lambda f: is_solvable(f, 1, 1), 3, range(1, 9)),
              series(lambda f: top_down(f, 1), lambda f: largest_consensus_condition(f, 1), 2, range(1, 11))]
    for lang in TEXT:
        draw(panels, lang)
