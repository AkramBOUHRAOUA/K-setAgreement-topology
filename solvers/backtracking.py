# solvers/backtracking.py

class BacktrackingSolver:
    def __init__(self, u_complex, k):
        self.u_complex = u_complex
        self.k = k
        self.stats = {'OK': 0, '-1': 0, 'total_Branches': 0}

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

    def solve_exhaustive(self, ordered_vertices):
        """
        Lance l'exploration exhaustive avec élagage.
        :param ordered_vertices: La liste des sommets (Normal ou Optimisé).
        :return: Le dictionnaire des statistiques.
        """
        # Réinitialisation des compteurs pour chaque nouvelle exécution
        self.stats = {'OK': 0, '-1': 0, 'total_Branches': 0}
        self._backtrack({}, ordered_vertices, 0)
        return self.stats

    def _backtrack(self, current_assignment, vertices, v_idx):
        """
        Fonction récursive (DFS) construisant l'arbre de dérivation.
        """
        # SUCCÈS : on a colorié tous les sommets sans briser la topologie
        if v_idx == len(vertices):
            self.stats['OK'] += 1
            return

        current_vertex = vertices[v_idx]
        domain = self.get_domain(current_vertex)
        
        for val in domain:

            self.stats['total_Branches'] += 1
            # 1. On fait un choix
            current_assignment[current_vertex] = val
            
            # 2. Vérification topologique immédiate (Élagage)
            if self.is_simplicial(current_assignment):
                # Valide : on descend au niveau suivant dans l'arbre
                self._backtrack(current_assignment, vertices, v_idx + 1)
            else:
                # Invalide : on coupe la branche ici, on n'explore pas les enfants !
                self.stats['-1'] += 1
                
            # 3. Backtrack : on annule le choix pour tester la valeur suivante
            del current_assignment[current_vertex]