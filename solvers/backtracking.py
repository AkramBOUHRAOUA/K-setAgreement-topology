# solvers/backtracking.py

class BacktrackingSolver:
    def __init__(self, u_complex, k):
        self.u_complex = u_complex
        self.k = k
        self.stats = {'OK': 0, '-1': 0, 'total_Branches': 0}
        self.limit_reached = False

    def get_domain(self, vertex):
        """
        Règle Delta : Extrait le domaine valide pour un sommet.
        Un processus ne peut décider qu'une valeur qu'il a vue.
        """
        return {val for proc, val in vertex}

    def is_simplicial(self, current_assignment):
        """
        Vérifie si la coloration actuelle déchire la géométrie.
        Renvoie False si une facette contient plus de k valeurs distinctes.
        """
        for facet in self.u_complex: # Parcourt les facettes maximales
            distinct_values = set()
            for vertex in facet:
                if vertex in current_assignment:
                    distinct_values.add(current_assignment[vertex])
            
            # Si on dépasse k couleurs sur une même facette, la topologie est brisée
            if len(distinct_values) > self.k:
                return False
                
        return True
    def has_solution(self, vertices, current_assignment=None, v_idx=0):
        """
        Version rapide de l'exploration : s'arrête et renvoie True dès 
        qu'une seule fonction simpliciale valide est trouvée.
        """
        if current_assignment is None:
            current_assignment = {}

        # Succès immédiat
        if v_idx == len(vertices):
            return True

        current_vertex = vertices[v_idx]
        domain = self.get_domain(current_vertex)
        
        for val in domain:
            current_assignment[current_vertex] = val
            
            if self.is_simplicial(current_assignment):
                # Si la sous-branche trouve une solution, on remonte le True en cascade
                if self.has_solution(vertices, current_assignment, v_idx + 1):
                    return True
                    
            del current_assignment[current_vertex]
            
        # Impasse
        return False

    def solve_exhaustive(self, ordered_vertices, max_branches=None):
        """
        Lance l'exploration exhaustive avec élagage.
        :param max_branches: Limite de sécurité pour éviter le calcul infini.
        """
        self.stats = {'OK': 0, '-1': 0, 'total_Branches': 0}
        self.limit_reached = False
        self.max_branches = max_branches
        
        self._backtrack({}, ordered_vertices, 0)
        
        # Si on a coupé à cause de la limite, on l'indique dans les stats
        self.stats['limit_reached'] = self.limit_reached
        return self.stats

    def _backtrack(self, current_assignment, vertices, v_idx):
        # Sécurité : Arrêt forcé si on dépasse la limite fixée
        if self.max_branches and self.stats['total_Branches'] >= self.max_branches:
            self.limit_reached = True
            return

        # SUCCÈS : on a colorié tous les sommets
        if v_idx == len(vertices):
            self.stats['OK'] += 1
            return

        current_vertex = vertices[v_idx]
        domain = self.get_domain(current_vertex)
        
        for val in domain:
            if self.limit_reached:
                break

            self.stats['total_Branches'] += 1
            current_assignment[current_vertex] = val
            
            if self.is_simplicial(current_assignment):
                self._backtrack(current_assignment, vertices, v_idx + 1)
            else:
                self.stats['-1'] += 1
                
            del current_assignment[current_vertex]