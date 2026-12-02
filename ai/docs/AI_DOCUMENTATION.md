# FraudGuard — Documentation de la partie Intelligence Artificielle

## 1. Présentation du module IA

La partie Intelligence Artificielle du projet FraudGuard a pour objectif d'estimer la probabilité qu'une transaction bancaire soit frauduleuse et de proposer une décision automatique.

Le système utilise un modèle de Machine Learning pour calculer un score de fraude, puis applique deux seuils de décision afin de classer chaque transaction dans l'une des trois catégories suivantes :

- ACCEPT : la transaction est acceptée.
- REVIEW : la transaction nécessite une vérification.
- REFUSE : la transaction est refusée.

## 2. Dataset utilisé

Le projet utilise le dataset Credit Card Fraud Detection disponible sur OpenML (dataset ID : 1597).

Caractéristiques principales :

- Nombre total de transactions : 284 807.
- Nombre de transactions normales : 284 315.
- Nombre de transactions frauduleuses : 492.
- Nombre de variables explicatives : 30.
- Variable cible : Class.

Les variables explicatives comprennent Time, V1 à V28 et Amount.

Le dataset présente un fort déséquilibre entre les transactions normales et frauduleuses. Les transactions frauduleuses représentent environ 0,173 % de l'ensemble des données.

## 3. Prétraitement des données

Le prétraitement comprend les opérations suivantes :

- Vérification des valeurs manquantes.
- Vérification des valeurs infinies.
- Détection des doublons.
- Séparation des données en ensembles d'entraînement, de validation et de test.
- Normalisation des variables numériques.
- Traitement du déséquilibre des classes avec SMOTE.

Une séparation stratifiée par groupes a été utilisée afin d'éviter que des transactions présentant les mêmes caractéristiques se retrouvent simultanément dans les ensembles d'entraînement et de test.

Le StandardScaler est ajusté uniquement sur les données d'entraînement correspondantes, afin d'éviter les fuites de données.

SMOTE est appliqué uniquement aux données d'entraînement. Les ensembles de validation et de test conservent leur distribution originale.

## 4. Comparaison des modèles

Plusieurs algorithmes ont été entraînés et comparés, avec et sans SMOTE.

La comparaison repose notamment sur :

- Precision.
- Recall.
- F1-score.
- PR-AUC.
- ROC-AUC.

Le modèle Random Forest sans SMOTE a été retenu comme candidat pour l'optimisation des seuils, en considérant notamment son Recall et son PR-AUC.

Les modèles ont été comparés sur le même ensemble de validation.

## 5. Optimisation des seuils de décision

Le système utilise deux seuils :

- Seuil de revue : 0,29.
- Seuil de refus : 0,69.

La règle de décision est la suivante :

- Si la probabilité de fraude est inférieure à 0,29 : ACCEPT.
- Si elle est supérieure ou égale à 0,29 et inférieure à 0,69 : REVIEW.
- Si elle est supérieure ou égale à 0,69 : REFUSE.

L'optimisation repose sur une fonction de coût économique.

Les hypothèses expérimentales utilisées sont :

- Frais de revue : 10 unités monétaires.
- Coût d'un faux refus : 20 % du montant de la transaction.
- Coût d'une fraude acceptée : montant total de la transaction.
- Coût d'une fraude refusée : considéré comme nul dans le calcul expérimental.

Les valeurs des frais de revue et du pourcentage de faux refus sont des paramètres expérimentaux utilisés pour tester l'optimisation. Elles ne doivent pas être considérées comme des valeurs imposées par le professeur sans confirmation.

## 6. Évaluation du modèle final

Après la sélection du modèle, le Random Forest final est réentraîné sur l'ensemble des données d'entraînement originales, puis évalué sur l'ensemble de test indépendant.

Résultats obtenus :

| Métrique | Résultat |
|---|---:|
| Precision | 0,9405 |
| Recall | 0,7980 |
| F1-score | 0,8634 |
| ROC-AUC | 0,9869 |
| PR-AUC | 0,8540 |

Matrice de confusion :

| | Prédit normal | Prédit fraude |
|---|---:|---:|
| Réel normal | 56 858 | 5 |
| Réel fraude | 20 | 79 |

Les métriques classiques sont calculées avec un seuil de classification de 0,5.

Les décisions ACCEPT, REVIEW et REFUSE utilisent les seuils optimisés de 0,29 et 0,69.

Sur l'ensemble de test :

- Fraudes acceptées : 18.
- Fraudes examinées : 8.
- Fraudes refusées : 73.

Le taux de fraudes non acceptées est donc de 81,82 %.

## 7. Évaluation du coût économique

Avec les paramètres expérimentaux utilisés pendant l'optimisation, le coût obtenu sur l'ensemble de test est :

| Type de coût | Montant |
|---|---:|
| Fraudes acceptées | 2 133,58 |
| Frais de revue | 200,00 |
| Faux refus | 160,10 |
| Coût total | 2 493,68 |

Ces résultats dépendent des hypothèses économiques choisies et doivent être interprétés dans ce contexte.

## 8. Benchmark de performance

Un benchmark a été réalisé sur 1 000 transactions afin de mesurer le temps de traitement du module IA.

Les mesures comprennent le prétraitement, la normalisation, la prédiction et la prise de décision.

Résultats :

| Mesure | Latence |
|---|---:|
| Moyenne | 26,00 ms |
| Médiane (P50) | 28,11 ms |
| P95 | 34,54 ms |
| Maximum | 65,64 ms |

100 % des transactions testées ont été traitées en moins de 100 ms.

Cette mesure concerne uniquement le module IA. Elle ne représente pas la latence complète de la plateforme, qui dépend également de l'API, de la base de données et des communications réseau.

## 9. Module d'inférence

Le fichier `src/models/inference_service.py` fournit une fonction principale :

`predict_transaction(transaction: dict)`

Cette fonction :

1. Vérifie la présence des variables attendues.
2. Vérifie que les valeurs sont numériques et finies.
3. Organise les variables dans le bon ordre.
4. Applique le StandardScaler sauvegardé.
5. Calcule la probabilité de fraude avec `predict_proba()`.
6. Applique les seuils de décision.
7. Retourne la probabilité et la décision.

Format de sortie :

```python
{
    "fraud_probability": 0.000117,
    "decision": "ACCEPT"
}
```

Le module est destiné à être appelé par la partie Backend du projet.

## 10. Tests logiciels

Le fichier `tests/test_inference_service.py` contient huit tests :

1. Vérification d'une transaction valide.
2. Détection des variables manquantes.
3. Détection des valeurs infinies.
4. Détection des valeurs NaN.
5. Vérification de la configuration des seuils.
6. Vérification de la décision ACCEPT.
7. Vérification de la décision REVIEW.
8. Vérification de la décision REFUSE.

Résultat obtenu :

`8 passed in 2.10s`

Tous les tests du module d'inférence ont réussi lors de la dernière exécution.

## 11. Conclusion

La partie Intelligence Artificielle de FraudGuard permet d'estimer le risque de fraude, de proposer trois décisions opérationnelles et d'intégrer une approche d'optimisation basée sur le coût économique.

Le modèle final a été évalué sur un ensemble de test indépendant. Le module d'inférence est disponible pour l'intégration avec le Backend.

Les performances mesurées montrent que le traitement IA seul respecte le délai de 100 ms sur les 1 000 transactions testées. Une mesure complémentaire sera nécessaire pour vérifier le délai de traitement de la plateforme complète.