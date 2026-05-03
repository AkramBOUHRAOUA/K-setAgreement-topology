# Geometric Resolution of the k-Set Agreement

This project proposes a topological modeling of distributed algorithms, specifically for the $k$-Set Agreement problem in the presence of crash failures. The codebase allows for modeling executions as simplicial complexes and exploring the conditions for geometric resolution.

##  Project Architecture

The code is modularly structured, with each file having a strict mathematical responsibility:

* `src/S_gen.py`: Generation of initial configurations (Full pseudospheres and custom subcomplexes).
* `src/U_gen.py`: Computation of the uncertainty complex $\mathcal{U}$ by applying $t$ crashes to the processes.
* `src/tree_gen.py`: Construction of the mathematical derivation tree (strict verification of the $\Delta$ rule and the simplicial condition on facets).
* `src/json_exporter.py`: Saving generated trees for later analysis.
* `graph/tree_drawer.py`: Visual rendering tool generating an execution graph in PNG format (via Graphviz).
* `main.py`: Main orchestrator used to run a complete simulation.
* `tests/`: Independent test scripts to validate each mathematical component.

## What has been done

1. **Input Modeling:** Ability to generate any starting subcomplex by defining the allowed values for each process (the $K$ conditions).
2. **Fault Topology:** A recursive algorithm (DFS) capable of extracting all surviving local views and building the strict inclusion chains (the maximal facets of $\mathcal{U}$).
3. **Derivation Engine:** An exploration algorithm that tests value assignments to processes. It prunes invalid branches if a decision violates the view domain ($\Delta$ rule) or tears the geometry apart (non-simplicial condition).
4. **Visualization:** Creation of a clear visual rendering with generation labels dynamically annotated on the side.

## What remains to be done

* **Search for maximal conditions:** Use this pipeline to test different starting combinations and mathematically identify the maximal input conditions that allow the resolution of the $k$-Set Agreement for a given $t$ and $n$.
* **Limit analysis:** Test the limits of the derivation engine with larger complexes (e.g., 4 processes, 4 values) to evaluate the combinatorial complexity.
* **Test automation:** Create a loop that automatically tests a wide variety of subcomplexes and saves only those that return a 100% valid ("OK") tree.

## How to use

Make sure you have Python and Graphviz installed on your machine.

1. Configure the input variables (processes, values, $t$, $k$) at the top of the `main.py` file.
2. Run the simulation:
   ```bash
   python main.py

## Problem 1 :
* **tree gen for the complex [A,B,C] and values [0,1,2]:** here we see that we have 3 different values for 54 variables so we can't display all the cases