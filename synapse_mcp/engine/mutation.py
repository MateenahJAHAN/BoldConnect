from __future__ import annotations

from textwrap import wrap

VALID_AA = set("ACDEFGHIKLMNPQRSTVWY")


def normalize_fasta(fasta: str) -> str:
    lines = [line.strip() for line in fasta.splitlines() if line.strip()]
    sequence = "".join(line for line in lines if not line.startswith(">"))
    return sequence.upper()


def format_fasta(sequence: str, header: str = "synapse_mutant") -> str:
    chunks = wrap(sequence, width=80)
    return "\n".join([f">{header}"] + chunks)


def mutate_fasta(fasta: str, position: int, new_aa: str) -> tuple[str, str]:
    if position <= 0:
        raise ValueError("mutation_pos must be a 1-based index.")
    sequence = normalize_fasta(fasta)
    if position > len(sequence):
        raise ValueError("mutation_pos exceeds sequence length.")
    new_aa = new_aa.upper()
    if new_aa not in VALID_AA:
        raise ValueError("new_aa must be a valid amino acid letter.")
    mutated_sequence = (
        sequence[: position - 1] + new_aa + sequence[position:]
    )
    return sequence, format_fasta(mutated_sequence)
