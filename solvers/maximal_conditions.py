# solvers/maximal_conditions.py

from core.simplicial_complex import SimplicialComplex
from topology.protocol_complex import generate_u_complex
from solvers.ordering import get_optimized_order
from solvers.backtracking import BacktrackingSolver

def is_condition_solvable(condition_simplices, t, k):
    """
    Fonction utilitaire qui construit la géométrie et teste la solubilité d'une condition.
    """
    if not condition_simplices:
        return True # Un ensemble vide est toujours trivialement soluble
        
    # 1. Construire le complexe K (la condition)
    K = SimplicialComplex(condition_simplices)
    
    # 2. Construire U(t, n, K)
    u_complex = generate_u_complex(K, t)
    
    # 3. Préparer l'optimisation
    ordered_vertices = get_optimized_order(u_complex)
    
    # 4. Tester la solubilité rapidement (Fast-fail)
    solver = BacktrackingSolver(u_complex, k)
    return solver.has_solution(ordered_vertices)

def find_all_maximal_conditions(pseudosphere, t, k):
    """
    Énumère toutes les conditions maximales K pour le k-set agreement.
    Utilise un parcours en profondeur (DFS) basé sur les sous-ensembles.
    """
    all_simplices = list(pseudosphere.maximal_simplices)
    maximal_conditions = []
    
    def explore(current_k_simplices, start_index):
        # On part du principe que c'est maximal jusqu'à preuve du contraire
        is_branch_maximal = True
        
        # On essaie d'ajouter les simplexes restants
        for i in range(start_index, len(all_simplices)):
            sigma = all_simplices[i]
            test_condition = current_k_simplices + [sigma]
            
            # Si l'ajout de sigma garde le problème soluble
            if is_condition_solvable(test_condition, t, k):
                is_branch_maximal = False
                # On descend dans l'arbre avec ce nouveau simplex intégré
                explore(test_condition, i + 1)
        
        # Si on n'a pu ajouter AUCUN des candidats restants vers le bas, 
        # il faut vérifier que c'est une VRAIE condition maximale globale.
        # (Pour éviter d'enregistrer des sous-ensembles de conditions déjà trouvées)
        if is_branch_maximal:
            really_maximal = True
            for sigma in all_simplices:
                if sigma not in current_k_simplices:
                    # Si un seul simplex externe peut être ajouté sans casser la solubilité,
                    # alors current_k_simplices n'est pas maximal.
                    if is_condition_solvable(current_k_simplices + [sigma], t, k):
                        really_maximal = False
                        break
            
            if really_maximal:
                maximal_conditions.append(current_k_simplices)
                print(f"[+] Condition maximale trouvée avec {len(current_k_simplices)} simplexes !")

    # On lance la recherche en partant d'une condition vide
    print(f"Lancement de la recherche de conditions maximales sur {len(all_simplices)} simplexes de base...")
    explore([], 0)
    
    return maximal_conditions