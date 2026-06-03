# topology/protocol_complex.py
import itertools
from core.simplex import Simplex
from core.simplicial_complex import SimplicialComplex

def generate_u_complex(initial_complex: SimplicialComplex, t: int):
    """
    Génère le complexe d'incertitude U(t, n, Ps) à partir d'un complexe initial.
    
    :param initial_complex: Le SimplicialComplex de départ.
    :param t: Le nombre de crashs tolérés.
    """
    u_complex = SimplicialComplex()
    
    for initial_simplex in initial_complex:
        # Le nombre de processus initiaux est simplement la taille de la facette
        n_processes = len(initial_simplex)
        min_survivors = n_processes - t  # Équivalent à ton n - t
        
        # 1. Extraire toutes les vues locales valides (celles qui survivent aux crashs)
        valid_views = []
        for size in range(min_survivors, n_processes + 1):
            for combo in itertools.combinations(initial_simplex, size):
                # Chaque vue est elle-même un simplexe
                valid_views.append(Simplex(combo))
                
        # 2. Construire les chaînes d'inclusion avec ton algorithme DFS
        def dfs(current_chain):
            last_view = current_chain[-1]
            chain_extended = False
            
            for view in valid_views:
                # Si la nouvelle vue est strictement plus grande ET contient la dernière vue
                if len(view) > len(last_view) and last_view.issubset(view):
                    # On crée une nouvelle liste pour la chaîne et on continue l'exploration
                    dfs(current_chain + [view])
                    chain_extended = True
            
            # Si on ne peut plus étendre la chaîne, on a trouvé une facette maximale pour U
            if not chain_extended:
                # Les sommets de ce nouveau simplexe SONT les vues (qui sont des simplexes)
                u_complex.add_simplex(Simplex(current_chain))

        # 3. Lancer le DFS depuis les plus petites vues possibles
        for view in valid_views:
            if len(view) == min_survivors:
                dfs([view])
                
    return u_complex