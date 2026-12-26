# k-set agreement, the geometric way

Code from my research internship at the LIS lab (Aix-Marseille University, April to June 2026). It looks for solutions to the k-set agreement problem in distributed systems where some processes can crash, using the topological model where the problem becomes a question about simplicial complexes.

![Solving time against complex size, log scale](tests/outputs/complexity_graph.png)

<sub>Average solving time as the input complex grows (n=2, t=1, k=1, log scale). Red: brute force. Orange: naive backtracking. Green: the ordering described below. Blue: the fast solver, which needs no search when k=1.</sub>

## The problem in a few lines

In a distributed system, processes don't share memory or a clock and can crash at any time. The classic consensus problem asks all of them to agree on one value, and the FLP theorem says that's impossible as soon as a single process may crash. k-set agreement relaxes it: n processes each propose a value, up to t of them may crash, and the survivors must decide on values such that at most k different values are decided overall.

The topological approach turns this into geometry:

- the **input complex** (a pseudosphere) describes every possible starting configuration; each vertex is a pair (process, value)
- the **protocol complex** U(t, n, K) describes every state the system can reach after messages and crashes
- the task can be solved exactly when there's a colouring of the vertices of U, respecting what each process has seen, that never uses more than k colours on any facet

So solving an instance means finding such a colouring. Treated as a generic constraint satisfaction problem, it blows up very quickly. But for consensus (k = 1) the structure makes the search unnecessary: see [the fast solver](#the-fast-solver).

## What I changed

The code I started from was a set of scripts built on lists of frozensets, with a naive backtracking search that stopped at the first solution. I rewrote it into:

- `core/`: `Simplex` and `SimplicialComplex` classes that keep the complex consistent (inclusion, maximal faces, dimension) every time something is added
- `topology/`: building the pseudosphere and the protocol complex
- `solvers/`: the backtracking search, the variable ordering, the search for maximal solvable conditions, and `fast_solver.py`
- `tests/`: benchmarks, generated test complexes and a true brute-force baseline

The search now explores the whole tree instead of stopping at the first solution, so it can report how many branches it visited and how many it cut.

## The ordering that made the difference

The k-colour rule is local: it can only be broken inside a single facet of U. And a vertex that has seen fewer processes has fewer values it's allowed to take. So instead of colouring vertices in whatever order Python's hashing gives, the optimised search:

1. colours one facet completely before moving to the next, so a violation shows up after a few steps instead of deep in the tree
2. inside a facet, starts with the vertices of smallest dimension, which have the fewest choices

On 3 processes (n = 2), t = 1 and k = 1:

| | Branches explored | Time |
|---|---|---|
| Brute force | 3^30 possible colourings | not practical |
| Naive backtracking | about 3,000 | 0.05 s |
| Facet-first ordering | 28 | 0.0006 s |

The branch counts depend on Python's hash order, so they change from one run to the next.

This search is still exponential in the worst case. The plots are generated in `tests/outputs/`.

## The fast solver

Added after the internship, in `solvers/fast_solver.py`. It picks a method from k and t:

| Case | Method | Cost |
|---|---|---|
| k > t | always solvable | none |
| k = 1, is K solvable? | connected components | polynomial in the number of facets, for fixed t |
| k = 1, all maximal conditions | maximal independent sets | depends on how many conditions there are |
| k = 1, largest solvable condition, 2 values | maximum matching in a bipartite graph | polynomial in the number of facets, for fixed t |
| k = 1, largest solvable condition, 3+ values | exact maximum independent set | exponential worst case |
| 2 ≤ k ≤ t | backtracking with propagation, insoluble cores for the conditions | exponential worst case |

The number of facets itself grows as v^(n+1), so "polynomial" is relative to the size of the input complex.

### How it works

**k > t.** The vertices of a facet of U are nested views whose sizes go from n+1-t to n+1. That's t+1 views at most, so at most t+1 ≤ k colours: no colouring can break the rule.

**k = 1.** Every facet of U must have a single colour, so two views in the same connected component always share their colour. A component can be coloured exactly when its views have a value in common, and components are independent. One union-find pass over the facets decides the instance.

![Why the full pseudosphere is unsolvable, and why removing 3 facets fixes it](tests/outputs/why_it_works_en.png)

<sub>n=2, t=1, k=1, two values. Each corner is a facet (011 means P0 proposes 0, P1 and P2 propose 1), each square is a view with one process missing.</sub>

The product of the numbers of common values gives the exact number of solutions without listing them.

**All maximal conditions, k = 1.** A condition is maximal when adding any other facet makes it unsolvable. A facet can decide d only if d appears more than t times in it: otherwise the t processes holding d could crash, and the survivors would never have seen d. Build a graph with one node per possible pair (facet, d), and an edge between two nodes that share a view but decide differently. Solvable conditions are exactly the independent sets of this graph, so listing its maximal independent sets gives every maximal condition. When a facet can decide several values, the same condition can come up twice or not be maximal, so the solver filters the list.

![The five maximal conditions](tests/outputs/all_maximal_conditions_en.png)

**Largest condition only, k = 1.** With two values the graph is bipartite, so König's theorem gives a maximum independent set from a maximum matching, without listing anything.

**2 ≤ k ≤ t.** As soon as a facet of U has k colours, its other vertices are restricted to those colours. To find conditions, the solver extracts minimal insoluble cores: a solvable condition must miss at least one facet of each core. Branching on which facet is missing lists every maximal condition once, and a minimum set of facets hitting all cores gives a largest one.

### Results

![Time to list every maximal condition, before and now](tests/outputs/enumeration_time_en.png)

<sub>Both methods list the same number of conditions wherever the original finishes. Original: one run, stopped after 45 s. Now: median of 5 runs.</sub>

| n | t | k | values | maximal conditions | by size |
|---|---|---|---|---|---|
| 2 | 1 | 1 | 2 | 5 | 2 of size 5, 3 of size 4 |
| 2 | 1 | 1 | 3 | 125 | 8 of size 12, 36 of 11, 54 of 10, 27 of 9 |
| 2 | 1 | 1 | 4 | 15625 | from 64 of size 22 to 729 of 16 |
| 3 | 1 | 1 | 2 | 81 | 2 of size 12, 13 of 10, 36 of 9, 30 of 8 |
| 3 | 2 | 1 | 2 | 6 | 2 of size 6, 4 of size 4 |
| 2 | 2 | 2 | 3 | 1 | 1 of size 21 |

The full lists are in `json_logs/all_maximal_*.json`, one condition per line. The number of conditions can explode: for n=4, t=1, k=1 and 2 values, more than 28,000 were found in 40 s without reaching the end.

Deciding a single instance and finding one largest condition:

![Fast solver against the original search, log-log scale](tests/outputs/fast_solver_scaling_en.png)

<sub>Median of 3 runs. The original methods are stopped after 30 s.</sub>

Largest solvable conditions found on full pseudospheres:

| n | t | k | values | largest condition |
|---|---|---|---|---|
| 2 | 1 | 1 | 2 | 5 of 8 facets |
| 3 | 1 | 1 | 2 | 12 of 16 |
| 4 | 1 | 1 | 2 | 27 of 32 |
| 2 | 1 | 1 | 3 | 12 of 27 |
| 2 | 2 | 2 | 3 | 21 of 27 |
| 3 | 2 | 2 | 3 | 69 of 81 |

`tests/check_fast_solver.py` compares the fast solver with the original one: every condition for n = 2 with 2 values, then random conditions. Cases where the original takes more than a second are skipped and counted in the output. `tests/check_all_maximal.py` compares the lists of maximal conditions with a brute-force enumeration of all subsets.

## Running it

```bash
# is this instance solvable? (fast solver)
python3 main.py --mode solve -n 7 -t 2 -k 1 -v 4

# compare the naive search, the optimised search and the fast solver (writes a JSON report in json_logs/)
python3 main.py --mode compare -n 2 -t 1 -k 1

# list every maximal solvable condition (written to json_logs/, see also --limit)
python3 main.py --mode maximal -n 2 -t 1 -k 1 -v 2

# find only one largest solvable condition
python3 main.py --mode largest -n 2 -t 1 -k 1 -v 2

# benchmarks and plots
python3 tests/run_custom_tests.py
python3 tests/benchmark_fast_solver.py
python3 tests/draw_difference.py

# check the fast solver against the original one
python3 tests/check_fast_solver.py
python3 tests/check_all_maximal.py
```

`-n` is the dimension (n = 2 means 3 processes), `-t` the number of crashes tolerated, `-k` the number of values allowed, and `-v` the number of input values (n + 1 by default).

## Report

The internship report, revised in December 2026 with a section on the fast solver and its proofs: [English](report/report_en.pdf), [French](report/rapport_fr.pdf). The LaTeX sources are in `report/`; compile with XeLaTeX or Tectonic.

## Code map

`graphify-out/` holds a knowledge graph of the code and this README, built with graphify. Open `graphify-out/graph.html` in a browser to explore it; `graphify-out/GRAPH_REPORT.md` is the summary.
