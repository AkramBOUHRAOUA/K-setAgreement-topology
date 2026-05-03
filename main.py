# main.py
import argparse
from explore.run_stochastic import run_monte_carlo
from explore.run_deterministic import run_exhaustive

def main():
    parser = argparse.ArgumentParser(description="Exploration Topologique - k-set Agreement")
    parser.add_argument('--mode', choices=['random', 'exhaustive'], required=True, help="Mode d'exploration")
    parser.add_argument('-n', type=int, default=2, help="Nombre de processus")
    parser.add_argument('-t', type=int, default=1, help="Tolérance aux crashs (t)")
    parser.add_argument('-k', type=int, default=1, help="Niveau d'accord (k)")
    parser.add_argument('--timeout', type=int, default=120, help="Temps max en secondes")
    parser.add_argument('--trials', type=int, default=5000, help="Nombre d'essais (mode random)")
    
    args = parser.parse_args()
    
    # Construction dynamique de la liste des processus (ex: 'P0', 'P1', 'P2' pour n=2)
    processes = [f"P{i}" for i in range(args.n + 1)]
    # Liste des valeurs de base (ex: 0, 1 pour n=2)
    values = list(range(args.n))
    
    if args.mode == 'random':
        results = run_monte_carlo(
            processes, values, args.t, args.k, 
            max_trials=args.trials, max_time_sec=args.timeout
        )
    elif args.mode == 'exhaustive':
        results = run_exhaustive(
            processes, values, args.t, args.k, 
            max_time_sec=args.timeout
        )
        
    print(f"\nFin de l'exécution. {len(results)} résultats sauvegardés dans json_logs/")

if __name__ == "__main__":
    main()