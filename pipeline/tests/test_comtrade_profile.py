"""Perfil por capítulo HS2: só anos completos; soma dos capítulos; espelho para quem não reportou."""

from mercator_pipeline.sources.comtrade.profile import build_profiles, complete_years

from .test_comtrade_mirror import _con


def test_complete_years_needs_every_chapter_in_both_flows():
    slugs = {f"hs{c}-{f}-2023" for c in ("01", "02") for f in ("x", "m")} | {"hs01-x-2024", "hs02-x-2024"}
    assert complete_years(["01", "02"], slugs, [2023, 2024]) == [2023]


def test_profile_sums_chapters_and_mirrors_non_reporters():
    con = _con()
    # copia as linhas de 2709 como se fossem do capítulo 27
    con.execute(
        "insert into trade_flows select * replace ('27' as hs_code) from trade_flows where hs_code = '2709'"
    )
    prof, _ = build_profiles(con, [2023])
    sau = prof["SAU"]["x"]["2023"]
    assert sau["t"] == 100 and sau["c"] == [["27", 100]] and sau["p"] == [["CHN", 100]] and "n" not in sau
    rus = prof["RUS"]["x"]["2023"]
    assert rus["t"] == 80 and rus["n"] == 2 and rus["p"] == [["CHN", 50], ["IND", 30]]
    assert [prof[c]["x"]["2023"]["r"] for c in ("SAU", "RUS")] == [1, 2]
    assert prof["RUS"]["pc"] == 643 and prof["SAU"]["rc"] == 682
