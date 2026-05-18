# Geometric Resolution of the k-Set Agreement

This project proposes a topological modeling of distributed algorithms, specifically for the $k$-Set Agreement problem in the presence of crash failures. The codebase allows for modeling executions as simplicial complexes and exploring the conditions for geometric resolution.

## Project Architecture

The code is modularly structured, separating the topological generation from the algorithmic exploration:

- `src/S_gen.py`: Generation of initial configurations (Full pseudospheres and custom subcomplexes).
- `src/U_gen.py`: Computation of the uncertainty complex $\mathcal{U}$ by applying $t$ crashes to the processes.
- `src/tree_gen.py`: Legacy mathematical derivation tree for full visual extraction and domain definition.
- `src/solver.py`: High-performance backtracking solver using Minimum Remaining Values (MRV) heuristic to validate simplicial maps.
- `src/utils/complexity.py`: Mathematical utility to compute the exact theoretical upper bound of the search space based on view domains.
- `explore/run_stochastic.py`: Monte-Carlo based exploration pipeline to discover calculability frontiers.
- `explore/run_deterministic.py`: Exhaustive search pipeline using combinatorial facet removal to guarantee finding maximal conditions.
- `graph/tree_drawer.py`: Visual rendering tool generating an execution graph in PNG format (via Graphviz).
- `main.py`: Main CLI orchestrator used to run simulations with specific timeout constraints.
- `tests/`: Independent test scripts to validate each mathematical component.

## What has been done

1. **Input Modeling:** Ability to generate any starting subcomplex by defining the allowed values for each process (the $K$ conditions).
2. **Fault Topology:** A recursive algorithm (DFS) capable of extracting all surviving local views and building the strict inclusion chains (the maximal facets of $\mathcal{U}$).
3. **Optimized Derivation Engine (Backtracking):** Replaced the in-memory tree generation with a memory-efficient backtracking solver (`solver.py`). It tests value assignments, prunes invalid branches via the $\Delta$ rule and simplicial constraints, and instantly counts valid paths (`OK`) vs topological impossibilities (`-1`).
4. **Dual Exploration Pipeline:** Implemented both Stochastic (random facet sampling) and Deterministic (exhaustive combinatorics) exploration modes to map the calculability frontier under a strict 2-minute CPU constraint.
5. **Visualization:** Creation of a clear visual rendering with generation labels dynamically annotated on the side.
6. **Complexity Profiling:** Added a `complexity` mode and a `nodes_visited` tracker within the solver to mathematically quantify the search space reduction. It dynamically calculates the theoretical combinatorial bound vs actual evaluated nodes.

## What remains to be done

- **Topological Analysis of "BINGOs":** Compare the raw outputs (JSON logs) of the maximal conditions found by the pipeline against the theoretical $K_1$ and $K_2$ conditions from the literature.
- **Limit analysis:** Test the limits of the derivation engine with larger complexes (e.g., $n=3$, 4 values) to evaluate the new bounds of our combinatorial complexity.
- **Automated Data Processing:** Write an `analyze_results.py` script to parse the output JSONs and extract statistical patterns from the retained/removed facets.

## How to use

Make sure you have Python and Graphviz installed on your machine. Run the main orchestrator to start the exploration:

```bash
# Example 1: Run deterministic exploration for 3 processes (n=2), 1 crash, 1-set agreement
python main.py --mode exhaustive -n 2 -t 1 -k 1 --timeout 120

# Example 2: Test the theoretical search space complexity vs actual variables
python main.py --mode complexity -n 2 -t 1
```
## Resolved Problems

* **Problem 1 (Combinatorial Explosion on large views):** Initially, running `tree_gen.py` for the complex $[A,B,C]$ and values $[0,1,2]$ created $54$ variables and an enormous tree that could not be displayed or kept in memory.
  * **Resolution:** The introduction of `solver.py` abandons building the tree object in memory. Instead, it transverses the possibilities via **Depth-First Search (DFS) backtracking**, pruning branches early and only returning the `OK` and `-1` leaf counts. We also integrated the **MRV (Minimum Remaining Values)** heuristic to force early conflicts, dramatically reducing execution time.

* **Problem 2 (Quantifying the actual Search Space vs Theoretical Bound):** It was necessary to formally prove that the solver does not compute the naïve maximum of combinations (e.g., $3^{54}$).
  * **Resolution:** Implemented a theoretical bounds calculator (`src/utils/complexity.py`) using the Cartesian product of actual domain sizes ($\Delta$ rule), alongside a `nodes_visited` internal counter inside the backtracking engine. This proves that thanks to early topological pruning and the MRV heuristic, the CPU only evaluates a microscopic fraction of the theoretical search space before raising a conflict or validating a map.