# solvers/fast_solver.py
"""
Résolution du k-set agreement sans backtracking quand la structure le permet.

Hypothèse : toutes les facettes de K ont la même taille n+1 (un sommet par processus).

  k > t       toujours soluble : une chaîne de U(t, n, K) a au plus t+1 <= k vues.
  k = 1       une chaîne est monochrome, donc chaque composante connexe de U l'est.
              Soluble ssi les domaines de chaque composante ont une valeur commune.
              Union-find, O(F * C(n+1, t)) au lieu de O(D^|V(U)|).
  2 <= k <= t recherche avec propagation (exponentielle dans le pire cas).
"""
import itertools
from collections import defaultdict, deque


def _facets(condition):
    facets = list(dict.fromkeys(frozenset(f) for f in condition))
    if len({len(f) for f in facets}) > 1:
        raise ValueError("Toutes les facettes doivent avoir la même taille")
    return facets


def _values(view):
    return frozenset(val for _, val in view)


# --------------------------------------------------------------------------
# k = 1 : composantes connexes
# --------------------------------------------------------------------------
def consensus_components(condition, t):
    """
    Liste de (facettes, valeurs communes), une entrée par composante connexe de U.

    Toute vue contient une vue minimale (n+1-t sommets) : relier chaque facette à
    ses vues minimales suffit pour la connexité ET pour l'intersection des domaines.
    """
    facets = _facets(condition)
    parent = list(range(len(facets)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    owner, allowed = {}, []
    for i, facet in enumerate(facets):
        common = _values(facet)
        for view in itertools.combinations(sorted(facet), len(facet) - t):
            common &= _values(view)
            j = owner.setdefault(view, i)
            parent[find(i)] = find(j)
        allowed.append(common)

    groups = defaultdict(list)
    for i in range(len(facets)):
        groups[find(i)].append(i)
    return [([facets[i] for i in g], frozenset.intersection(*(allowed[i] for i in g)))
            for g in groups.values()]


def count_consensus_solutions(condition, t):
    """Nombre exact de fonctions delta valides pour k = 1, sans les énumérer."""
    total = 1
    for _, common in consensus_components(condition, t):
        total *= len(common)
    return total


# --------------------------------------------------------------------------
# 2 <= k <= t : recherche avec propagation
# --------------------------------------------------------------------------
def _solve_csp(facets, t, k):
    index, domains, chains = {}, [], set()

    def var(view):
        if view not in index:
            index[view] = len(domains)
            domains.append(_values(view))
        return index[view]

    for facet in facets:
        # Une chaîne maximale = une vue minimale + l'ordre d'ajout des t autres sommets
        for added in itertools.permutations(facet, t):
            view = facet - set(added)
            chain = [var(view)]
            for vertex in added:
                view = view | {vertex}
                chain.append(var(view))
            chains.add(tuple(chain))
    chains = list(chains)
    by_var = [[] for _ in domains]
    for c, chain in enumerate(chains):
        for v in chain:
            by_var[v].append(c)
    weight = [1] * len(chains)

    def propagate(queue, trail):
        queue = deque(queue)
        while queue:
            c = queue.popleft()
            fixed = set()
            for v in chains[c]:
                if len(domains[v]) == 1:
                    fixed |= domains[v]
            if len(fixed) > k:
                weight[c] += 1
                return False
            if len(fixed) < k:
                continue
            for v in chains[c]:
                reduced = domains[v] & fixed
                if len(reduced) < len(domains[v]):
                    if not reduced:
                        weight[c] += 1
                        return False
                    trail.append((v, domains[v]))
                    domains[v] = reduced
                    if len(reduced) == 1:
                        queue.extend(by_var[v])
        return True

    def search():
        free = [v for v in range(len(domains)) if len(domains[v]) > 1]
        if not free:
            return True
        v = min(free, key=lambda x: len(domains[x]) / sum(weight[c] for c in by_var[x]))
        for val in sorted(domains[v]):
            trail = [(v, domains[v])]
            domains[v] = frozenset([val])
            if propagate(by_var[v], trail) and search():
                return True
            for u, old in reversed(trail):
                domains[u] = old
        return False

    return propagate(range(len(chains)), []) and search()


def is_solvable(condition, t, k):
    """Remplace is_condition_solvable (mêmes réponses)."""
    facets = _facets(condition)
    if not facets or k > t:
        return True
    if k == 1:
        return all(common for _, common in consensus_components(facets, t))
    return _solve_csp(facets, t, k)


# --------------------------------------------------------------------------
# Condition de taille maximale pour k = 1
# --------------------------------------------------------------------------
def _conflict_graph(facets, t):
    """
    Noeuds (facette, d) avec d présent plus de t fois ; arête si les décisions
    diffèrent et que les facettes partagent une vue. Condition soluble = stable.
    """
    nodes, by_view = [], defaultdict(list)
    for facet in facets:
        counts = defaultdict(int)
        for _, val in facet:
            counts[val] += 1
        for d in sorted(counts):
            if counts[d] > t:
                for view in itertools.combinations(sorted(facet), len(facet) - t):
                    by_view[view].append(len(nodes))
                nodes.append((facet, d))
    adj = [set() for _ in nodes]
    for group in by_view.values():
        for a, b in itertools.combinations(group, 2):
            if nodes[a][1] != nodes[b][1]:
                adj[a].add(b)
                adj[b].add(a)
    return nodes, adj


def _bipartite_stable(left, adj):
    """Stable maximum d'un graphe biparti (Hopcroft-Karp + König)."""
    match = {}
    while True:
        dist = {u: 0 for u in left if u not in match}
        queue, reachable = deque(dist), False
        while queue:
            u = queue.popleft()
            for w in adj[u]:
                nxt = match.get(w)
                if nxt is None:
                    reachable = True
                elif nxt not in dist:
                    dist[nxt] = dist[u] + 1
                    queue.append(nxt)
        if not reachable:
            break
        iters = {u: iter(adj[u]) for u in dist}
        for root in [u for u in dist if dist[u] == 0]:
            path = [(root, None)]
            while path:
                u = path[-1][0]
                for w in iters[u]:
                    nxt = match.get(w)
                    if nxt is None:
                        for x, via in reversed(path):
                            match[x], match[w] = w, x
                            w = via
                        path = []
                        break
                    if dist.get(nxt) == dist[u] + 1:
                        path.append((nxt, w))
                        break
                else:
                    dist[u] = -1
                    path.pop()
    # dist = sommets de gauche atteints par chemin alternant depuis un non couplé
    reached = set().union(*(adj[u] for u in dist)) if dist else set()
    return set(dist) | (set(range(len(adj))) - set(left) - reached)


def _general_stable(adj):
    """Stable maximum exact (branch and bound, borne par couverture en cliques)."""
    n = len(adj)
    free = [sum(1 << j for j in range(n) if j != i and j not in adj[i]) for i in range(n)]
    best = []

    def expand(chosen, cand):
        nonlocal best
        order, rest, size = [], cand, 0
        while rest:
            size += 1
            pool = rest
            while pool:
                v = (pool & -pool).bit_length() - 1
                order.append((v, size))
                rest &= ~(1 << v)
                pool &= ~(1 << v) & ~free[v]
        for v, bound in reversed(order):
            if len(chosen) + bound <= len(best):
                return
            nxt = chosen + [v]
            if len(nxt) > len(best):
                best = nxt
            expand(nxt, cand & free[v])
            cand &= ~(1 << v)

    expand([], (1 << n) - 1)
    return set(best)


def largest_consensus_condition(complex_, t):
    """
    Une condition soluble de taille maximum pour k = 1.
    2 valeurs : polynomial (graphe biparti). 3 valeurs ou plus : exact, exponentiel
    dans le pire cas.
    """
    nodes, adj = _conflict_graph(_facets(complex_), t)
    decisions = sorted({d for _, d in nodes})
    if len(decisions) <= 2:
        left = [i for i, (_, d) in enumerate(nodes) if d == decisions[0]] if nodes else []
        stable = _bipartite_stable(left, adj)
    else:
        stable = _general_stable(adj)
    return list({nodes[i][0] for i in stable})


def _insoluble_core(facets, t, k):
    """Sous-ensemble insoluble minimal : retirer n'importe quelle facette le rend soluble."""
    core, size = list(facets), max(1, len(facets) // 2)
    while True:
        i = 0
        while i < len(core):
            smaller = core[:i] + core[i + size:]
            if is_solvable(smaller, t, k):
                i += size
            else:
                core = smaller
        if size == 1:
            return frozenset(core)
        size //= 2


def _minimum_hitting_set(cores):
    """Plus petit ensemble de facettes touchant chaque noyau (branch and bound exact)."""
    best = set().union(*cores)

    def disjoint(remaining):
        used, count = set(), 0
        for core in sorted(remaining, key=len):
            if not core & used:
                used |= core
                count += 1
        return count

    def search(chosen, banned, remaining):
        nonlocal best
        if not remaining:
            if len(chosen) < len(best):
                best = set(chosen)
            return
        if len(chosen) + disjoint(remaining) >= len(best):
            return
        frequency = defaultdict(int)
        for core in remaining:
            for facet in core:
                frequency[facet] += 1
        pivot = min(remaining, key=lambda core: len(core - banned))
        tried = set()
        for facet in sorted(pivot - banned, key=lambda f: -frequency[f]):
            search(chosen | {facet}, banned | tried, [c for c in remaining if facet not in c])
            tried.add(facet)

    search(set(), set(), cores)
    return best


def largest_condition_by_cores(complex_, t, k):
    """
    Une condition soluble de taille maximum, pour k quelconque (utilisé si 2 <= k <= t).

    Par monotonie, une condition soluble évite au moins une facette de chaque noyau
    insoluble. On retire donc un plus petit ensemble touchant les noyaux connus ; si le
    reste est insoluble il fournit un nouveau noyau, sinon il est de taille maximum.
    """
    facets, cores = _facets(complex_), []
    while True:
        removed = _minimum_hitting_set(cores) if cores else set()
        kept = [f for f in facets if f not in removed]
        if is_solvable(kept, t, k):
            return kept
        # Plusieurs noyaux disjoints par tour : moins d'ensembles à recalculer
        while not is_solvable(kept, t, k):
            core = _insoluble_core(kept, t, k)
            cores.append(core)
            kept = [f for f in kept if f not in core]


def largest_condition(complex_, t, k):
    """Une condition soluble de taille maximum, avec la méthode adaptée à k et t."""
    facets = _facets(complex_)
    if k > t:
        return facets
    if k == 1:
        return largest_consensus_condition(facets, t)
    return largest_condition_by_cores(facets, t, k)
