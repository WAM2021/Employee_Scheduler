"""Persistence and shared schedule data helpers."""
import calendar
import json
import os
from datetime import date, datetime, timedelta

DATA_FILE = "employees.json"
DATE_FMT = "%Y-%m-%d"
TIME_FMT = "%I:%M %p"

def ensure_data_file():
    if not os.path.exists(DATA_FILE):
        template = {
            "employees": [],
            "schedule": {},  # monthly keyed schedule: "YYYY-MM": { "YYYY-MM-DD": [ {employee,start,end}, ... ] }
            "store_hours": {
                "monday": ("8:30 AM", "7:00 PM"),
                "tuesday": ("8:30 AM", "7:00 PM"),
                "wednesday": ("8:30 AM", "7:00 PM"),
                "thursday": ("8:30 AM", "7:00 PM"),
                "friday": ("8:30 AM", "7:00 PM"),
                "saturday": ("9:00 AM", "3:00 PM"),
                "sunday": None  # closed
            }
        }
        with open(DATA_FILE, "w") as f:
            json.dump(template, f, indent=4)

def load_data():
    ensure_data_file()
    with open(DATA_FILE, "r") as f:
        data = json.load(f)

    # Ensure store_hours exists (for backwards compatibility)
    if "store_hours" not in data:
        data["store_hours"] = {
            "monday": ("8:30 AM", "7:00 PM"),
            "tuesday": ("8:30 AM", "7:00 PM"),
            "wednesday": ("8:30 AM", "7:00 PM"),
            "thursday": ("8:30 AM", "7:00 PM"),
            "friday": ("8:30 AM", "7:00 PM"),
            "saturday": ("9:00 AM", "3:00 PM"),
            "sunday": None
        }
        save_data(data)

    # Clean old schedule entries and requested days off older than 6 months
    if clean_old_data(data, months=6):
        save_data(data)

    return data

def save_data(data):
    clean_old_data(data, months=6)
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def get_date_months_ago(reference_date, months):
    """Return a date that is `months` months before the reference date."""
    year = reference_date.year
    month = reference_date.month - months
    while month <= 0:
        month += 12
        year -= 1
    day = min(reference_date.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)

def clean_old_data(data, months=6):
    """Remove scheduled shifts and requested time off older than the cutoff date."""
    cutoff_date = get_date_months_ago(date.today(), months)
    removed_any = False

    # Clean old scheduled shifts
    schedule = data.get("schedule", {})
    if isinstance(schedule, dict):
        for month_key in list(schedule.keys()):
            month_data = schedule.get(month_key)
            if not isinstance(month_data, dict):
                continue
            for day_str in list(month_data.keys()):
                try:
                    day_dt = datetime.strptime(day_str, DATE_FMT).date()
                except Exception:
                    continue
                if day_dt < cutoff_date:
                    del month_data[day_str]
                    removed_any = True
            if not month_data:
                del schedule[month_key]
        data["schedule"] = schedule

    # Clean old requested days off for each employee
    for emp in data.get("employees", []):
        requested_off = emp.get("requested_days_off", [])
        if not isinstance(requested_off, list):
            continue
        cleaned_requests = []
        for request in requested_off:
            request_date = None

            if isinstance(request, dict):
                request_date = request.get("date")
            elif isinstance(request, str):
                request_date = request

            if not request_date:
                continue

            try:
                request_dt = datetime.strptime(request_date, DATE_FMT).date()
            except Exception:
                cleaned_requests.append(request)
                continue

            if request_dt >= cutoff_date:
                cleaned_requests.append(request)
            else:
                removed_any = True
        emp["requested_days_off"] = cleaned_requests

    return removed_any

def generate_times(start_str, end_str, interval_minutes=30):
    """Return list of times between start and end inclusive formatted with TIME_FMT."""
    start_dt = datetime.strptime(start_str, TIME_FMT)
    end_dt = datetime.strptime(end_str, TIME_FMT)
    times = []
    current = start_dt
    while current <= end_dt:
        times.append(current.strftime(TIME_FMT))
        current += timedelta(minutes=interval_minutes)
    return times

def get_store_hours_for_date(date_str, store_hours_data, store_modifications=None):
    """Get store hours for a specific date based on day of week and modifications."""
    try:
        # First check for store modifications on this specific date
        if store_modifications and date_str in store_modifications:
            modification = store_modifications[date_str]
            if modification["type"] == "closure":
                # Store is closed this day due to modification
                return None
            elif modification["type"] == "modified_hours":
                # Return modified hours
                return [modification["opening_time"], modification["closing_time"]]

        # No modifications, check regular store hours
        date_obj = datetime.strptime(date_str, DATE_FMT)
        day_name = date_obj.strftime('%A').lower()
        store_hours = store_hours_data.get(day_name)

        if store_hours is None:
            # Store is closed this day
            return None
        elif isinstance(store_hours, list) and len(store_hours) == 2:
            return store_hours
        else:
            # Fallback to default hours
            return ["8:30 AM", "7:00 PM"]
    except Exception:
        # Fallback to default hours on any JSON/data parsing error
        return ["8:30 AM", "7:00 PM"]
