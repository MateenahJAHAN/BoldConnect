from __future__ import annotations

import csv
from pathlib import Path


def load_smiles_library(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(f"SMILES library not found at {path}")
    entries: list[dict[str, str]] = []
    with path.open("r", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            smiles = (row.get("smiles") or "").strip()
            if not smiles:
                continue
            name = (row.get("name") or row.get("id") or "compound").strip()
            entries.append({"name": name, "smiles": smiles})
    return entries
