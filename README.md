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
| k = 1, largest solvable condition, 2 values | maximum matching in a bipartite graph | polynomial in the number of facets, for fixed t |
| k = 1, largest solvable condition, 3+ values | exact maximum independent set | exponential worst case |
| 2 ≤ k ≤ t | backtracking with propagation, insoluble cores for the largest condition | exponential worst case |

The number of facets itself grows as v^(n+1), so "polynomial" is relative to the size of the input complex.

### How it works

**k > t.** The vertices of a facet of U are nested views whose sizes go from n+1-t to n+1. That's t+1 views at most, so at most t+1 ≤ k colours: no colouring can break the rule.

**k = 1.** Every facet of U must have a single colour, so two views in the same connected component always share their colour. A component can be coloured exactly when its views have a value in common, and components are independent. One union-find pass over the facets decides the instance. The product of the numbers of common values gives the exact number of solutions without listing them.

**Largest condition, k = 1.** A facet can decide d only if d appears more than t times in it: otherwise the t processes holding d could crash, and the survivors would never have seen d. Build a graph with one node per possible pair (facet, d), and an edge between two nodes that share a view but decide differently. Solvable conditions are exactly the independent sets of this graph. With two values it is bipartite, so König's theorem gives a maximum independent set from a maximum matching.

**2 ≤ k ≤ t.** As soon as a facet of U has k colours, its other vertices are restricted to those colours. For the largest condition, the solver extracts minimal insoluble cores and removes a minimum set of facets hitting all of them, instead of trying every subset.

### Results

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

`tests/check_fast_solver.py` compares the fast solver with the original one: every condition for n = 2 with 2 values, then random conditions. Cases where the original takes more than a second are skipped and counted in the output.

## Running it

```bash
# is this instance solvable? (fast solver)
python3 main.py --mode solve -n 7 -t 2 -k 1 -v 4

# compare the naive search, the optimised search and the fast solver (writes a JSON report in json_logs/)
python3 main.py --mode compare -n 2 -t 1 -k 1

# find a largest solvable condition (writes the facets kept in json_logs/)
python3 main.py --mode maximal -n 2 -t 1 -k 1 -v 2

# benchmarks and plots
python3 tests/run_custom_tests.py
python3 tests/benchmark_fast_solver.py

# check the fast solver against the original one
python3 tests/check_fast_solver.py
```

`-n` is the dimension (n = 2 means 3 processes), `-t` the number of crashes tolerated, `-k` the number of values allowed, and `-v` the number of input values (n + 1 by default).

## Report

The internship report, revised in December 2026 with a section on the fast solver and its proofs: [English](report/report_en.pdf), [French](report/rapport_fr.pdf). The LaTeX sources are in `report/`; compile with XeLaTeX or Tectonic.

## Code map

`graphify-out/` holds a knowledge graph of the code and this README, built with graphify. Open `graphify-out/graph.html` in a browser to explore it; `graphify-out/GRAPH_REPORT.md` is the summary.
