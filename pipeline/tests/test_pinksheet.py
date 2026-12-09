from mercator_pipeline.sources.wb_pinksheet.publish import UNIT


def test_unit_regex_accepts_spaces():
    assert UNIT.match("($/troy oz)").group(1) == "troy oz"
    assert UNIT.match("($/mmbtu)").group(1) == "mmbtu"
    assert UNIT.match("($/mt)").group(1) == "mt"
