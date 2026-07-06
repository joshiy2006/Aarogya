from datetime import datetime, date, timedelta, time

# Accepts availability value stored in DB and returns a list of slot strings.
def _slots_from_value(val):
    if not val:
        return []
    if isinstance(val, list):
        return [str(s).strip() for s in val if s]
    if isinstance(val, str):
        return [s.strip() for s in val.split(',') if s.strip()]
    return []

# helper: convert a slot string like "9-10" to a start hour (int) and end hour (int)

def _slot_start_end(slot_str):
    try:
        start_str, end_str = slot_str.split('-')

        if start_str in ['9', '10', '11']:
            start_hour = int(start_str)   
            end_hour = int(end_str)         

        else:
            start_hour = int(start_str) + 12
            end_hour = int(end_str) + 12

        start = time(start_hour, 0)
        end = time(end_hour, 0)

        return start, end

    except Exception:
        return None, None
