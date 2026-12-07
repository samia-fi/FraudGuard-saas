\# FraudGuard AI – Model Explanation



\## 1. Introduction



The FraudGuard AI module is responsible for detecting potentially fraudulent bank transactions.



It uses a Machine Learning model based on Random Forest to estimate the probability that a transaction is fraudulent.



\## 2. Dataset



The model was developed using the Credit Card Fraud Detection dataset from OpenML (Dataset ID: 1597).



Dataset characteristics:

\- Total transactions: 284,807

\- Normal transactions: 284,315

\- Fraudulent transactions: 492

\- Input features: 30

\- Target variable: `Class`



The dataset is highly imbalanced because fraudulent transactions represent only a small proportion of all transactions.



\## 3. Selected Model



The final selected model is Random Forest without SMOTE.



Random Forest combines multiple decision trees to produce a prediction.



The model was selected based on its evaluation results and its ability to detect fraudulent transactions while limiting false alarms.



\## 4. Preprocessing



Before prediction, the transaction data must be prepared.



The inference service performs the following operations:



1\. Checks that all required features are present.

2\. Organizes the input features in the expected order.

3\. Checks that numerical values are valid and finite.

4\. Applies the saved StandardScaler.

5\. Sends the prepared data to the trained model.



\## 5. Fraud Probability



The model uses `predict\_proba()` to estimate the probability of fraud.



The resulting probability is between 0 and 1.



A higher probability indicates a higher estimated risk of fraud.



\## 6. Decision Thresholds



FraudGuard uses three decision levels:



| Fraud Probability | Decision |

|---|---|

| p < 0.29 | ACCEPT |

| 0.29 ≤ p < 0.69 | REVIEW |

| p ≥ 0.69 | REFUSE |



\- ACCEPT: The transaction is classified as low risk.

\- REVIEW: The transaction requires additional verification.

\- REFUSE: The transaction is classified as high risk.



\## 7. Model Files



The inference service uses two saved files:



\- `random\_forest\_final.joblib`: trained Random Forest model.

\- `standard\_scaler.joblib`: fitted StandardScaler.



Both files are stored in the `saved\_models/` directory.



\## 8. Inference Service



The main prediction function is:



`predict\_transaction(transaction: dict)`



It returns:

\- `fraud\_probability`: estimated fraud probability.

\- `decision`: ACCEPT, REVIEW, or REFUSE.



\## 9. Conclusion



The FraudGuard AI module provides an automated method for estimating transaction fraud risk.



It combines a trained Random Forest model, data validation, feature scaling, and decision thresholds to support transaction risk assessment.

