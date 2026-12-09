import json

from mercator_pipeline.validate import validate_published

DS = "comtrade:hs0901-x-2023:2026-12-09"


def _index(datasets):
    return {
        "generated_at": "2026-12-09T00:00:00+00:00",
        "defaultYear": 2023,
        "partialThreshold": 0.8,
        "products": [],
        "production": [],
        "commodities": {},
        "sources": {},
        "datasets": datasets,
    }


def _slice(ds):
    return {
        "hs": "0901",
        "year": 2023,
        "flows": {"x": {"dataset_id": ds, "total": 10.0, "reporters": 1}},
        "countries": {"BRA": {"rc": 76, "x": [10, None], "xp": [["USA", 4]]}},
        "labels": {},
    }


def test_published_ok_and_provenance_required(tmp_path):
    (tmp_path / "trade/0901").mkdir(parents=True)
    ds_entry = {
        "source": "comtrade",
        "title": "t",
        "retrieved_at": "2026-12-09T00:00:00+00:00",
        "public_url": "https://x.org/",
    }
    (tmp_path / "trade/0901/2023.json").write_text(json.dumps(_slice(DS)))
    (tmp_path / "index.json").write_text(json.dumps(_index({DS: ds_entry})))
    assert validate_published(tmp_path) == []

    # número sem proveniência: dataset_id que o índice não conhece
    (tmp_path / "index.json").write_text(json.dumps(_index({})))
    problems = validate_published(tmp_path)
    assert any("proveniência" in p for p in problems)


def test_published_schema_rejects_bad_shape(tmp_path):
    (tmp_path / "trade/0901").mkdir(parents=True)
    bad = _slice(DS)
    bad["countries"]["BRA"]["x"] = [-1, None]  # valor negativo
    (tmp_path / "trade/0901/2023.json").write_text(json.dumps(bad))
    (tmp_path / "index.json").write_text(json.dumps(_index({})))
    assert any(
        "trade/0901/2023.json" in p and ("minimum" in p.lower() or "less than" in p)
        for p in validate_published(tmp_path)
    )
