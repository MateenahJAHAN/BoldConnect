# Architecture

Synapse translates human language into GPCR bioactivity predictions.

## Layers
1. Engine (hidden)
   - BOLD-GPCRs feature generation and classifier inference
   - Containerized to keep dependencies stable
2. Synapse MCP server
   - FastMCP exposes tools for prediction, screening, and mutation impact
   - Adapter layer normalizes outputs from the engine
3. User experience
   - AI agent calls tools directly over MCP stdio

## Key flows
- Orphan Cracker: screen an approved-drug library against a receptor sequence.
- Virtual Mutator: mutate a receptor residue and compare activity deltas.
