# Adapter contract

Synapse expects a Python module that exports:
- predict_single_pair(smiles, fasta, model_dir=None, device="cpu")
- Optional: screen_library(entries, fasta, model_dir=None, device="cpu")

## Input expectations
- smiles: ligand SMILES string
- fasta: receptor FASTA string (header optional)
- entries: list of dicts with keys "name" (optional) and "smiles"

## Output expectations
predict_single_pair may return:
- float score in [0, 1], or
- dict with a score-like field: score, probability, prediction, or pred

screen_library must return a list of dicts. Each dict must include:
- smiles
- score-like field as above

Additional fields are preserved as metadata.
