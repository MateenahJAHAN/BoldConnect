from __future__ import annotations

from typing import Any, Iterable, Optional

from mcp.server.fastmcp import FastMCP

from synapse_mcp.config import load_config
from synapse_mcp.engine import (
    BoldGpcrsEngine,
    DummyEngine,
    load_smiles_library,
    mutate_fasta,
)
from synapse_mcp.engine.mutation import normalize_fasta

mcp = FastMCP("Synapse", instructions="The neural interface for drug discovery.")

CONFIG = load_config()

def _build_engine():
    engine_choice = CONFIG.engine.lower()
    if engine_choice in ("auto", "bold-gpcrs"):
        if CONFIG.bold_module:
            try:
                return BoldGpcrsEngine(
                    module_path=CONFIG.bold_module,
                    model_dir=str(CONFIG.bold_model_dir) if CONFIG.bold_model_dir else None,
                    device=CONFIG.device,
                    active_threshold=CONFIG.active_threshold,
                )
            except Exception:
                if engine_choice == "bold-gpcrs":
                    raise
        if engine_choice == "auto":
            return DummyEngine(active_threshold=CONFIG.active_threshold)
    if engine_choice == "dummy":
        return DummyEngine(active_threshold=CONFIG.active_threshold)
    raise ValueError(f"Unknown engine: {CONFIG.engine}")


ENGINE = _build_engine()


def _normalize_smiles_entries(
    smiles_list: Iterable[Any],
) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    for item in smiles_list:
        if isinstance(item, str):
            entries.append({"name": "compound", "smiles": item})
        elif isinstance(item, dict):
            smiles = item.get("smiles")
            if not smiles:
                raise ValueError("Each smiles entry must include a smiles field.")
            name = item.get("name", "compound")
            entries.append({"name": name, "smiles": smiles})
        else:
            raise ValueError("smiles_list must contain strings or dicts.")
    return entries


def _parse_position(mutation_pos: Any) -> int:
    if isinstance(mutation_pos, int):
        return mutation_pos
    if isinstance(mutation_pos, str) and mutation_pos.isdigit():
        return int(mutation_pos)
    raise ValueError("mutation_pos must be an integer index (1-based).")


@mcp.tool()
def predict_single_pair(smiles: str, fasta: str) -> dict[str, Any]:
    """Predict activity for a single ligand-receptor pair."""
    prediction = ENGINE.predict_single_pair(smiles, fasta)
    return {
        "smiles": smiles,
        "sequence_length": len(normalize_fasta(fasta)),
        "prediction": prediction,
    }


@mcp.tool()
def screen_library(
    fasta: str,
    smiles_list: Optional[list[Any]] = None,
    top_k: Optional[int] = None,
) -> dict[str, Any]:
    """Screen a library against a receptor sequence."""
    if smiles_list is not None:
        entries = _normalize_smiles_entries(smiles_list)
        source = "custom"
    else:
        entries = load_smiles_library(CONFIG.library_path)
        source = "approved_drugs_sample"
    results = ENGINE.screen_library(entries, fasta)
    limit = top_k or CONFIG.top_k
    return {
        "source": source,
        "library_size": len(entries),
        "top_k": limit,
        "hits": results[:limit],
    }


@mcp.tool()
def predict_mutation_impact(
    smiles: str, wild_type_fasta: str, mutation_pos: Any, new_aa: str
) -> dict[str, Any]:
    """Predict impact of a mutation on ligand activity."""
    position = _parse_position(mutation_pos)
    wild_sequence, mutant_fasta = mutate_fasta(wild_type_fasta, position, new_aa)
    wild_pred = ENGINE.predict_single_pair(smiles, wild_type_fasta)
    mutant_pred = ENGINE.predict_single_pair(smiles, mutant_fasta)
    delta = mutant_pred["score"] - wild_pred["score"]
    return {
        "smiles": smiles,
        "mutation_pos": position,
        "wild_type_length": len(wild_sequence),
        "new_aa": new_aa.upper(),
        "wild_type": wild_pred,
        "mutant": mutant_pred,
        "delta": delta,
    }


def run() -> None:
    mcp.run()


if __name__ == "__main__":
    run()
