# Synapse
Chat with your receptors: an AI agent tool for ligand discovery.
The neural interface for drug discovery.

Synapse turns the BOLD-GPCRs model into a simple MCP tool that any AI agent can use.
Instead of writing code, you can ask:
"I have a list of 500 molecules. Which ones will activate this orphan receptor?"

## What you get
- A FastMCP server exposing three tools for ligand activity prediction.
- A Dockerized, one-command runtime.
- A built-in approved-drug library sample to demo orphan screening.
- A clean adapter layer so the heavy BOLD-GPCRs engine can live in its own container.

## Quickstart (Docker)
1. Build the image:
   - `docker build -t synapse-mcp .`
2. Run the MCP server:
   - `docker run --rm -i synapse-mcp`

Configure your MCP client (Claude/Cursor) to call the Docker command above.
The server runs on stdio, so the client should launch the command directly.

## Local run (Python)
1. Install dependencies:
   - `python3 -m pip install -r requirements.txt`
2. Run the server:
   - `python3 -m synapse_mcp.server`

## Tools exposed to AI agents
1. `predict_single_pair(smiles, fasta)`
   - Returns a prediction score for a ligand-receptor pair.
2. `screen_library(fasta, smiles_list=None, top_k=None)`
   - If `smiles_list` is omitted, Synapse uses the built-in approved-drug sample library.
   - Returns the top hits ranked by score.
3. `predict_mutation_impact(smiles, wild_type_fasta, mutation_pos, new_aa)`
   - Mutates the receptor sequence at the given 1-based position.
   - Compares wild-type vs mutant activity.

## Getting the BOLD-GPCRs model
Download the model and code from Zenodo:
- DOI: 10.5281/zenodo.16740418
- Use the helper script:
  - `python scripts/download_zenodo.py --output-dir data/zenodo`

## Wiring Synapse to the real engine
Synapse uses a small adapter layer. Point it at your BOLD-GPCRs code:

1. Ensure the BOLD-GPCRs code is available on `PYTHONPATH`.
2. Set the module that exposes:
   - `predict_single_pair(smiles, fasta, model_dir=None, device="cpu")`
   - (Optional) `screen_library(entries, fasta, model_dir=None, device="cpu")`
3. Export environment variables:
   - `BOLD_GPCRS_MODULE=bold_gpcrs_adapter`
   - `BOLD_GPCRS_MODEL_DIR=/path/to/weights`
   - `BOLD_GPCRS_DEVICE=cpu`
4. Select the engine:
   - `SYNAPSE_ENGINE=bold-gpcrs`

If no BOLD adapter is configured, Synapse falls back to a deterministic dummy engine
so that the MCP tooling works end-to-end.

Adapter references:
- `docs/adapter_contract.md`
- `examples/bold_adapter_template.py`

## Orphan Cracker workflow
The `screen_library` tool runs the built-in drug sample against a sequence.
To use a full DrugBank library, create a CSV with:

```
name,smiles
DrugA,CCO
DrugB,CCN
```

Then point Synapse at it:
`SYNAPSE_LIBRARY_PATH=/path/to/approved_drugs.csv`

## Virtual Mutator workflow
`predict_mutation_impact` expects a 1-based index position and a single-letter
amino acid. GPCRdb numbering (like 3.50) is not supported yet.

## Configuration
Environment variables:
- `SYNAPSE_ENGINE`: auto | dummy | bold-gpcrs
- `SYNAPSE_LIBRARY_PATH`: CSV file for library screening
- `SYNAPSE_TOP_K`: number of hits to return (default 25)
- `SYNAPSE_ACTIVE_THRESHOLD`: score threshold for "active" calls
- `BOLD_GPCRS_MODULE`: Python module path for the adapter
- `BOLD_GPCRS_MODEL_DIR`: model weights directory
- `BOLD_GPCRS_DEVICE`: cpu or cuda

## Demo video checklist
Record a 30-second screen capture:
1. Paste a receptor FASTA into your AI agent.
2. Ask it to call `screen_library`.
3. Show the top hit and confidence.

## Testing
1. Install dev dependencies:
   - `python3 -m pip install -r requirements-dev.txt`
2. Run unit tests:
   - `python3 -m pytest`
3. Run MCP smoke test:
   - `python3 scripts/mcp_smoke_test.py`

## Anthropic Haiku demo
If you have an Anthropic API key:
1. Export the key:
   - `export ANTHROPIC_API_KEY=...`
2. Run the demo:
   - `python3 scripts/anthropic_haiku_test.py`

The script will call the MCP server via stdio and use Claude Haiku to request
tool calls, returning a short summary of the top hits.

## Docs
- `docs/architecture.md`

## Disclaimer
This repository ships only the MCP interface and demo library. You must supply
the BOLD-GPCRs model and any licensed datasets yourself.

<!-- portfolio-navigation -->
## Repository guide

- **Code and notebooks** · [bold_adapter_template.py](examples/bold_adapter_template.py), [scripts](scripts), [synapse_mcp](synapse_mcp), [tests](tests)
- **Data** · [approved_drugs_sample.csv](data/approved_drugs_sample.csv)
- **Papers and reports** · [bold-gpcrs-a-transformer-powered-app-for-predicting-ligand-bioactivity-and-mutational-effects-across-class-a-gpcrs.pdf](bold-gpcrs-a-transformer-powered-app-for-predicting-ligand-bioactivity-and-mutational-effects-across-class-a-gpcrs.pdf)
- **Documentation and notes** · [CHANGELOG.md](CHANGELOG.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), [docs](docs)

<!-- /portfolio-navigation -->

