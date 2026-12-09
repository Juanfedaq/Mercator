from mercator_pipeline.registry import load_sources, validate_sources


def test_registry_is_valid():
    sources = load_sources()
    assert "comtrade" in sources
    assert validate_sources(sources) == []
