from __future__ import annotations

import hashlib

from synapse_mcp.engine.base import SynapseEngine, PredictionResult


class DummyEngine(SynapseEngine):
    name = "dummy"

    def predict_single_pair(self, smiles: str, fasta: str) -> PredictionResult:
        score = self._stable_score(smiles, fasta)
        return self.format_prediction(score, smiles, metadata={"mode": "dummy"})

    @staticmethod
    def _stable_score(smiles: str, fasta: str) -> float:
        payload = f"{smiles}::{fasta}".encode("utf-8")
        digest = hashlib.sha256(payload).hexdigest()
        return int(digest[:8], 16) / float(0xFFFFFFFF)
