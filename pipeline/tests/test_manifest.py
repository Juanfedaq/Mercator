from datetime import UTC, datetime

import pytest

from mercator_pipeline.manifest import Manifest, make_dataset_id, scrub_url, store_raw


def test_scrub_url_removes_secrets():
    url = "https://api.example.org/data?reporter=76&subscription-key=SECRET&year=2023"
    assert "SECRET" not in scrub_url(url)
    assert "reporter=76" in scrub_url(url)


def test_dataset_id_format():
    d = datetime(2026, 12, 9, tzinfo=UTC)
    assert make_dataset_id("comtrade", "annual-hs2-2023", d) == "comtrade:annual-hs2-2023:2026-12-09"
    with pytest.raises(ValueError):
        make_dataset_id("Comtrade", "x", d)


def test_store_raw_roundtrip(tmp_path):
    m = store_raw(
        source_id="comtrade",
        slug="test",
        title="t",
        public_url="https://x.org/?token=abc&a=1",
        query={"a": 1, "apiKey": "nope"},
        content=b"hello",
        extension="json",
        retrieved=datetime(2026, 12, 9, tzinfo=UTC),
        raw_dir=tmp_path / "raw",
        manifest_dir=tmp_path / "manifests",
    )
    again = Manifest.read(tmp_path / "manifests" / m.filename)
    assert again == m
    assert "token" not in again.public_url and "apiKey" not in again.query
    assert again.files[0].bytes == 5


def test_default_year_skips_partial():
    from mercator_pipeline.sources.comtrade.publish import default_year

    assert default_year({2022: 150, 2023: 148, 2024: 100}) == 2023
    assert default_year({2023: 100, 2024: 95}) == 2024


def test_default_year_old_low_coverage_is_not_partial():
    from mercator_pipeline.sources.comtrade.publish import default_year

    # 2020 tem menos países, mas é anterior ao melhor ano: não é "parcial"
    assert default_year({2020: 79, 2023: 91, 2024: 83}) == 2024
