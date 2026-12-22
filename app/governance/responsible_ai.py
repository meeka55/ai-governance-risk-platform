from typing import Any

import numpy as np
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
)


def evaluate_model(
    y_true: list,
    y_pred: list,
) -> dict[str, float]:
    if len(y_true) != len(y_pred) or not y_true:
        raise ValueError("Actual and predicted labels must have equal, non-zero lengths.")

    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
    }


def demographic_parity(
    predictions: list,
    protected_groups: list,
    positive_label: Any = 1,
) -> dict:
    if len(predictions) != len(protected_groups) or not predictions:
        raise ValueError("Predictions and groups must have equal, non-zero lengths.")

    rates = {}

    for group in sorted(set(protected_groups), key=str):
        group_predictions = [
            prediction
            for prediction, group_name in zip(predictions, protected_groups)
            if group_name == group
        ]

        if not group_predictions:
            continue

        rates[str(group)] = float(
            np.mean(np.array(group_predictions) == positive_label)
        )

    if len(rates) < 2:
        raise ValueError("At least two protected groups are required.")

    difference = max(rates.values()) - min(rates.values())

    return {
        "selection_rates": {key: round(value, 4) for key, value in rates.items()},
        "demographic_parity_difference": round(difference, 4),
        "interpretation": (
            "Potential disparity detected; investigate further."
            if difference > 0.1
            else "No disparity above the illustrative 0.10 threshold detected."
        ),
        "threshold": 0.1,
    }


def explain_model(
    model,
    X,
    y,
    feature_names: list[str],
    random_state: int = 42,
) -> dict:
    if len(feature_names) != X.shape[1]:
        raise ValueError("Feature names must match the number of input columns.")

    result = permutation_importance(
        model,
        X,
        y,
        n_repeats=5,
        random_state=random_state,
        scoring="accuracy",
    )

    importance = sorted(
        [
            {
                "feature": feature_names[index],
                "importance_mean": round(float(result.importances_mean[index]), 4),
                "importance_std": round(float(result.importances_std[index]), 4),
            }
            for index in range(len(feature_names))
        ],
        key=lambda item: item["importance_mean"],
        reverse=True,
    )

    return {
        "method": "Permutation Feature Importance",
        "features": importance,
        "limitations": (
            "Feature importance indicates predictive reliance, not causality. "
            "Correlated features can distort individual importance values."
        ),
    }
