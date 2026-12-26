# topology/pseudosphere.py
import itertools
from core.simplex import Simplex
from core.simplicial_complex import SimplicialComplex

def normalize_value_list(possible_values):
    """
    S'assure que chaque élément de la liste est un itérable.
    Exemple: [[0, 1], 2, 3] -> [[0, 1], [2], [3]]
    """
    normalized = []
    for val in possible_values:
        if isinstance(val, (list, tuple, set)):
            normalized.append(val)
        else:
            normalized.append([val])
    return normalized

def generate_full_pseudosphere(processes, possible_values):
    """
    Génère la pseudosphère complète Ps(I) = I x Pi.
    Chaque processus peut proposer n'importe quelle valeur de la liste.
    """
    pseudosphere = SimplicialComplex()
    
    # Génère toutes les combinaisons possibles de valeurs
    all_combinations = itertools.product(possible_values, repeat=len(processes))
    
    for combination in all_combinations:
        # Création du simplexe : ensemble de tuples (processus, valeur)
        vertices = tuple(zip(processes, combination))
        pseudosphere.add_simplex(Simplex(vertices))
        
    return pseudosphere

def pseudosphere_facets(processes, possible_values):
    """
    Facettes de la pseudosphère complète, sous forme de liste.
    Elles ont toutes la même taille : aucun test d'inclusion n'est nécessaire,
    contrairement à SimplicialComplex.add_simplex (quadratique).
    """
    return [Simplex(zip(processes, combination))
            for combination in itertools.product(possible_values, repeat=len(processes))]

def generate_custom_subcomplex(processes, possible_values_per_process):
    """
    Génère un sous-complexe restreint (une Condition K spécifique).
    Chaque processus a sa propre liste de valeurs autorisées.
    """
    custom_complex = SimplicialComplex()
    normalized_values = normalize_value_list(possible_values_per_process)
    
    all_combinations = itertools.product(*normalized_values)
    
    for combination in all_combinations:
        vertices = tuple(zip(processes, combination))
        custom_complex.add_simplex(Simplex(vertices))
        
    return custom_complex