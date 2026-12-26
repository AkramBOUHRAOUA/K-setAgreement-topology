# tests/draw_difference.py - figures expliquant la différence entre les deux méthodes
# Cas n=2, t=1, k=1, deux valeurs : une facette = un coin du cube, une vue = une arête.
import contextlib, io, itertools, multiprocessing, os, sys, time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from topology.pseudosphere import pseudosphere_facets
from solvers.maximal_conditions import is_condition_solvable
from solvers.fast_solver import all_maximal_conditions, consensus_components

OUT = os.path.join(ROOT, "tests", "outputs")
BLUE, ORANGE, GREY, INK, MUTED = "#257de0", "#f47230", "#bdbdbd", "#191919", "#666666"
LIMIT = 45  # secondes pour l'ancienne énumération
TEXT = {
    "fr": dict(
        full="Les 8 configurations : insoluble", kept="5 configurations gardées : soluble",
        full_sub="Tout est relié : les vues « que des 0 » doivent décider 0,\n"
                 "les vues « que des 1 » doivent décider 1. Contradiction.",
        kept_sub="Le retrait de 3 coins coupe le graphe en morceaux séparés.\nChacun décide sa propre valeur.",
        zero="vue ne contenant que des 0", one="vue ne contenant que des 1", mixed="vue contenant 0 et 1",
        all="Les {} conditions maximales (n = 2, t = 1, k = 1, valeurs 0 et 1)", size="{} configurations",
        d0="décide 0", d1="décide 1", gone="retirée",
        time="Temps pour lister toutes les conditions maximales (k = 1, t = 1)", sec="Temps (s, échelle logarithmique)",
        old="Avant : tester les sous-ensembles", new="Maintenant : graphe des conflits",
        row="{} processus, {} valeurs\n{} facettes, {} conditions", stop="arrêté à {} s, pas fini"),
    "en": dict(
        full="All 8 configurations: unsolvable", kept="5 configurations kept: solvable",
        full_sub="Everything is linked: views with only 0s must decide 0,\n"
                 "views with only 1s must decide 1. Contradiction.",
        kept_sub="Removing 3 corners cuts the graph into separate pieces.\nEach piece decides its own value.",
        zero="view containing only 0s", one="view containing only 1s", mixed="view containing 0 and 1",
        all="All {} maximal conditions (n = 2, t = 1, k = 1, values 0 and 1)", size="{} configurations",
        d0="decides 0", d1="decides 1", gone="removed",
        time="Time to list every maximal condition (k = 1, t = 1)", sec="Time (s, log scale)",
        old="Before: test subsets", new="Now: conflict graph",
        row="{} processes, {} values\n{} facets, {} conditions", stop="stopped at {} s, not finished"),
}


def sphere(n, v):
    return pseudosphere_facets([f"P{i}" for i in range(n + 1)], range(v))


def name(facet):
    return "".join(str(val) for _, val in sorted(facet))


def corner(label):
    x, y, z = (int(c) for c in label)
    return (x + 0.42 * y, z + 0.36 * y)


CORNERS = ["".join(c) for c in itertools.product("01", repeat=3)]
EDGES = [(a, b) for a, b in itertools.combinations(CORNERS, 2) if sum(p != q for p, q in zip(a, b)) == 1]


def draw_cube(ax, kept, views):
    """kept : {coin: couleur}. Les coins absents sont dessinés vides."""
    for a, b in EDGES:
        (xa, ya), (xb, yb) = corner(a), corner(b)
        mid = ((xa + xb) / 2, (ya + yb) / 2)
        for end, on in ((corner(a), a in kept), (corner(b), b in kept)):
            ax.plot((end[0], mid[0]), (end[1], mid[1]), color=INK if on else "#dddddd",
                    lw=1.6 if on else 1, ls="-" if on else ":", zorder=1)
        if views and (a in kept or b in kept):
            seen = {p for p, q in zip(a, b) if p == q}
            color = BLUE if seen == {"0"} else ORANGE if seen == {"1"} else GREY
            ax.scatter(*mid, s=70, marker="s", color=color, edgecolor="white", lw=1.2, zorder=3)
    for c in CORNERS:
        on = c in kept
        ax.scatter(*corner(c), s=560 if views else 430, color=kept.get(c, "white"),
                   edgecolor=INK if on else "#c8c8c8", lw=1.2, ls="-" if on else ":", zorder=4)
        ax.text(*corner(c), c, ha="center", va="center", fontsize=9.5 if views else 8.5, zorder=5,
                color="#a0a0a0" if not on else "white" if kept[c] == BLUE else INK)
    ax.set(xlim=(-0.25, 1.67), ylim=(-0.25, 1.61), aspect="equal")
    ax.axis("off")


def decisions(condition):
    """Couleur de chaque configuration gardée, d'après les composantes connexes."""
    return {name(f): BLUE if min(common) == 0 else ORANGE
            for facets, common in consensus_components(condition, 1) for f in facets}


def dot(color, label, marker="o"):
    return plt.Line2D([], [], marker=marker, ls="", ms=9, mfc=color, mec="white" if marker == "s" else "#b0b0b0" if color == "white" else INK, label=label)


