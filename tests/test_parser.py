from stock.parser import _clean_float

def test_clean_float_miles():
    assert _clean_float("52,340") == 52340.0
