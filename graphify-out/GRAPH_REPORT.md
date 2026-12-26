# Graph Report - k-set-agreement  (2026-12-26)

## Corpus Check
- 34 files · ~108,050 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 1 file(s) not represented in the graph (top: (none) 1)

## Summary
- 202 nodes · 534 edges · 13 communities
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 35 edges (avg confidence: 0.91)
- Token cost: about 60,800 tokens in total (one extraction agent, input/output split not reported)

## Community Hubs (Navigation)
- Simplicial Complex Core
- Backtracking Solver
- Orderings and Top-Down Search
- Data Export and 3D Drawing
- Fast Solver Benchmark
- Conflict Graph and Matching
- Command Line and Results
- Connected Components (k=1)
- Insoluble Cores (k>=2)
- Tree Drawing
- Theory Concepts
- Derivation Tree Builder
- CSP Propagation

## God Nodes (most connected - your core abstractions)
1. `SimplicialComplex` - 24 edges
2. `BacktrackingSolver` - 21 edges
3. `Simplex` - 20 edges
4. `generate_u_complex()` - 20 edges
5. `generate_full_pseudosphere()` - 19 edges
6. `main()` - 18 edges
7. `get_optimized_order()` - 17 edges
8. `run_tests_and_benchmark()` - 13 edges
9. `is_solvable()` - 12 edges
10. `is_condition_solvable()` - 12 edges

## Surprising Connections (you probably didn't know these)
- `count_consensus_solutions()` --implements--> `Exact Solution Count Without Enumeration`  [INFERRED]
  solvers/fast_solver.py → README.md
- `_solve_csp()` --implements--> `Backtracking with Propagation (2 <= k <= t)`  [INFERRED]
  solvers/fast_solver.py → README.md
- `generate_full_pseudosphere()` --implements--> `Input Complex (Pseudosphere)`  [INFERRED]
  topology/pseudosphere.py → README.md
- `is_solvable()` --implements--> `Trivial Case k > t (Always Solvable)`  [INFERRED]
  solvers/fast_solver.py → README.md
- `largest_consensus_condition()` --implements--> `Largest Solvable Condition`  [INFERRED]
  solvers/fast_solver.py → README.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Fast solver: method chosen from k and t** — readme_fast_solver, readme_trivial_case_k_greater_than_t, readme_connected_components, readme_bipartite_matching, readme_maximum_independent_set, readme_backtracking_with_propagation [EXTRACTED 1.00]
- **Largest consensus condition via conflict graph** — readme_largest_solvable_condition, readme_conflict_graph, readme_maximum_independent_set, readme_bipartite_matching, readme_konig_theorem [EXTRACTED 1.00]

## Communities (13 total, 0 thin omitted)

### Community 0 - "Simplicial Complex Core"
Cohesion: 0.10
Nodes (9): Simplex, SimplicialComplex, k-set agreement, the geometric way (README), parse_complex_from_json(), parse_condition(), generate_u_complex(), dfs(), generate_custom_subcomplex() (+1 more)

### Community 1 - "Backtracking Solver"
Cohesion: 0.14
Nodes (9): Brute Force, Naive Backtracking, BacktrackingSolver, get_normal_order(), draw_charts(), run_benchmark(), run_4way_benchmark(), run_tests_and_benchmark() (+1 more)

### Community 2 - "Orderings and Top-Down Search"
Cohesion: 0.12
Nodes (10): find_maximal_conditions_by_removal(), is_condition_solvable(), get_optimized_order(), get_simplex_first_order(), get_smallest_domain_order(), top_down(), sphere(), timed() (+2 more)

### Community 3 - "Data Export and 3D Drawing"
Cohesion: 0.23
Nodes (7): draw_complexes(), get_full_pseudosphere_facets(), plot_complex(), export_conditions(), generate_benchmark_data(), generate_stress_tests(), generate_full_pseudosphere()

### Community 4 - "Fast Solver Benchmark"
Cohesion: 0.15
Nodes (7): draw(), measure(), series(), TooSlow, capped(), draw_category_charts(), generate_graph()

### Community 5 - "Conflict Graph and Matching"
Cohesion: 0.18
Nodes (9): Maximum Matching in a Bipartite Graph, Conflict Graph of (facet, d) Pairs, König's Theorem, Maximum Independent Set, _bipartite_stable(), _conflict_graph(), _general_stable(), expand() (+1 more)

### Community 6 - "Command Line and Results"
Cohesion: 0.27
Nodes (5): main(), count_consensus_solutions(), largest_condition(), pseudosphere_facets(), save_tree_to_json()

### Community 7 - "Connected Components (k=1)"
Cohesion: 0.22
Nodes (8): Backtracking with Propagation (2 <= k <= t), Connected Components of Views (Union-Find), The Fast Solver, Exact Solution Count Without Enumeration, Trivial Case k > t (Always Solvable), consensus_components(), _facets(), is_solvable()

### Community 8 - "Insoluble Cores (k>=2)"
Cohesion: 0.24
Nodes (8): Minimal Insoluble Cores, Largest Solvable Condition, Minimum Hitting Set of Facets, _insoluble_core(), largest_condition_by_cores(), _minimum_hitting_set(), disjoint(), search()

### Community 9 - "Tree Drawing"
Cohesion: 0.38
Nodes (3): draw_derivation_tree(), add_nodes(), parse_choice_key()

### Community 10 - "Theory Concepts"
Cohesion: 0.29
Nodes (6): Consensus (k = 1), FLP Theorem, k-Set Agreement, Protocol Complex U(t, n, K), Input Complex (Pseudosphere), Colouring of U with at most k colours per facet

### Community 11 - "Derivation Tree Builder"
Cohesion: 0.38
Nodes (3): build_derivation_tree(), get_domain(), is_simplicial()

### Community 12 - "CSP Propagation"
Cohesion: 0.50
Nodes (5): _solve_csp(), propagate(), search(), var(), _values()

## Knowledge Gaps
- **1 isolated node(s):** `FLP Theorem`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 61 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SimplicialComplex` connect `Simplicial Complex Core` to `Orderings and Top-Down Search`, `Data Export and 3D Drawing`?**
  _High betweenness centrality (0.113) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `generate_full_pseudosphere()` (e.g. with `.add_simplex()` and `Input Complex (Pseudosphere)`) actually correct?**
  _`generate_full_pseudosphere()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `FLP Theorem` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Simplicial Complex Core` be split into smaller, more focused modules?**
  _Cohesion score 0.10121457489878542 - nodes in this community are weakly interconnected._
- **Why does `BacktrackingSolver` connect `Backtracking Solver` to `Simplicial Complex Core`, `Orderings and Top-Down Search`, `Data Export and 3D Drawing`, `Command Line and Results`?**
  _High betweenness centrality (0.093) - this node is a cross-community bridge._
- **Should `Backtracking Solver` be split into smaller, more focused modules?**
  _Cohesion score 0.13756613756613756 - nodes in this community are weakly interconnected._
- **Why does `Simplex` connect `Simplicial Complex Core` to `Data Export and 3D Drawing`, `Command Line and Results`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._