def figure_reason(text, lang, conditions):
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.6))
    draw_cube(axes[0], {c: "white" for c in CORNERS}, True)
    draw_cube(axes[1], decisions(conditions[0]), True)
    for ax, title, sub in ((axes[0], "full", "full_sub"), (axes[1], "kept", "kept_sub")):
        ax.set_title(text[title], fontsize=12.5, fontweight="bold", color=INK)
        ax.text(0.5, -0.02, text[sub], transform=ax.transAxes, ha="center", va="top", fontsize=10, color=INK)
    fig.legend(handles=[dot(BLUE, text["zero"], "s"), dot(ORANGE, text["one"], "s"), dot(GREY, text["mixed"], "s"),
                        dot(BLUE, text["d0"]), dot(ORANGE, text["d1"]), dot("white", text["gone"])],
               ncol=3, loc="lower center", frameon=False, fontsize=9.5)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.92, bottom=0.25, wspace=0.05)
    save(fig, f"why_it_works_{lang}.png")


def figure_all(text, lang, conditions):
    fig, axes = plt.subplots(1, len(conditions), figsize=(14, 3.7))
    for ax, condition in zip(axes, conditions):
        draw_cube(ax, decisions(condition), False)
        ax.set_title(text["size"].format(len(condition)), fontsize=11, color=INK)
    fig.suptitle(text["all"].format(len(conditions)), fontsize=13, fontweight="bold", color=INK)
    fig.legend(handles=[dot(BLUE, text["d0"]), dot(ORANGE, text["d1"]), dot("white", text["gone"])],
               ncol=3, loc="lower center", frameon=False, fontsize=10)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.82, bottom=0.1, wspace=0.02)
    save(fig, f"all_maximal_conditions_{lang}.png")


def original_enumeration(facets, t, k):
    """L'énumération du stage : ajoute les facettes une à une, puis vérifie la maximalité."""
    found = []

    def explore(current, start):
        extended = False
        for i in range(start, len(facets)):
            if is_condition_solvable(current + [facets[i]], t, k):
                extended = True
                explore(current + [facets[i]], i + 1)
        if not extended and not any(is_condition_solvable(current + [f], t, k) for f in facets if f not in current):
            found.append(current)

    explore([], 0)
    return found


def _run_original(queue, n, v):
    facets = sphere(n, v)
    start = time.perf_counter()
    count = len(original_enumeration(facets, 1, 1))
    queue.put((time.perf_counter() - start, count))


def measure(cases):
    """Une mesure de l'ancienne méthode par cas, en parallèle ; médiane de 5 pour la nouvelle."""
    jobs = []
    for n, v in cases:
        queue = multiprocessing.Queue()
        job = multiprocessing.Process(target=_run_original, args=(queue, n, v))
        job.start()
        jobs.append((queue, job))
    deadline, old = time.monotonic() + LIMIT, []
    for queue, job in jobs:
        job.join(max(0, deadline - time.monotonic()))
        if job.is_alive():
            job.terminate()
            job.join()
            old.append(None)
        else:
            old.append(queue.get())
    rows = []
    for (n, v), before in zip(cases, old):
        times = []
        for _ in range(5):
            start = time.perf_counter()
            count = sum(1 for _ in all_maximal_conditions(sphere(n, v), 1, 1))
            times.append(time.perf_counter() - start)
        assert before is None or before[1] == count
        rows.append((n + 1, v, v ** (n + 1), count, before and before[0], sorted(times)[2]))
        print(rows[-1], flush=True)
    return rows


def figure_time(text, lang, rows):
    fig, ax = plt.subplots(figsize=(10, 4.4))
    low = 1e-5
    for i, (_, _, _, _, before, now) in enumerate(rows):
        for y, value, color in ((i - 0.19, before, ORANGE), (i + 0.19, now, BLUE)):
            ax.barh(y, (value or LIMIT) - low, left=low, height=0.34, color=color, alpha=1 if value else 0.35)
            label = (f"{value:.2g} s" if value >= 1 else f"{value * 1000:.2g} ms") if value else text["stop"].format(LIMIT)
            ax.text((value or LIMIT) * 1.2, y, label, va="center", fontsize=9.5, color=INK)
    ax.set_yticks(range(len(rows)), [text["row"].format(*r[:4]) for r in rows], fontsize=10)
    ax.invert_yaxis()
    ax.set(xscale="log", xlim=(low, 1e4), xlabel=text["sec"])
    ax.set_title(text["time"], loc="left", fontsize=12.5, fontweight="bold", color=INK)
    ax.grid(True, axis="x", which="major", color="#e6e6e6", lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=ORANGE, label=text["old"]),
                       plt.Rectangle((0, 0), 1, 1, color=BLUE, label=text["new"])],
              loc="upper center", bbox_to_anchor=(0.45, -0.16), ncol=2, frameon=False)
    fig.tight_layout()
    save(fig, f"enumeration_time_{lang}.png")


def save(fig, filename):
    fig.savefig(os.path.join(OUT, filename), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    five = sorted(all_maximal_conditions(sphere(2, 2), 1, 1), key=lambda c: (-len(c), sorted(map(name, c))))
    measured = measure([(2, 2), (3, 2), (2, 3), (2, 4)])
    for language, words in TEXT.items():
        figure_reason(words, language, five)
        figure_all(words, language, five)
        figure_time(words, language, measured)
