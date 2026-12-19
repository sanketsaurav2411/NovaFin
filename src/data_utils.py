"""Colab-compatible data loading, configuration, and automated data-audit utilities."""

from __future__ import annotations

import json
import os
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def resolve_project_root(explicit_root: Optional[str] = None) -> Path:
    """Locate the NovaFin project root across Google Colab, Drive, and local workspaces."""
    candidates: List[Path] = []
    if explicit_root:
        candidates.append(Path(explicit_root))
    env_root = os.environ.get("NOVAFIN_PROJECT_ROOT")
    if env_root:
        candidates.append(Path(env_root))

    cwd = Path.cwd().resolve()
    candidates.extend([
        cwd,
        cwd.parent,
        Path("/content/drive/MyDrive/NovaFin_MLF_Capstone"),
        Path("/content/drive/MyDrive/MLF_CapstoneProject_v2"),
        Path("/content/NovaFin_MLF_Capstone"),
        Path("/content"),
    ])

    for path in candidates:
        if (path / "configs" / "project_config.json").exists():
            return path
    return cwd


def load_project_config(project_root: Optional[Path] = None) -> Dict[str, Any]:
    """Load the master JSON configuration containing seeds, units, and financial assumptions."""
    root = project_root or resolve_project_root()
    cfg_path = root / "configs" / "project_config.json"
    if not cfg_path.exists():
        raise FileNotFoundError(
            f"Could not locate project_config.json at {cfg_path}. "
            "Set NOVAFIN_PROJECT_ROOT or mount Google Drive pointing to the project folder."
        )
    with open(cfg_path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def ensure_output_dirs(project_root: Optional[Path] = None) -> Tuple[Path, Path]:
    """Ensure tables/ and figures/ directories exist under 05_Results_and_Visualisations."""
    root = project_root or resolve_project_root()
    tables_dir = root / "05_Results_and_Visualisations" / "tables"
    figures_dir = root / "05_Results_and_Visualisations" / "figures"
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)
    return tables_dir, figures_dir


def resolve_dataset_path(
    dataset_key: str,
    config: Dict[str, Any],
    project_root: Optional[Path] = None,
    custom_data_dir: Optional[str] = None,
) -> Path:
    """Find a dataset file across canonical .csv, .zip, and alternative _csv_to_txt.txt names."""
    root = project_root or resolve_project_root()
    ds_meta = config["datasets"][dataset_key]
    candidate_names = [ds_meta["canonical_filename"]] + ds_meta.get("alt_filenames", [])

    search_dirs: List[Path] = []
    if custom_data_dir:
        search_dirs.append(Path(custom_data_dir))
    env_data_dir = os.environ.get("NOVAFIN_DATA_DIR")
    if env_data_dir:
        search_dirs.append(Path(env_data_dir))

    search_dirs.extend([
        root / "03_Datasets",
        root / "data" / "raw",
        root / "Data",
        root,
        root.parent / "MLF_CapstoneProject" / "Data",
        Path("/content/drive/MyDrive/NovaFin_MLF_Capstone/03_Datasets"),
        Path("/content/drive/MyDrive/MLF_CapstoneProject/Data"),
        Path("/content"),
    ])

    for folder in search_dirs:
        if not folder.exists():
            continue
        for fname in candidate_names:
            fpath = folder / fname
            if fpath.exists() and fpath.is_file():
                return fpath

    raise FileNotFoundError(
        f"Dataset '{dataset_key}' not found. Looked for {candidate_names} in: "
        f"{[str(d) for d in search_dirs[:6]]}. "
        "Place the dataset in 03_Datasets/ or set NOVAFIN_DATA_DIR."
    )


def load_dataset(
    dataset_key: str,
    config: Dict[str, Any],
    project_root: Optional[Path] = None,
    custom_data_dir: Optional[str] = None,
    **read_csv_kwargs: Any,
):
    """Load a NovaFin dataset into a pandas DataFrame (supports .csv, .txt export, or .zip)."""
    import pandas as pd

    fpath = resolve_dataset_path(
        dataset_key=dataset_key,
        config=config,
        project_root=project_root,
        custom_data_dir=custom_data_dir,
    )
    if fpath.suffix.lower() == ".zip":
        with zipfile.ZipFile(fpath, "r") as zf:
            csv_members = [m for m in zf.namelist() if m.lower().endswith(".csv")]
            if not csv_members:
                raise ValueError(f"No CSV file found inside zip archive {fpath}")
            with zf.open(csv_members[0]) as member_fh:
                df = pd.read_csv(member_fh, **read_csv_kwargs)
    else:
        df = pd.read_csv(fpath, **read_csv_kwargs)

    return df, fpath


def audit_dataframe(
    df,
    dataset_name: str,
    id_columns: Optional[List[str]] = None,
    target_column: Optional[str] = None,
    expected_unit: Optional[str] = None,
):
    """Run the standardized Master Plan Data-Quality Gate on any module DataFrame."""
    import pandas as pd

    id_columns = id_columns or []
    summary = {
        "dataset": dataset_name,
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "exact_duplicate_rows": int(df.duplicated().sum()),
        "total_missing_cells": int(df.isna().sum().sum()),
        "declared_monetary_unit": expected_unit or "See column dictionary",
    }

    for col in id_columns:
        if col in df.columns:
            summary[f"unique_{col}"] = int(df[col].nunique(dropna=True))

    if target_column and target_column in df.columns:
        if pd.api.types.is_numeric_dtype(df[target_column]) and df[target_column].nunique() <= 5:
            summary["target_mean_or_prevalence"] = float(df[target_column].mean())
        summary["target_value_counts"] = {
            str(k): int(v) for k, v in df[target_column].value_counts(dropna=False).head(10).items()
        }

    col_rows = []
    for col in df.columns:
        s = df[col]
        rec = {
            "column": col,
            "dtype": str(s.dtype),
            "null_count": int(s.isna().sum()),
            "null_pct": round(float(s.isna().mean() * 100.0), 3),
            "n_unique": int(s.nunique(dropna=True)),
        }
        if pd.api.types.is_numeric_dtype(s):
            rec["min"] = float(s.min())
            rec["median"] = float(s.median())
            rec["max"] = float(s.max())
        else:
            rec["min"] = str(s.dropna().min()) if s.notna().any() else None
            rec["median"] = None
            rec["max"] = str(s.dropna().max()) if s.notna().any() else None
        col_rows.append(rec)

    col_audit_df = pd.DataFrame(col_rows)
    return summary, col_audit_df


def save_json_summary(data: Dict[str, Any], filename: str, tables_dir: Path) -> Path:
    """Persist structured module outputs for downstream cross-module integration."""
    out_path = tables_dir / filename
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, default=str)
    return out_path


def load_json_summary(filename: str, tables_dir: Path) -> Dict[str, Any]:
    """Load an upstream module's exported JSON summary with clear diagnostics."""
    in_path = tables_dir / filename
    if not in_path.exists():
        raise FileNotFoundError(
            f"Missing upstream module output: {in_path}. "
            "Execute the corresponding upstream notebook first so real validated metrics are exported."
        )
    with open(in_path, "r", encoding="utf-8") as fh:
        return json.load(fh)
