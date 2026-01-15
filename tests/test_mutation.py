import pytest

from synapse_mcp.engine.mutation import format_fasta, mutate_fasta, normalize_fasta


def test_normalize_fasta_strips_header():
    fasta = ">header\nACD\nEFG"
    assert normalize_fasta(fasta) == "ACDEFG"


def test_format_fasta_wraps():
    sequence = "A" * 90
    formatted = format_fasta(sequence, header="test")
    lines = formatted.splitlines()
    assert lines[0] == ">test"
    assert "".join(lines[1:]) == sequence


def test_mutate_fasta_replaces_position():
    fasta = ">seq\nACDE"
    wild, mutant = mutate_fasta(fasta, 2, "Y")
    assert wild == "ACDE"
    assert normalize_fasta(mutant) == "AYDE"


def test_mutate_fasta_invalid_position():
    fasta = ">seq\nACDE"
    with pytest.raises(ValueError):
        mutate_fasta(fasta, 0, "Y")

    with pytest.raises(ValueError):
        mutate_fasta(fasta, 10, "Y")


def test_mutate_fasta_invalid_amino_acid():
    fasta = ">seq\nACDE"
    with pytest.raises(ValueError):
        mutate_fasta(fasta, 2, "Z")
