"""Shared evaluation metrics, calibration diagnostics, and publication plot styling."""

from __future__ import annotations

from typing import Any, Dict, Optional


def apply_novafin_plot_style() -> None:
    """Apply consistent, clean publication-grade Matplotlib/Seaborn styling across all notebooks."""
    import matplotlib.pyplot as plt
    import seaborn as sns

    sns.set_theme(style="whitegrid", context="notebook", palette="deep")
    plt.rcParams.update({
        "figure.figsize": (10, 5),
        "figure.dpi": 110,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 11,
        "legend.fontsize": 9.5,
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def calibrate_prefit_classifier(fitted_estimator, X_val, y_val, method: str = "sigmoid"):
    """Version-safe post-hoc probability calibration compatible with sklearn 1.3 through 1.8+."""
    from sklearn.calibration import CalibratedClassifierCV

    try:
        from sklearn.frozen import FrozenEstimator
        cal = CalibratedClassifierCV(estimator=FrozenEstimator(fitted_estimator), method=method)
    except ImportError:
        cal = CalibratedClassifierCV(estimator=fitted_estimator, method=method, cv="prefit")
    cal.fit(X_val, y_val)
    return cal


def ks_statistic(y_true, y_prob) -> float:
    """Compute Kolmogorov-Smirnov (KS) statistic for binary classification."""
    import numpy as np
    from sklearn.metrics import roc_curve

    fpr, tpr, _ = roc_curve(y_true, y_prob)
    return float(np.max(tpr - fpr))


def binary_classification_metrics(
    y_true,
    y_prob,
    threshold: float = 0.5,
    model_name: str = "Model",
) -> Dict[str, Any]:
    """Compute full suite of discrimination and calibration metrics for binary classifiers."""
    import numpy as np
    from sklearn.metrics import (
        average_precision_score,
        balanced_accuracy_score,
        brier_score_loss,
        f1_score,
        fbeta_score,
        precision_score,
        recall_score,
        roc_auc_score,
    )

    y_true_arr = np.asarray(y_true).astype(int)
    y_prob_arr = np.asarray(y_prob, dtype=float)
    y_pred = (y_prob_arr >= threshold).astype(int)

    roc_auc = float(roc_auc_score(y_true_arr, y_prob_arr))
    return {
        "Model": model_name,
        "Threshold": round(float(threshold), 4),
        "ROC_AUC": round(roc_auc, 4),
        "Gini": round(2.0 * roc_auc - 1.0, 4),
        "KS_Stat": round(ks_statistic(y_true_arr, y_prob_arr), 4),
        "PR_AUC": round(float(average_precision_score(y_true_arr, y_prob_arr)), 4),
        "Balanced_Acc": round(float(balanced_accuracy_score(y_true_arr, y_pred)), 4),
        "Precision": round(float(precision_score(y_true_arr, y_pred, zero_division=0)), 4),
        "Recall": round(float(recall_score(y_true_arr, y_pred, zero_division=0)), 4),
        "F1": round(float(f1_score(y_true_arr, y_pred, zero_division=0)), 4),
        "F2": round(float(fbeta_score(y_true_arr, y_pred, beta=2.0, zero_division=0)), 4),
        "Brier_Score": round(float(brier_score_loss(y_true_arr, y_prob_arr)), 5),
        "Pred_Positive_Rate": round(float(y_pred.mean()), 4),
    }


def regression_metrics(y_true, y_pred, model_name: str = "Model") -> Dict[str, Any]:
    """Compute standard regression metrics (MAE, RMSE, R2, MedAE) avoiding unstable MAPE near zero."""
    import numpy as np
    from sklearn.metrics import mean_absolute_error, mean_squared_error, median_absolute_error, r2_score

    y_t = np.asarray(y_true, dtype=float)
    y_p = np.asarray(y_pred, dtype=float)
    return {
        "Model": model_name,
        "MAE": round(float(mean_absolute_error(y_t, y_p)), 4),
        "RMSE": round(float(np.sqrt(mean_squared_error(y_t, y_p))), 4),
        "MedAE": round(float(median_absolute_error(y_t, y_p)), 4),
        "R2": round(float(r2_score(y_t, y_p)), 4),
    }


def plot_roc_pr_calibration(
    y_true,
    probs_dict: Dict[str, Any],
    title_prefix: str = "",
    save_path: Optional[str] = None,
) -> None:
    """Plot ROC curve, Precision-Recall curve, and Reliability (Calibration) diagram side-by-side."""
    import matplotlib.pyplot as plt
    from sklearn.calibration import calibration_curve
    from sklearn.metrics import average_precision_score, precision_recall_curve, roc_auc_score, roc_curve

    fig, axes = plt.subplots(1, 3, figsize=(17, 4.8))

    # 1. ROC Curve
    for name, probs in probs_dict.items():
        fpr, tpr, _ = roc_curve(y_true, probs)
        auc = roc_auc_score(y_true, probs)
        axes[0].plot(fpr, tpr, lw=2, label=f"{name} (AUC={auc:.3f})")
    axes[0].plot([0, 1], [0, 1], "k--", lw=1, alpha=0.6)
    axes[0].set_title(f"{title_prefix}ROC Curve")
    axes[0].set_xlabel("False Positive Rate")
    axes[0].set_ylabel("True Positive Rate")
    axes[0].legend(loc="lower right")

    # 2. Precision-Recall Curve
    prevalence = float(sum(y_true)) / max(1, len(y_true))
    for name, probs in probs_dict.items():
        prec, rec, _ = precision_recall_curve(y_true, probs)
        ap = average_precision_score(y_true, probs)
        axes[1].plot(rec, prec, lw=2, label=f"{name} (PR-AUC={ap:.3f})")
    axes[1].axhline(prevalence, color="k", linestyle="--", lw=1, alpha=0.6, label=f"Baseline ({prevalence:.3f})")
    axes[1].set_title(f"{title_prefix}Precision-Recall Curve")
    axes[1].set_xlabel("Recall")
    axes[1].set_ylabel("Precision")
    axes[1].legend(loc="upper right")

    # 3. Calibration Curve
    for name, probs in probs_dict.items():
        frac_pos, mean_pred = calibration_curve(y_true, probs, n_bins=8, strategy="quantile")
        axes[2].plot(mean_pred, frac_pos, marker="o", lw=1.8, label=name)
    axes[2].plot([0, 1], [0, 1], "k--", lw=1, alpha=0.6, label="Perfect Calibration")
    axes[2].set_title(f"{title_prefix}Calibration Reliability")
    axes[2].set_xlabel("Mean Predicted Probability")
    axes[2].set_ylabel("Observed Fraction Positive")
    axes[2].legend(loc="upper left")

    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.show()
