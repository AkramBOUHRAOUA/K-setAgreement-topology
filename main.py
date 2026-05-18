# main.py
import argparse

from explore.run_stochastic import run_monte_carlo
from explore.run_deterministic import run_exhaustive
from src.S_gen import generate_full_pseudosphere
from src.U_gen import generate_U
from src.solver import get_all_vertices
from src.utils.complexity import calculate_theoretical_search_space, format_large_number

#def main():
#    parser = argparse.ArgumentParser(description="Exploration Topologique - k-set Agreement")
#    parser.add_argument('--mode', choices=['random', 'exhaustive'], required=True, help="Mode d'exploration")
#    parser.add_argument('-n', type=int, default=2, help="Nombre de processus")
#    parser.add_argument('-t', type=int, default=1, help="Tolérance aux crashs (t)")
#    parser.add_argument('-k', type=int, default=1, help="Niveau d'accord (k)")
#    parser.add_argument('--timeout', type=int, default=120, help="Temps max en secondes")
#    parser.add_argument('--trials', type=int, default=5000, help="Nombre d'essais (mode random)")
#    
#    args = parser.parse_args()
#    
#    # Construction dynamique de la liste des processus (ex: 'P0', 'P1', 'P2' pour n=2)
#    processes = [f"P{i}" for i in range(args.n + 1)]
#    # Liste des valeurs de base (ex: 0, 1 pour n=2)
#    values = list(range(args.n))
#    
#    if args.mode == 'random':
#        results = run_monte_carlo(
#            processes, values, args.t, args.k, 
#            max_trials=args.trials, max_time_sec=args.timeout
#        )
#    elif args.mode == 'exhaustive':
#        results = run_exhaustive(
#            processes, values, args.t, args.k, 
#            max_time_sec=args.timeout
#        )
#        
#    print(f"\nFin de l'exécution. {len(results)} résultats sauvegardés dans json_logs/")




def main():
    parser = argparse.ArgumentParser(description="Exploration Topologique - k-set Agreement")
    parser.add_argument('--mode', choices=['random', 'exhaustive', 'complexity'], required=True, help="Mode d'exploration")
    parser.add_argument('-n', type=int, default=2, help="Dimension topologique (Processus - 1)")
    parser.add_argument('-t', type=int, default=1, help="Tolérance aux crashs (t)")
    parser.add_argument('-k', type=int, default=1, help="Niveau d'accord (k)")
    parser.add_argument('--timeout', type=int, default=120, help="Temps max en secondes")
    parser.add_argument('--trials', type=int, default=5000, help="Nombre d'essais (mode random)")
    
    args = parser.parse_args()
    
    # Construction dynamique des processus (ex: 'P0', 'P1', 'P2' pour n=2)
    processes = [f"P{i}" for i in range(args.n + 1)]
    
    # Pour n=2, on met 3 valeurs (0, 1, 2) pour tester la pleine dimension de la pseudosphère
    values = list(range(args.n + 1)) 
    
    if args.mode == 'complexity':
        print(f"=== TEST DE COMPLEXITÉ THÉORIQUE ===")
        print(f"Paramètres : n={args.n} ({len(processes)} processus), t={args.t}")
        print(f"Valeurs d'entrée possibles : {values}")
        
        # 1. Génération
        ps = generate_full_pseudosphere(values, processes)
        print(f"[*] Pseudosphère complète : {len(ps)} facettes maximaux.")
        
        U_complex = generate_U(ps, len(processes), args.t)
        
        # 2. Extraction des variables
        vertices = get_all_vertices(U_complex)
        print(f"[*] Nombre de variables à colorier (sommets dans U) : {len(vertices)}")
        
        # 3. Calcul
        paths = calculate_theoretical_search_space(vertices)
        
        print(f"\n[!] Espace de recherche brut (Produit de tous les domaines) :")
        print(f"    -> {paths} chemins théoriques possibles")
        print(f"    -> Soit {format_large_number(paths)}")
        
        # Petit clin d'oeil mathématique
        if len(vertices) == 54 and paths == (3**54):
            print("\n[+] BINGO MATHÉMATIQUE ! C'est exactement 3^54.")
        
    elif args.mode == 'random':
        results = run_monte_carlo(processes, values, args.t, args.k, max_trials=args.trials, max_time_sec=args.timeout)
        print(f"\nFin de l'exécution. {len(results)} résultats sauvegardés.")
        
    elif args.mode == 'exhaustive':
        results = run_exhaustive(processes, values, args.t, args.k, max_time_sec=args.timeout)
        print(f"\nFin de l'exécution. {len(results)} résultats sauvegardés.")

if __name__ == "__main__":
    main()