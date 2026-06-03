# 🌐 K-Set Agreement : Résolution par Topologie Algébrique

Ce dépôt contient le code et les expérimentations réalisés dans le cadre de mon stage de recherche. L'objectif principal de ce projet est de concevoir et d'implémenter des algorithmes optimisés pour énumérer les solutions au problème du **$k$-Set Agreement** dans un système distribué sujet aux pannes, en s'appuyant sur des modèles de **géométrie combinatoire** (complexes simpliciaux).

---

## 1. Le Contexte : L'Informatique Distribuée

Un **système distribué** est un ensemble d'ordinateurs (appelés *processus*) qui ne partagent ni mémoire commune ni horloge globale. Ils doivent collaborer pour accomplir une tâche en s'échangeant des messages.

La difficulté majeure de ce domaine réside dans l'**incertitude** : les messages peuvent être retardés, et surtout, les processus peuvent tomber en panne (crash) à tout moment. Concevoir un algorithme distribué, c'est concevoir des règles qui garantissent que le système continuera de fonctionner correctement même si une partie des machines s'éteint subitement.

## 2. Le Problème : $k$-Set Agreement et Tolérance aux Pannes ($t$-résilience)

Le problème fondamental en informatique distribuée est le **Consensus** : obliger toutes les machines d'un réseau à se mettre d'accord sur une unique valeur (par exemple, valider une transaction). Cependant, un théorème célèbre (le théorème FLP) prouve que le consensus strict est *impossible* dès lors qu'un seul processus peut tomber en panne.

Pour contourner cette impossibilité, on étudie le problème du **$k$-Set Agreement** :
* On dispose de $n$ processus proposant chacun une valeur initiale.
* On tolère que jusqu'à $t$ processus tombent en panne (modèle $t$-résilient).
* Les processus survivants doivent décider d'une valeur finale, avec une contrainte relâchée : le nombre total de valeurs différentes décidées par le système ne doit **pas dépasser $k$**.

## 3. La Modélisation Topologique (L'approche Géométrique)

Au lieu d'utiliser des probabilités complexes, la recherche moderne modélise ce problème sous forme de figures géométriques (Topologie Algébrique) :

1. **La Pseudosphère $\mathcal{P}s(\mathcal{I})$ :** Représente toutes les configurations initiales possibles. Chaque sommet est un couple `(processus, valeur)`.
2. **Le Complexe de Protocole $\mathcal{U}(t,n,K)$ :** Représente tous les états dans lesquels le système peut se trouver après les échanges de messages et les éventuels crashs $t$.
3. **Le Théorème Fondamental :** Le $k$-set agreement est résoluble si et seulement s'il existe une fonction valide (*coloration*) qui relie chaque sommet de $\mathcal{U}$ vers un espace restreint appelé le squelette $skel^{k-1}\mathcal{I}$. 
   * *Concrètement :* Sur n'importe quelle facette de $\mathcal{U}$, la fonction ne doit jamais attribuer plus de $k$ couleurs (valeurs) distinctes.

---

## 4. Les Avancées du Projet : De l'Ancienne à la Nouvelle Architecture

L'ancien code (basé sur des scripts indépendants et des listes de `frozensets`) posait les premières bases de la génération géométrique, mais souffrait de lenteurs majeures lors de la recherche de solutions (Backtracking naif).

Cette nouvelle architecture apporte des améliorations majeures :

* **Orienté Objet (Dossier `core/`) :** Remplacement des listes en vrac par des classes `Simplex` et `SimplicialComplex`. L'intégrité géométrique (inclusion, maximalité, dimension) est garantie mathématiquement à chaque ajout.
* **Séparation des Responsabilités :** La géométrie (`topology/`) est désormais strictement séparée de la logique de recherche (`solvers/`).
* **Algorithme de Résolution Exhaustif :** Contrairement à l'ancien code qui s'arrêtait à la première solution, le nouveau moteur explore tout l'arbre pour extraire des métriques précises (Branches explorées, Coupes).
* **L'Optimisation Topologique :** C'est le cœur du stage. Une nouvelle méthode d'exploration (Heuristique *Facet-First*) a été implémentée pour battre l'approche par force brute.

---

## 5. L'Algorithme Optimisé (Le Cœur du Stage)

L'objectif de la **Mission 1** était d'accélérer drastiquement la recherche des fonctions simpliciales. L'algorithme standard parcourait les sommets dans un ordre aléatoire (lié au hachage de Python), ce qui l'obligeait à explorer des milliers de branches inutiles avant de détecter une violation topologique.

Notre algorithme optimisé repose sur le principe algorithmique du **Fail-First** guidé par deux propriétés mathématiques du complexe :

### Explication Mathématique
1. **La contrainte $k$ est locale :** La règle qui rend une coloration invalide (dépasser $k$ couleurs) se vérifie **à l'intérieur d'une facette maximale** de $\mathcal{U}$.
2. **La restriction de domaine (Règle $\Delta$) :** Un sommet de $\mathcal{U}$ est une "vue" (un ensemble de processus ayant survécu). Plus cette vue est petite (dimension proche de $n-t$), moins le processus a "vu" de valeurs initiales. Son domaine de couleurs possibles est donc très restreint.

### Mécanique Algorithmique (L'heuristique)
Plutôt que d'explorer l'arbre de recherche au hasard, l'algorithme trie les variables à colorier de manière stratégique :
1. **Groupement par Facettes (Facet-first) :** L'algorithme ne s'éparpille pas. Il colorie tous les sommets d'une même facette avant de passer à la suivante. Cela force la contrainte des $k$ couleurs à se déclencher très tôt.
2. **Tri par Dimension (Smallest-domain) :** Au sein d'une même facette, les sommets sont triés de la plus petite dimension à la plus grande. On traite ainsi les variables les plus contraintes en premier.

