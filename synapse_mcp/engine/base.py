from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable, Optional, TypedDict, Any


class PredictionResult(TypedDict):
    score: float
    confidence: float
    label: str
    metadata: dict[str, Any]


class LibraryHit(PredictionResult):
    name: str
    smiles: str


class SynapseEngine(ABC):
    name = "base"

    def __init__(self, active_threshold: float = 0.5) -> None:
        self.active_threshold = active_threshold

    @abstractmethod
    def predict_single_pair(self, smiles: str, fasta: str) -> PredictionResult:
        raise NotImplementedError

    def screen_library(
        self, entries: Iterable[dict[str, str]], fasta: str
    ) -> list[LibraryHit]:
        results: list[LibraryHit] = []
        for entry in entries:
            name = entry.get("name", "compound")
            smiles = entry["smiles"]
            prediction = self.predict_single_pair(smiles, fasta)
            hit: LibraryHit = {
                "name": name,
                "smiles": smiles,
                "score": prediction["score"],
                "confidence": prediction["confidence"],
                "label": prediction["label"],
                "metadata": prediction["metadata"],
            }
            results.append(hit)
        results.sort(key=lambda item: item["score"], reverse=True)
        return results

    def format_prediction(
        self,
        score: float,
        smiles: str,
        *,
        name: Optional[str] = None,
        metadata: Optional[dict[str, Any]] = None,
    ) -> PredictionResult:
        normalized_score = self._clamp(score)
        label = "active" if normalized_score >= self.active_threshold else "inactive"
        return {
            "score": normalized_score,
            "confidence": normalized_score,
            "label": label,
            "metadata": {
                "engine": self.name,
                "smiles": smiles,
                "name": name,
                **(metadata or {}),
            },
        }

    @staticmethod
    def _clamp(score: float) -> float:
        return max(0.0, min(1.0, float(score)))
