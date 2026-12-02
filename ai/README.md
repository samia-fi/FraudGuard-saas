# FraudGuard AI

## Overview
This folder contains the Artificial Intelligence component of FraudGuard.

The AI module predicts the probability of fraud using a trained Random Forest model.

## Structure
- src/data/: Dataset loading and auditing.
- src/preprocessing/: Data cleaning and preparation.
- src/models/: Model training and inference.
- src/evaluation/: Model evaluation.
- src/optimization/: Threshold optimization.
- saved_models/: Final trained model and scaler.
- tests/: Automated tests.
- docs/: AI documentation.

## Requirements
Install dependencies from the project root:

pip install -r ai/requirements.txt

## Run tests
From inside the ai folder:

python -m pytest tests -v

## Important
The AI component is separate from the Backend.
Backend runtime integration is a separate step.
