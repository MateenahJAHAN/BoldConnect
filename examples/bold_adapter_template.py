"""
Template adapter for the BOLD-GPCRs engine.
Implement these functions and expose the module via BOLD_GPCRS_MODULE.
"""


def predict_single_pair(smiles, fasta, model_dir=None, device="cpu"):
    """
    Return a numeric score or a dict with a score-like field.
    """
    raise NotImplementedError("Implement predict_single_pair in your adapter.")


def screen_library(entries, fasta, model_dir=None, device="cpu"):
    """
    Optional: return a list of dicts with at least smiles + score.
    """
    raise NotImplementedError("Implement screen_library in your adapter.")
