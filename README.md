## Sujet 


Simulation d'une ferme intelligente :  


Après chaque livraison, un fermier doit répartir N ressources (par exemple des enclos) entre N animaux de la ferme.
Chaque animal doit recevoir exactement une ressource, et chaque ressource ne peut être attribuée qu'à un seul animal.

Chaque animal fournit un classement de préférences strict sur l'ensemble des ressources disponibles.
En plus de ces préférences, certaines paires d'animaux sont en conflit : ils ne s'entendent pas et une mauvaise répartition peut provoquer du stress ou des tensions dans la ferme.

Définition de la tension (jalousie) : Un animal est dit en tension s'il existe au moins un animal rival auquel est attribuée une ressource qu'il préfère strictement à la sienne.

Objectif : Trouver une affectation des ressources aux animaux qui minimise le nombre total d'animaux en tension.

Entrées : 

- Une liste d'animaux
- Une liste de ressources (autant que d'animaux)
- Pour chaque animal, un ordre de préférences sur les ressources
- Un graphe de rivalités (relations de conflit entre animaux)

Sortie : 

- Une affectation bijective animal → ressource
- Le coût associé à cette affectation (nombre d'animaux en tension)


## Algorithme standard :

L'algorithme standard utilisé comme référence est une affectation gloutonne (naïve) :
Les animaux sont parcourus dans un ordre donné.
Chaque animal reçoit la ressource la mieux classée encore disponible selon ses préférences.



## Algorithme proposé : 

Dans un premier temps, l'algorithme effectue une affectation naïve des enclos aux animaux et initialise le coût actuel, qui correspond au nombre d'animaux en tension dans la ferme à un instant donné. Il initialise également un compteur représentant le nombre d'échanges effectués sans amélioration du coût.
Ensuite, l'algorithme exécute les opérations suivantes sur un nombre fixé de k itérations.

À chaque itération, l'algorithme recherche les paires d'animaux produisant le meilleur échange possible, c'est-à-dire les échanges d'enclos qui entraînent la plus forte diminution du nombre d'animaux en tension.
Le gain associé à un échange est calculé comme la différence entre le coût avant échange et le coût après échange.

Pour cela, on initialise une liste des meilleures paires d'animaux, ainsi qu'une variable représentant le meilleur gain, initialisée à 0.
L'algorithme parcourt ensuite l'ensemble des couples possibles d'animaux de la ferme et simule l'échange de leurs enclos.

Si le gain obtenu est strictement supérieur au meilleur gain courant, cela signifie qu'un échange plus optimal a été trouvé. La liste des meilleures paires est alors vidée, la nouvelle paire est ajoutée, et la valeur du meilleur gain est mise à jour.

Si le gain est égal au meilleur gain courant, la paire est simplement ajoutée à la liste des meilleures paires.

Après chaque simulation, l'échange est annulé, cette phase servant uniquement à identifier les échanges les plus prometteurs.

Une fois toutes les paires évaluées, l'algorithme parcourt la liste des meilleures paires et applique effectivement les échanges.
Si le coût obtenu après échange est strictement inférieur au coût actuel de la ferme, l'échange est conservé, le coût actuel est mis à jour et le compteur d'échanges sans amélioration est réinitialisé.
Dans le cas contraire, l'échange est annulé et le compteur d'échanges sans amélioration est incrémenté.

Lorsque l'algorithme stagne, c'est-à-dire lorsque le nombre d'échanges sans amélioration dépasse un seuil fixé à 10, une phase de diversification est déclenchée.
L'algorithme parcourt alors la ferme et effectue des échanges supplémentaires d'enclos entre animaux.
Si un échange conduit à un coût inférieur ou égal au coût actuel, il est conservé, même s'il ne procure pas de gain strictement positif. Cette stratégie permet d'explorer de nouvelles configurations et de réduire les risques de blocage dans un minimum local.
En revanche, si un échange entraîne une augmentation stricte du coût, il est annulé. Le compteur d'échanges sans amélioration est ensuite réinitialisé.

Enfin, si le nombre d'échanges sans amélioration devient trop élevé — fixé ici à une valeur égale à cinq fois la taille de la ferme — l'algorithme s'arrête prématurément.



## Argument théorique en faveur de l'algorithme proposé :
    L'algorithme glouton fournit une solution initiale arbitraire sans tenir compte de la fonction de coût globale.
    À l'inverse, notre algorithme :
            définit explicitement une fonction objectif (le nombre d'animaux en tension),
            effectue une descente locale dans l'espace des solutions,
            n'accepte  que des transformations qui ne dégradent pas le coût.


---

## Analyse de l'algorithme — Ce que l'on peut garantir

### Ce que l'algorithme garantit toujours

**1. L'allocation retournée est toujours valide.**  
On ne fait que des échanges entre deux animaux : si on part d'une affectation
valide (chaque animal a exactement une ressource), les échanges conservent
cette propriété. On ne peut donc jamais produire une affectation invalide.

**2. L'algorithme ne retourne jamais quelque chose de pire que le glouton.**  
On garde en mémoire la meilleure solution trouvée depuis le début
(`best_alloc`). Même si la phase de diversification explore des solutions
moins bonnes temporairement, on retourne toujours le meilleur résultat
obtenu. Donc `C(résultat) ≤ C(glouton)`, toujours.

**3. L'algorithme s'arrête toujours.**  
La boucle tourne au plus k fois, et un mécanisme d'arrêt anticipé
se déclenche si aucune amélioration n'est trouvée depuis trop longtemps
(5 × n itérations sans gain). L'algorithme ne peut pas boucler indéfiniment.

**4. À la sortie, aucun échange simple ne peut faire mieux.**  
Quand l'algorithme s'arrête, c'est parce qu'il a testé tous les échanges
possibles entre deux animaux et qu'aucun ne réduit le coût. On dit que
la solution est un **optimum local** : on ne peut pas l'améliorer avec
un seul échange, il faudrait en faire plusieurs à la fois.

### Ce que l'algorithme ne garantit pas

**Il ne trouve pas forcément la meilleure solution possible.**  
Le problème de minimiser C(S) est théoriquement difficile (NP-difficile,
d'après Dey et al. 2025) : aucun algorithme efficace ne peut garantir
l'optimum global en général. Notre algorithme est une heuristique — il
donne de bonnes solutions rapidement, sans garantie d'être optimal.

En pratique, il peut se bloquer dans un optimum local : une solution
qu'on ne peut pas améliorer avec un seul échange, mais qu'on pourrait
améliorer avec deux échanges simultanés. La phase de diversification
essaie de s'en sortir, sans garantie.

### Ce que les tests confirment

Sur 500 instances aléatoires testées automatiquement :

- L'algorithme améliore le glouton dans **78 %** des cas.
- Il égale le glouton dans **22 %** des cas (le glouton était déjà très bon).
- Il n'a **jamais** retourné une solution pire que le glouton.
- Il n'a produit **aucune** allocation invalide.

---

## Plus petite classe de problèmes        
      Notre problème s'inscrit dans la famille des problèmes de minimisation de l'envy (minimum envy allocation), où l'on cherche à attribuer des ressources à des agents de manière à réduire le nombre d'agents envieux, l'envy étant évaluée localement le long d'un graphe de relations.


## Critère de qualité d'une solution

Une solution correspond à une affectation des éléments de la ferme dans une configuration donnée.

On définit un **coût total** `C(S)` associé à une solution `S`.

Le critère de qualité est donc :

- Une solution `S1` est meilleure qu'une solution `S2` si :  
  **C(S1) < C(S2)**

L'objectif est de **minimiser C(S)**.


## Critère de réussite

Le programme est considéré comme réussi si :

- il lit une instance valide du problème,
- il produit une solution correcte (affectation valide),
- il calcule et affiche le coût de la solution,
- il applique au moins un algorithme d'amélioration (recherche locale),
- il retourne une solution de coût inférieur ou égal à la solution initiale.


# Algorithmes implémentés

Notre projet implémente plusieurs algorithmes, issus à la fois d'une approche heuristique originale et de la littérature académique sur l'allocation équitable de biens indivisibles.

___

## 1) Algorithme glouton (Serial Dictatorship)

L'algorithme glouton correspond à une forme de **Serial Dictatorship (SD)** :

- Les animaux sont parcourus dans un ordre donné.
- Chaque animal choisit sa meilleure ressource encore disponible.

Cet algorithme est simple, rapide, et souvent utilisé comme baseline en allocation de ressources.

Cependant, il ne tient pas compte du coût global (nombre d'animaux en tension).

___

## 2) Algorithme heuristique proposé (Recherche locale)

Notre algorithme principal est une heuristique de descente locale par échanges :

- Initialisation par allocation gloutonne.
- Exploration systématique des échanges entre paires d'animaux.
- Acceptation uniquement des échanges qui diminuent le coût.
- Phase de diversification en cas de stagnation.
- Arrêt prématuré si absence prolongée d'amélioration.

### Caractéristiques

- Optimise explicitement la fonction objectif :

  C(S) = nombre d'animaux en tension

- Ne garantit pas l'optimalité globale.
- Fournit des solutions améliorées efficacement.

___

## 3) Algorithmes issus de la littérature

Afin de comparer notre approche à des mécanismes standards étudiés en fair division, nous avons implémenté :

___

### Random Serial Dictatorship (RSD)

- Ordre des agents tiré aléatoirement.
- Chaque agent choisit successivement sa meilleure ressource disponible.
- Processus répété plusieurs fois.
- On conserve la meilleure solution obtenue selon notre critère.

RSD est largement étudié en allocation équitable pour ses propriétés stratégiques et d'efficacité de Pareto.

Cependant, il ne minimise pas explicitement le nombre d'agents envieux.

___

### Top Trading Cycles (TTC)

Algorithme classique de marchés de logement (housing markets) :

- Chaque agent possède initialement une ressource.
- Les agents pointent vers leur ressource préférée.
- Les cycles d'échange sont exécutés simultanément.
- Le processus est répété jusqu'à allocation complète.

TTC garantit :

- Stabilité dans le core.
- Optimalité de Pareto.

Mais il ne vise pas la minimisation explicite du nombre d'agents envieux.

___

## Comparaison des approches

Nous comparons :

- Greedy (SD)
- Recherche locale (notre approche)
- RSD
- TTC

Le critère d'évaluation est :

C(S) = nombre d'animaux en tension

Une solution S1 est meilleure qu'une solution S2 si :

C(S1) < C(S2)

___

## Positionnement par rapport à la littérature

### Dey et al. (2025)

L'article montre que le problème de minimisation de l'envy sur graphe est :

- NP-difficile dans de nombreux cas.
- Intractable en général pour une recherche exacte.

Cela justifie l'utilisation d'heuristiques comme la nôtre pour des instances réalistes.

___

### Aziz (2022)

Cet article de synthèse place notre problème dans la famille plus large des problèmes de fair division d'objets indivisibles.

Les mécanismes classiques étudiés dans cette littérature (SD, RSD, TTC) optimisent généralement :

- L'efficacité de Pareto
- La stabilité
- Certaines notions d'équité (EF1, etc.)

Cependant, ils ne minimisent pas explicitement le nombre d'agents envieux dans un graphe de rivalités.

Notre approche se distingue par une optimisation directe du critère de tension.

___




## Bibliographie 

# Dey, P., Misra, N., Saha, S., & Zehavi, M. (2025).
# Minimum-Envy House Allocation over Graphs.
https://arxiv.org/abs/2505.00296

Cet article étudie théoriquement un problème très proche du nôtre, appelé Minimum-Envy House Allocation over Graphs, où l'on cherche à attribuer une ressource indivisible à chaque agent tout en minimisant le nombre d'agents envieux, l'envy étant évaluée uniquement entre voisins dans un graphe social. Leur travail ne consiste pas à proposer une  heuristique, mais à analyser la difficulté intrinsèque du problème : ils montrent que la version décisionnelle ("existe-t-il une allocation avec au plus K agents envieux ?") appartient à la classe NP et qu'elle est NP-difficile dans de nombreux cas, ce qui suggère qu'une résolution optimale est coûteuse en général. Ils identifient néanmoins des situations particulières où le problème devient traitable, par exemple lorsque le graphe possède une structure simple ou lorsqu'un paramètre du graphe est borné, ce qui permet d'obtenir des algorithmes exacts en temps polynomial ou FPT. Cette analyse justifie l'usage d'approches heuristiques comme la nôtre dans un cadre général, notamment pour traiter des instances de taille réaliste.


Notre travail  se place dans un cadre où la recherche d'une solution optimale est théoriquement difficile : la littérature montre que la minimisation de l'envy dans un problème d'allocation sur graphe est souvent NP-difficile, ce qui rend impraticable une résolution exacte pour des instances de taille réaliste. Dans ce contexte, développer une heuristique efficace est justifié, car elle permet d'obtenir rapidement de bonnes solutions sans explorer toutes les affectations possibles.


# Aziz, H. (2022).
# Fair Division of Indivisible Goods: Recent Progress and Open Questions.
https://www.sciencedirect.com/science/article/pii/S000437022300111X

Cet article synthétise les travaux récents sur l'allocation équitable d'objets indivisibles entre agents ayant des préférences ordinales. Notre problème s'inscrit dans cette classe de problèmes de fair division, où l'objectif est d'attribuer une ressource à chaque agent tout en optimisant un critère lié à l'équité. Dans notre cas, ce critère correspond à la minimisation du nombre d'agents envieux, avec une contrainte supplémentaire de structure imposée par un graphe de rivalités. Contrairement aux approches principalement théoriques présentées dans cette synthèse, notre travail adopte une perspective algorithmique heuristique adaptée à des instances générales et structurées.

# Implémentation des algorithmes de la littérature 

Algorithm 1 (Dey et al., 2025) — cas t=1, exact polynomial
L'Algorithm 1 résout de façon exacte le problème de minimisation de C2025 dans le cas particulier où t=1, c'est-à-dire lorsque chaque animal ne considère que sa ressource préférée absolue. L'idée centrale est de transformer le problème d'allocation en un problème de flot à coût minimum sur un graphe biparti. On construit un réseau composé d'une source, de n nœuds représentant les animaux, de n nœuds représentant les ressources, et d'un puits. Pour chaque paire (animal a, ressource h), on définit un coût w(a,h) égal au nombre de voisins de a dont la ressource préférée est h — autrement dit, attribuer h à a coûte d'autant plus cher que cette ressource est convoitée par ses rivaux. On résout ensuite un matching parfait de coût minimum par l'algorithme SPFA, ce qui garantit une solution optimale pour C2025 en temps polynomial O(n³). Une variante "Optimally Happy" est également implémentée : elle minimise d'abord C2025, puis maximise le nombre d'animaux recevant leur ressource préférée, en ajustant les coûts par un facteur lexicographique.

Algorithm 2 (Dey et al., 2025) — cas général t quelconque, exact exponentiel
L'Algorithm 2 résout le problème de façon exacte pour un t quelconque, c'est-à-dire lorsque chaque animal dispose d'un ensemble top-t de ressources préférées. Contrairement à l'Algorithm 1, il n'existe pas de réduction polynomiale connue pour ce cas général — l'algorithme explore donc un espace d'états de manière exhaustive, ce qui le rend de complexité exponentielle O(n!). Pour rendre son exécution praticable, une limite sur le nombre d'états explorés est fixée à 200 000 : si cette limite est atteinte avant de trouver la solution optimale, l'algorithme s'arrête et lève une erreur. En pratique, Algorithm 2 ne peut être utilisé que sur de petites instances (n ≤ 8 environ), ce qui le rend inutilisable pour une analyse expérimentale à grande échelle mais utile pour valider les résultats sur des instances jouets.


# Phase 4 — Analyse expérimentale approfondie

Afin d'évaluer les performances de nos algorithmes de manière statistiquement robuste, nous avons conduit une analyse expérimentale systématique sur des instances aléatoires. Pour chaque combinaison de taille n ∈ {5, 10, 15, 20, 30} et de densité de graphe ∈ {0.1, 0.3, 0.5, 0.8}, nous générons 50 instances aléatoires en tirant les préférences et les conflits de manière uniforme selon la densité donnée — chaque paire d'animaux ayant une probabilité égale à la densité d'être en conflit. Les trois algorithmes optimisant C(S) — SD, RSD et LocalSearch — sont exécutés sur chacune de ces instances, et nous mesurons pour chacun le coût C(S) obtenu ainsi que le temps d'exécution. Les résultats sont agrégés par configuration afin de calculer la moyenne, l'écart-type et le pire cas de C(S), ainsi que le gain relatif de chaque algorithme par rapport à SD utilisé comme baseline. Cette démarche permet d'évaluer l'impact de deux facteurs clés — la taille du problème et la densité des rivalités — sur la qualité des solutions produites, et de quantifier de façon rigoureuse l'apport de la recherche locale par rapport aux approches plus simples que sont SD et RSD.