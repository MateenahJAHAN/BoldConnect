from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"


@dataclass(frozen=True)
class SynapseConfig:
    engine: str
    library_path: Path
    top_k: int
    active_threshold: float
    bold_module: Optional[str]
    bold_model_dir: Optional[Path]
    device: str


def _env_path(var_name: str, default: Path) -> Path:
    value = os.getenv(var_name)
    if not value:
        return default
    return Path(value).expanduser()


def load_config() -> SynapseConfig:
    return SynapseConfig(
        engine=os.getenv("SYNAPSE_ENGINE", "auto"),
        library_path=_env_path(
            "SYNAPSE_LIBRARY_PATH", DATA_DIR / "approved_drugs_sample.csv"
        ),
        top_k=int(os.getenv("SYNAPSE_TOP_K", "25")),
        active_threshold=float(os.getenv("SYNAPSE_ACTIVE_THRESHOLD", "0.5")),
        bold_module=os.getenv("BOLD_GPCRS_MODULE"),
        bold_model_dir=(
            _env_path("BOLD_GPCRS_MODEL_DIR", DATA_DIR / "bold-gpcrs")
            if os.getenv("BOLD_GPCRS_MODEL_DIR")
            else None
        ),
        device=os.getenv("BOLD_GPCRS_DEVICE", "cpu"),
    )
