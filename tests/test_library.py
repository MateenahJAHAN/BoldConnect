from synapse_mcp.engine.library import load_smiles_library


def test_load_smiles_library(tmp_path):
    csv_path = tmp_path / "library.csv"
    csv_path.write_text(
        "name,smiles,id\n"
        "DrugA,CCO,\n"
        ",CCN,CompoundB\n"
        ",,\n",
        encoding="utf-8",
    )
    entries = load_smiles_library(csv_path)
    assert entries == [
        {"name": "DrugA", "smiles": "CCO"},
        {"name": "CompoundB", "smiles": "CCN"},
    ]
