from __future__ import annotations

import importlib
import inspect
from typing import Iterable, Any

from synapse_mcp.engine.base import LibraryHit, PredictionResult, SynapseEngine


class BoldGpcrsEngine(SynapseEngine):
    name = "bold-gpcrs"

    def __init__(
        self,
        *,
        module_path: str,
        model_dir: str | None,
        device: str,
        active_threshold: float = 0.5,
    ) -> None:
        super().__init__(active_threshold)
        self.module_path = module_path
        self.model_dir = model_dir
        self.device = device
        self.module = self._load_module(module_path)

    def predict_single_pair(self, smiles: str, fasta: str) -> PredictionResult:
        if not hasattr(self.module, "predict_single_pair"):
            raise AttributeError(
                "BOLD-GPCRs adapter must define predict_single_pair(smiles, fasta, ...)."
            )
        raw = self._call(
            getattr(self.module, "predict_single_pair"),
            smiles,
            fasta,
            model_dir=self.model_dir,
            device=self.device,
        )
        score, metadata = _extract_score(raw)
        metadata.update(self._base_metadata())
        return self.format_prediction(score, smiles, metadata=metadata)

    def screen_library(
        self, entries: Iterable[dict[str, str]], fasta: str
    ) -> list[LibraryHit]:
        if hasattr(self.module, "screen_library"):
            raw = self._call(
                getattr(self.module, "screen_library"),
                list(entries),
                fasta,
                model_dir=self.model_dir,
                device=self.device,
            )
            return self._normalize_library_hits(raw, entries)
        return super().screen_library(entries, fasta)

    def _load_module(self, module_path: str):
        if not module_path:
            raise ValueError(
                "BOLD_GPCRS_MODULE is required for the bold-gpcrs engine."
            )
        return importlib.import_module(module_path)

    @staticmethod
    def _call(func, *args, **kwargs):
        signature = inspect.signature(func)
        filtered = {k: v for k, v in kwargs.items() if k in signature.parameters}
        return func(*args, **filtered)

    def _normalize_library_hits(
        self, raw: Any, entries: Iterable[dict[str, str]]
    ) -> list[LibraryHit]:
        if not isinstance(raw, list):
            raise ValueError("screen_library must return a list of predictions.")
        name_by_smiles = {entry["smiles"]: entry.get("name", "compound") for entry in entries}
        hits: list[LibraryHit] = []
        for item in raw:
            if isinstance(item, dict):
                smiles = item.get("smiles")
                if not smiles:
                    raise ValueError("screen_library results must include smiles.")
                score, metadata = _extract_score(item)
                metadata.update(self._base_metadata())
                prediction = self.format_prediction(
                    score,
                    smiles,
                    name=name_by_smiles.get(smiles, "compound"),
                    metadata=metadata,
                )
                hits.append(
                    {
                        "name": name_by_smiles.get(smiles, "compound"),
                        "smiles": smiles,
                        "score": prediction["score"],
                        "confidence": prediction["confidence"],
                        "label": prediction["label"],
                        "metadata": prediction["metadata"],
                    }
                )
            else:
                raise ValueError("screen_library results must be dicts.")
        hits.sort(key=lambda item: item["score"], reverse=True)
        return hits

    def _base_metadata(self) -> dict[str, Any]:
        return {
            "engine": self.name,
            "model_dir": self.model_dir,
            "device": self.device,
        }


def _extract_score(raw: Any) -> tuple[float, dict[str, Any]]:
    if isinstance(raw, dict):
        for key in ("score", "probability", "prediction", "pred"):
            if key in raw:
                return float(raw[key]), dict(raw)
        raise ValueError("Prediction dict missing score-like field.")
    if isinstance(raw, (float, int)):
        return float(raw), {}
    raise ValueError("Prediction output must be a dict or numeric score.")
