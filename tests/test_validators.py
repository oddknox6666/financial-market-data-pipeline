import pytest
from datetime import datetime
from src.extraction import validate_positive_int, validate_date, validate_daterange, validate_sort, validate_ticker, validate_timespan


def test_validate_ticker():
    try: 
        validate_ticker(True)
    except TypeError as type_err: 
        assert "Ticker symbol must be a string" in str(type_err)
    else: 
        raise AssertionError("Expected TypeError for non-string input")
    try: 
        validate_ticker("")
    except ValueError as val_err: 
        assert "Ticker symbol can't be empty or contain any spaces" in str(val_err)
    else: 
        raise AssertionError("Expected ValueError for empty input")
    try: 
        validate_ticker("SNDK ")
    except ValueError as val_err: 
        assert "Ticker symbol can't be empty or contain any spaces" in str(val_err)
    else: 
        raise AssertionError("Expected ValueError for whitespace at end of input")
    try: 
        validate_ticker("SN DK")
    except ValueError as val_err: 
        assert "Ticker symbol can't be empty or contain any spaces" in str(val_err)
    else: 
        raise AssertionError("Expected ValueError for whitespace in middle of input")    
    try: 
        validate_ticker(" SNDK")
    except ValueError as val_err: 
        assert "Ticker symbol can't be empty or contain any spaces" in str(val_err)
    else: 
        raise AssertionError("Expected ValueError for whitespace at beginning input")
    try: 
        validate_ticker("   ")
    except ValueError as val_err: 
        assert "Ticker symbol can't be empty or contain any spaces" in str(val_err)
    else: 
        raise AssertionError("Expected ValueError for all whitespace as input")
    try: 
        validate_ticker("\n")
    except ValueError as val_err: 
        assert "Ticker symbol can't be empty or contain any spaces" in str(val_err)
    else: 
        raise AssertionError("Expected ValueError for newline character")
    # valid input test
    assert validate_ticker("SNDK!") == "SNDK!"   
    assert validate_ticker("SNDK") == "SNDK" 

def test_validate_positive_int():
    try: 
        validate_positive_int(True)
    except TypeError as type_err: 
        assert "Value must be an integer" in str(type_err)
    else: 
        raise AssertionError("Expected TypeError for Boolean input")
    try: 
        validate_positive_int(1.5)
    except TypeError as type_err: 
        assert "Value must be an integer" in str(type_err)
    else: 
        raise AssertionError("Expected TypeError for float type input")
    try: 
        validate_positive_int(-5)
    except ValueError as val_err: 
        assert "Value must be greater than zero" in str(val_err)
    else: 
        raise AssertionError("Expected ValueError for negative integer input")
    try: 
        validate_positive_int(0)
    except ValueError as val_err: 
        assert "Value must be greater than zero" in str(val_err)
    else: 
        raise AssertionError("Expected ValueError for input of 0")
    # valid input test
    assert validate_positive_int(1) == 1
    assert validate_positive_int(5)== 5

def test_date_validator():
    try: 
        validate_date(19780612)
    except TypeError as type_err: 
        assert "Date must be input as a string" in str(type_err)
    else: 
        raise AssertionError("Expected TypeError for int input in date")
    
    try: 
        validate_date("2026125")
    except ValueError as val_err:
        assert "Date must be a valid calendar date in YYYY-MM-DD format" in str(val_err)
    else: 
        raise AssertionError("Expected ValueError for missing hyphens")
    
    try: 
        validate_date("2026-12-5")
    except ValueError as val_err:
        assert "Date must use zero-padded YYYY-MM-DD format" in str(val_err)
    else: 
        raise AssertionError("Expected ValueError for non-padded date")
    
    try:
        validate_date("20241205")
    except ValueError as val_err:
            assert "Date must be a valid calendar date in YYYY-MM-DD format" in str(val_err)
    else: 
        raise AssertionError("Expected ValueError for missing hyphens")

    try:
        validate_date("2026-02-30")
    except ValueError as val_err:
        assert "Date must be a valid calendar date in YYYY-MM-DD format" in str(val_err)
    else: 
        raise AssertionError("Expected ValueError for erroneous year, month, or day")
    
    # valid input test
    assert validate_date("2024-12-05") == datetime(2024, 12, 5)

def test_date_range_validator():
    try: 
        validate_daterange("2026-11-13","2026-10-02")
    except ValueError as val_err: 
        assert "Start date input exceeds end date input" in str(val_err)
    else: 
        raise AssertionError("Expected ValueError for start date being greater than end date")
    # valid input test
    assert validate_daterange("2026-11-13", "2026-11-13") is None
    assert validate_daterange("2026-11-13", "2026-11-14") is None


@pytest.mark.parametrize("timespan", [
    "second",
    "minute",
    "hour",
    "day",
    "week",
    "month",
    "quarter",
    "year"
])
def test_validate_timespan(timespan):
    # valid input test
    assert validate_timespan(timespan) == timespan

@pytest.mark.parametrize("timespan", [
    "True",
    "fortnight",
    "",
    "DAY"
])
def test_validate_timespan_invalid(timespan):
    with pytest.raises(ValueError, match="Timespan must be"):
        validate_timespan(timespan)

@pytest.mark.parametrize("timespan", [
    4,
    True,
    1.5,
    None
])
def test_validate_timespan_invalid_type(timespan):
    with pytest.raises(TypeError, match="Timespan must be a string"):
        validate_timespan(timespan)

def test_validate_sort():
    try: 
        validate_sort(4)
    except TypeError as type_err: 
        assert "Sort value must be a string" in str(type_err)
    else: 
        raise AssertionError("Expected TypeError for invalid type")
    try: 
        validate_sort("incendiary")
    except ValueError as val_err: 
        assert "Sort value must be asc or desc" in str(val_err)
    else: 
        raise AssertionError("Expected ValueError: sort must be asc or desc")        
    # valid input test
    assert validate_sort("asc") == "asc"
    assert validate_sort("desc") == "desc"