### Résultats Expérimentaux (Benchmarks)
Sur un test avec 3 processus ($n=2$), $t=1$, et un consensus visé de $k=1$ :
* **Force Brute Théorique :** $3^{30}$ possibilités.
* **Algorithme Standard :** ~3000 branches explorées (temps : 0.05s).
* **Algorithme Optimisé :** **28 branches explorées** (temps : 0.0006s).

La courbe de complexité temporelle de la méthode optimisée reste plate face à l'explosion exponentielle de la méthode standard (voir les graphiques générés dans `tests/outputs/`).

---

## 6. Analyse de la Complexité Algorithmique

La recherche d'une fonction simpliciale valide se modélise comme un problème de Satisfaction de Contraintes (CSP) appliqué à un graphe topologique. Pour analyser la complexité temporelle, posons les variables structurelles suivantes :
* $|V|$ : Le nombre total de variables (cardinalité de l'ensemble des sommets de $\mathcal{U}$).
* $C$ : La taille maximale du domaine initial (nombre de valeurs/couleurs possibles).
* $F$ : Le nombre de simplexes maximaux (facettes) composant le complexe $\mathcal{U}$.
* $d_{max}$ : La taille maximale d'une facette dans $\mathcal{U}$ (le nombre maximal de sommets interconnectés, dépendant des paramètres $n$ et $t$).

L'évolution de la complexité selon les approches s'établit ainsi :

* **Génération Exhaustive (Force Brute Théorique) :**
  L'algorithme parcourt l'intégralité de l'espace des états sans stratégie d'élagage. Puisque chaque sommet $v \in V$ peut prendre jusqu'à $C$ valeurs, l'arbre de dérivation possède $C^{|V|}$ feuilles. La vérification de la validité topologique (condition $k$) ne s'effectue qu'aux feuilles et requiert un parcours des $F$ facettes. 
  **Complexité temporelle : $\mathcal{O}(C^{|V|} \times F)$.** Cette approche purement combinatoire rend le calcul impraticable en temps raisonnable dès que $|V|$ croît (phénomène d'explosion combinatoire).

* **Backtracking Standard (Élagage Naïf) :**
  En appliquant le prédicat topologique `is_simplicial` à chaque nœud de l'arbre, l'algorithme élague les branches invalides prématurément. Cependant, l'ordre d'instanciation des variables étant non-déterministe (dépendant du hachage mémoire), les couleurs sont dispersées uniformément sur le complexe. Soit $D$ la profondeur moyenne nécessaire pour accumuler plus de $k$ couleurs sur une *même* facette et générer un conflit : l'algorithme génère un arbre de taille effective $\mathcal{O}(C^{D})$. Bien que $D < |V|$, $D$ croît de manière proportionnelle à la taille globale du complexe. 
  La complexité théorique dans le pire des cas reste bornée par **$\mathcal{O}(C^{|V|} \times F)$**, et la complexité pratique observée demeure dominée par une fonction fortement exponentielle.

* **Heuristique Topologique (Algorithme Optimisé) :**
  L'introduction de l'heuristique (tri *Facet-first* couplé au *Smallest-domain*) modifie radicalement la forme de l'arbre de recherche. 
  1. *Réduction de la profondeur de conflit :* En regroupant l'instanciation des variables facette par facette, la profondeur maximale avant détection d'un conflit n'est plus liée à la taille totale du graphe $|V|$, mais strictement bornée par la dimension locale d'une facette ($d_{max}$). 
  2. *Réduction du facteur de branchement :* Traiter les sommets de dimension minimale en premier (règle $\Delta$) réduit le facteur de branchement effectif à une constante $c \ll C$.
  
  **Bilan :** Bien que le problème de décision sous-jacent reste NP-complet (la borne théorique asymptotique du pire des cas demeure $\mathcal{O}(C^{|V|} \times F)$), la **complexité empirique s'effondre**. Les coupes sont déclenchées à une profondeur constante (indépendante de $|V|$), ce qui neutralise l'explosion exponentielle de l'arbre de recherche et permet une résolution quasi-instantanée sur les instances étudiées.

---

## 7. Structure du Projet

```text
kset_agreement_project/
├── core/                       # Fondations : Classes Simplex et SimplicialComplex
├── topology/                   # Géométrie : Génération de la Pseudosphère et de U(t,n,K)
├── solvers/                    # Algorithmique : Backtracking, Heuristique de tri, Maximalité
├── tests/                      # Benchmarks, stress-tests et Vraie Force Brute
├── json_logs/                  # Rapports automatisés des expériences (Générés)
└── main.py                     # Point d'entrée CLI
```

## 8. Comment lancer les expériences
**Mission 1 : Comparer l'algorithme Standard vs Optimisé**

```Bash
python3 main.py --mode compare -n 2 -t 1 -k 1
```
(Génère un rapport JSON dans `json_logs/` avec le nombre exact de branches économisées)

**Mission 2 : Recherche des Conditions Maximales**

```Bash
python3 main.py --mode maximal -n 2 -t 1 -k 1
```
(Utilise l'algorithme optimisé pour énumérer efficacement les plus grands sous-ensembles solubles)

**Lancer les Benchmarks Graphiques :**
```Bash
python3 tests/run_custom_tests.py
```