# k-set agreement, the geometric way

Code from my research internship at the LIS lab (Aix-Marseille University, April to June 2026). It looks for solutions to the k-set agreement problem in distributed systems where some processes can crash, using the topological model where the problem becomes a question about simplicial complexes.

![Solving time against complex size, log scale](tests/outputs/complexity_graph.png)

<sub>Average solving time as the input complex grows (n=2, t=1, k=1, log scale). Red: brute force. Orange: naive backtracking. Green: the ordering described below.</sub>

## The problem in a few lines

In a distributed system, processes don't share memory or a clock and can crash at any time. The classic consensus problem asks all of them to agree on one value, and the FLP theorem says that's impossible as soon as a single process may crash. k-set agreement relaxes it: n processes each propose a value, up to t of them may crash, and the survivors must decide on values such that at most k different values are decided overall.

The topological approach turns this into geometry:

- the **input complex** (a pseudosphere) describes every possible starting configuration; each vertex is a pair (process, value)
- the **protocol complex** U(t, n, K) describes every state the system can reach after messages and crashes
- the task can be solved exactly when there's a colouring of the vertices of U, respecting what each process has seen, that never uses more than k colours on any facet

So solving an instance means searching for such a colouring. That's a constraint satisfaction problem, and it blows up very quickly.

## What I changed

The code I started from was a set of scripts built on lists of frozensets, with a naive backtracking search that stopped at the first solution. I rewrote it into:

- `core/`: `Simplex` and `SimplicialComplex` classes that keep the complex consistent (inclusion, maximal faces, dimension) every time something is added
- `topology/`: building the pseudosphere and the protocol complex
- `solvers/`: the backtracking search, the variable ordering, and the search for maximal solvable conditions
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

The worst case is still exponential (the problem is NP-complete), but in practice conflicts are detected at a depth bounded by the size of a facet rather than the size of the whole complex, and the running time stays almost flat on the instances I tested while the naive version explodes. The plots are generated in `tests/outputs/`.

## Running it

```bash
# compare the naive and the optimised search (writes a JSON report in json_logs/)
python3 main.py --mode compare -n 2 -t 1 -k 1

# search for the maximal solvable conditions with the optimised search
python3 main.py --mode maximal -n 2 -t 1 -k 1

# benchmarks and plots
python3 tests/run_custom_tests.py
```

`-n` is the dimension (n = 2 means 3 processes), `-t` the number of crashes tolerated, `-k` the number of values allowed, and `-v` the number of input values (n + 1 by default).
