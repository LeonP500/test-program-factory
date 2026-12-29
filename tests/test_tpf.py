from tpf import run, validate

GOOD = {"test_num": "100", "lower": "0", "upper": "45", "hard_bin": "5"}

def test_good_program_has_no_problems():
    assert validate([GOOD]) == []

def test_swapped_limits_are_caught():
    assert "lower limit" in validate([{**GOOD, "lower": "50"}])[0]

def test_duplicate_numbers_are_caught():
    assert "duplicate" in validate([GOOD, GOOD])[0]

def test_empty_program_fails_closed():
    assert validate([])

def test_yield_and_bins():
    result = run([GOOD], [{"100": "10"}, {"100": "99"}])
    assert result == {"total": 2, "bins": {"1": 1, "5": 1}, "yield_pct": 50.0}
