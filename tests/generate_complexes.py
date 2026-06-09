# tests/generate_complexes.py
import json
import random
import sys
import os

# Ajout du chemin parent
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from topology.pseudosphere import generate_full_pseudosphere

def generate_benchmark_data(filename):
    test_cases = []

    print("Génération des Pseudosphères complètes...")
    # 1. Pseudosphères de n=1 à n=3 (au-delà de 3, l'espace U devient titanesque)
    for n in range(1, 4):
        processes = [f"P{i}" for i in range(n + 1)]
        values = [0, 1] # Valeurs binaires
        ps = generate_full_pseudosphere(processes, values)
        
        # Sérialisation : On convertit les sets/tuples en listes pour le JSON
        maximal_simplices = []
        for simplex in ps.maximal_simplices:
            maximal_simplices.append([list(vertex) for vertex in simplex])
            
        test_cases.append({
            "name": f"Pseudosphere n={n}",
            "n": n,
            "t": 1,
            "k": 1,
            "maximal_simplices": maximal_simplices
        })

    print("Génération des complexes aléatoires (Sous-complexes)...")
    # 2. Grands complexes aléatoires tirés d'une pseudosphère n=3 (4 processus)
    large_ps = generate_full_pseudosphere(["P0", "P1", "P2", "P3"], [0, 1])
    all_simplices = list(large_ps.maximal_simplices)
    
    # Tailles définies par le nombre de simplexes maximaux
    for size in [5, 8, 12, 16]: 
        random_simplices = random.sample(all_simplices, size)
        
        maximal_simplices = []
        for simplex in random_simplices:
            maximal_simplices.append([list(vertex) for vertex in simplex])
            
        test_cases.append({
            "name": f"Rand n=3 (Taille {size})",
            "n": 3,
            "t": 1,
            "k": 1,
            "maximal_simplices": maximal_simplices
        })

    # Sauvegarde en JSON
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(test_cases, f, indent=4)
        
    print(f"[{len(test_cases)} complexes] sauvegardés dans {filename}")

if __name__ == "__main__":
    generate_benchmark_data('tests/benchmark_complexes.json')