"""
Centralized path resolution.

Instead of every module writing its own "../../models/..." relative path
(which breaks depending on where a script is run from — notebooks/, tests/,
pages/, or the project root), everything goes through these helpers, which
resolve against PROJECT_ROOT and config.yaml.
"""

from __future__ import annotations

from pathlib import Path

from src.utils.config import load_config, resolve_path


def raw_data_dir() -> Path:
    return resolve_path(load_config()["paths"]["raw_dir"])


def processed_data_dir() -> Path:
    return resolve_path(load_config()["paths"]["processed_dir"])


def synthetic_data_dir() -> Path:
    return resolve_path(load_config()["paths"]["synthetic_dir"])


def synthetic_metadata_dir() -> Path:
    return resolve_path(load_config()["paths"]["synthetic_metadata_dir"])


def knowledge_base_dir() -> Path:
    return resolve_path(load_config()["paths"]["knowledge_base_dir"])


def vector_store_dir() -> Path:
    return resolve_path(load_config()["paths"]["vector_store_dir"])


def models_dir() -> Path:
    return resolve_path(load_config()["paths"]["models_dir"])


def reports_dir() -> Path:
    return resolve_path(load_config()["paths"]["reports_dir"])


def ensure_all_dirs_exist() -> None:
    """
    Create every data/model/report directory the app expects, so a fresh
    clone doesn't fail with FileNotFoundError before Phase 2 has even
    generated anything. Called once at app startup (see app.py, Phase 13).
    """
    for path_fn in (
        raw_data_dir,
        processed_data_dir,
        synthetic_data_dir,
        synthetic_metadata_dir,
        knowledge_base_dir,
        vector_store_dir,
        models_dir,
        reports_dir,
    ):
        path_fn().mkdir(parents=True, exist_ok=True)
