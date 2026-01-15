from synapse_mcp.engine.dummy import DummyEngine


def test_dummy_engine_is_deterministic():
    engine = DummyEngine()
    first = engine.predict_single_pair("CCO", "ACDE")
    second = engine.predict_single_pair("CCO", "ACDE")
    assert first["score"] == second["score"]


def test_dummy_engine_labels_by_threshold():
    engine = DummyEngine(active_threshold=0.0)
    result = engine.predict_single_pair("CCO", "ACDE")
    assert result["label"] == "active"
