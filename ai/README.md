# \# FraudGuard AI

#  

# \## 1. Présentation  

# 

# FraudGuard AI est le module Intelligence Artificielle du projet FraudGuard.

# 

# Il utilise un modèle de Machine Learning basé sur Random Forest pour estimer la probabilité de fraude d'une transaction bancaire.

# 

# Trois décisions sont possibles :

# \- ACCEPT : transaction acceptée.

# \- REVIEW : transaction à vérifier.

# \- REFUSE : transaction refusée.

# 

# \## 2. Architecture

# 

# \- `src/data/` : chargement et audit des données.

# \- `src/preprocessing/` : nettoyage et préparation des données.

# \- `src/models/` : entraînement et inférence.

# \- `src/evaluation/` : évaluation et benchmark.

# \- `src/optimization/` : optimisation des seuils.

# \- `saved\_models/` : modèle et scaler sauvegardés.

# \- `tests/` : tests automatisés.

# \- `docs/` : documentation technique.

# 

# \## 3. Dataset

# 

# Le projet utilise le dataset Credit Card Fraud Detection disponible sur OpenML (ID : 1597).

# 
   
# \- 284 807 transactions.

# \- 284 315 transactions normales.

# \- 492 transactions frauduleuses.

# \- 30 variables explicatives.

# \- Variable cible : `Class`.

# 

# \## 4. Modèle final

#  

# Le modèle retenu est Random Forest sans SMOTE.

# 

# Fichiers utilisés :

# \- `saved\_models/random\_forest\_final.joblib`

# \- `saved\_models/standard\_scaler.joblib`

# 

# \## 5. Seuils de décision

# 

# | Probabilité de fraude | Décision |

# |---|---|

# | Inférieure à 0,29 | ACCEPT |

# | De 0,29 à moins de 0,69 | REVIEW |

# | Supérieure ou égale à 0,69 | REFUSE |

# 

# \## 6. Installation

# 

# Depuis la racine du projet :

# 

# ```powershell

# pip install -r ai/requirements.txt

