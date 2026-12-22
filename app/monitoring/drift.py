import numpy as np


def calculate_psi(
    reference: list[float],
    current: list[float],
    bins: int = 10,
    epsilon: float = 1e-6,
) -> dict:
    """
    Calculate Population Stability Index (PSI) between two distributions.

    Reference data defines the bin boundaries.
    PSI is an illustrative distribution-shift indicator, not a
    standalone model-performance or fairness measurement.
    """
    reference_array = np.asarray(reference, dtype=float)
    current_array = np.asarray(current, dtype=float)

    if reference_array.ndim != 1 or current_array.ndim != 1:
        raise ValueError("Both datasets must be one-dimensional.")

    if len(reference_array) == 0 or len(current_array) == 0:
        raise ValueError("Reference and current datasets cannot be empty.")

    if not np.all(np.isfinite(reference_array)):
        raise ValueError("Reference data must contain only finite values.")

    if not np.all(np.isfinite(current_array)):
        raise ValueError("Current data must contain only finite values.")

    if bins < 2:
        raise ValueError("At least two bins are required.")

    if not 0 < epsilon < 0.1:
        raise ValueError("Epsilon must be greater than 0 and less than 0.1.")

    quantiles = np.linspace(0, 1, bins + 1)
    edges = np.unique(np.quantile(reference_array, quantiles))

    if len(edges) < 2:
        edges = np.array([-np.inf, np.inf])
    else:
        edges[0] = -np.inf
        edges[-1] = np.inf

    reference_counts, _ = np.histogram(reference_array, bins=edges)
    current_counts, _ = np.histogram(current_array, bins=edges)

    reference_proportions = reference_counts / len(reference_array)
    current_proportions = current_counts / len(current_array)

    reference_proportions = np.clip(
        reference_proportions, epsilon, None
    )
    current_proportions = np.clip(
        current_proportions, epsilon, None
    )

    psi = float(
        np.sum(
            (current_proportions - reference_proportions)
            * np.log(current_proportions / reference_proportions)
        )
    )

    if psi < 0.1:
        drift_level = "Low"
    elif psi < 0.25:
        drift_level = "Moderate"
    else:
        drift_level = "High"

    return {
        "psi_score": round(psi, 6),
        "drift_level": drift_level,
        "reference_samples": len(reference_array),
        "current_samples": len(current_array),
        "bins": len(edges) - 1,
        "interpretation": (
            "No substantial distribution shift detected."
            if drift_level == "Low"
            else "Distribution shift detected; investigate the affected feature."
        ),
        "thresholds": {
            "low": 0.1,
            "moderate": 0.25,
        },
        "limitations": (
            "PSI measures distribution changes, not model accuracy, "
            "causality, fairness, or business impact."
        ),
    }


def monitor_features(
    reference_data: dict[str, list[float]],
    current_data: dict[str, list[float]],
    bins: int = 10,
) -> dict:
    """Monitor multiple numerical features for distribution drift."""

    if not reference_data or not current_data:
        raise ValueError("Both datasets must contain at least one feature.")

    if set(reference_data) != set(current_data):
        raise ValueError("Reference and current datasets must have matching features.")

    results = {}

    for feature in sorted(reference_data):
        results[feature] = calculate_psi(
            reference_data[feature],
            current_data[feature],
            bins=bins,
        )

    return {
        "features_monitored": len(results),
        "features": results,
        "overall_status": (
            "High"
            if any(item["drift_level"] == "High" for item in results.values())
            else "Moderate"
            if any(item["drift_level"] == "Moderate" for item in results.values())
            else "Low"
        ),
    }
