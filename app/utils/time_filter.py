from datetime import datetime, timedelta

def is_recent(date_obj):
    # TEMPORARY FIX: Return True to see if articles start appearing.
    # If articles start appearing, the date parsing is the main issue.
    if date_obj is None:
        return True # <-- Allow articles with no date to pass filter for debugging
    if not isinstance(date_obj, datetime):
        return False
    return date_obj >= (datetime.utcnow() - timedelta(hours=24))