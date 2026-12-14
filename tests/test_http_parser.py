
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from email.utils import format_datetime
from src.extraction import parse_retry_after

print(f'Retry logic given an integer passed as a string: {parse_retry_after('30')}')
print(f'Retry logic given None: {parse_retry_after(None)}')
print(f'Retry logic given a negative integer passed as a string: {parse_retry_after('-5')}')

assert parse_retry_after("") is None
assert parse_retry_after("   ") is None
assert parse_retry_after("inf") is None
assert parse_retry_after("nan") is None
assert parse_retry_after("invalid") is None
assert parse_retry_after("0") == 0.0

print("Parser edge-case tests passed!")

# create a date 30 seconds into the future
future_date = datetime.now(timezone.utc) + timedelta(seconds=30)

# convert the date into an http-date string
header_value = format_datetime(future_date, usegmt=True)

# pass that string into our parser
result = parse_retry_after(header_value)

print(f"Generated header: {header_value}")
print(f"Parsed retry delay: {result}")

assert 28 <= result <= 30 