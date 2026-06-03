# tests/true_brute_force.py

class TrueBruteForceSolver:
    def __init__(self, u_complex, k):
        self.u_complex = u_complex
        self.k = k
        self.stats = {'OK': 0, '-1': 0, 'total_Branches': 0}

    def get_domain(self, vertex):
        return {val for proc, val in vertex}

    def is_simplicial(self, current_assignment):
        for facet in self.u_complex.maximal_simplices:
            distinct_values = set()
            for v in facet:
                if v in current_assignment:
                    distinct_values.add(current_assignment[v])
            if len(distinct_values) > self.k:
                return False
        return True

    def solve(self, vertices):
        self.stats = {'OK': 0, '-1': 0, 'total_Branches': 0}
        self._explore({}, vertices, 0)
        return self.stats

    def _explore(self, current_assignment, vertices, v_idx):
        # Condition d'arrêt : on a colorié TOUT le graphe
        if v_idx == len(vertices):
            # C'est seulement ici qu'on vérifie si la topologie est respectée !
            if self.is_simplicial(current_assignment):
                self.stats['OK'] += 1
            else:
                self.stats['-1'] += 1
            return

        current_vertex = vertices[v_idx]
        domain = self.get_domain(current_vertex)
        
        for val in domain:
            self.stats['total_Branches'] += 1 
            
            # On fait le choix et on avance AVEUGLEMENT
            current_assignment[current_vertex] = val
            self._explore(current_assignment, vertices, v_idx + 1)
            
            del current_assignment[current_vertex]