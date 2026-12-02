"""Schedule analytics and report formatting helpers."""
from datetime import date, datetime, timedelta

from scheduler_data import DATE_FMT, TIME_FMT, get_store_hours_for_date

def build_weekly_staff_coverage(data, week_start):
    """Build coverage intervals and summary totals for the Monday of a selected week."""
    rows = []
    open_hours = covered_hours = uncovered_hours = staff_hours = 0.0
    schedule = data.get("schedule", {})

    for day_offset in range(7):
        day = week_start + timedelta(days=day_offset)
        day_str = day.strftime(DATE_FMT)
        day_label = day.strftime("%A, %b %d")
        store_hours = get_store_hours_for_date(
            day_str,
            data.get("store_hours", {}),
            data.get("store_modifications", {}))
        if not store_hours:
            rows.append((day_label, "Closed", "-", "No store hours", "closed"))
            continue

        try:
            opening = datetime.combine(
                day, datetime.strptime(store_hours[0], TIME_FMT).time())
            closing = datetime.combine(
                day, datetime.strptime(store_hours[1], TIME_FMT).time())
        except (ValueError, TypeError):
            rows.append((day_label, "Unavailable", "-", "Invalid store hours", "closed"))
            continue
        if closing <= opening:
            closing += timedelta(days=1)
        open_hours += (closing - opening).total_seconds() / 3600

        shifts = []
        for shift_day in (day - timedelta(days=1), day):
            shift_day_str = shift_day.strftime(DATE_FMT)
            day_shifts = schedule.get(shift_day.strftime("%Y-%m"), {}).get(
                shift_day_str, [])
            for shift in day_shifts:
                try:
                    shift_start = datetime.combine(
                        shift_day, datetime.strptime(shift.get("start", ""), TIME_FMT).time())
                    shift_end = datetime.combine(
                        shift_day, datetime.strptime(shift.get("end", ""), TIME_FMT).time())
                    if shift_end <= shift_start:
                        shift_end += timedelta(days=1)
                    if shift_start < closing and shift_end > opening:
                        shifts.append((
                            str(shift.get("employee") or "Unknown"),
                            shift_start,
                            shift_end))
                except (ValueError, TypeError, AttributeError):
                    continue

        boundaries = {opening, closing}
        slot = opening
        while slot < closing:
            boundaries.add(slot)
            slot = min(slot + timedelta(minutes=30), closing)
        for _, shift_start, shift_end in shifts:
            if opening < shift_start < closing:
                boundaries.add(shift_start)
            if opening < shift_end < closing:
                boundaries.add(shift_end)

        ordered_boundaries = sorted(boundaries)
        for interval_start, interval_end in zip(
                ordered_boundaries, ordered_boundaries[1:]):
            midpoint = interval_start + (interval_end - interval_start) / 2
            active_employees = sorted({
                name for name, shift_start, shift_end in shifts
                if shift_start <= midpoint < shift_end
            })
            interval_hours = (interval_end - interval_start).total_seconds() / 3600
            if active_employees:
                covered_hours += interval_hours
                staff_hours += interval_hours * len(active_employees)
            else:
                uncovered_hours += interval_hours

            rows.append((
                day_label,
                f"{interval_start.strftime(TIME_FMT)} - {interval_end.strftime(TIME_FMT)}",
                len(active_employees),
                ", ".join(active_employees) if active_employees else "No staff scheduled",
                "covered" if active_employees else "uncovered"))

    return rows, {
        "open_hours": open_hours,
        "covered_hours": covered_hours,
        "uncovered_hours": uncovered_hours,
        "staff_hours": staff_hours,
    }

def build_employee_chart_data(data, employee_name, start_date, end_date):
    """Aggregate one employee's hours and shift counts within an inclusive date range."""
    monthly_hours = {}
    weekly_hours = {}
    shift_distribution = {
        "Morning Shifts": 0,
        "Afternoon Shifts": 0,
        "Evening Shifts": 0,
    }

    month_cursor = date(start_date.year, start_date.month, 1)
    last_month = date(end_date.year, end_date.month, 1)
    while month_cursor <= last_month:
        monthly_hours[month_cursor] = 0.0
        if month_cursor.month == 12:
            month_cursor = date(month_cursor.year + 1, 1, 1)
        else:
            month_cursor = date(month_cursor.year, month_cursor.month + 1, 1)

    current_day = start_date - timedelta(days=start_date.weekday())
    while current_day <= end_date:
        weekly_hours[current_day] = 0.0
        current_day += timedelta(days=7)

    for month_data in data.get("schedule", {}).values():
        if not isinstance(month_data, dict):
            continue
        for day_str, shifts in month_data.items():
            try:
                shift_date = datetime.strptime(day_str, DATE_FMT).date()
            except (TypeError, ValueError):
                continue
            if shift_date < start_date or shift_date > end_date or not isinstance(shifts, list):
                continue

            for shift in shifts:
                if not isinstance(shift, dict) or shift.get("employee") != employee_name:
                    continue
                try:
                    start_time = datetime.strptime(shift.get("start", ""), TIME_FMT)
                    end_time = datetime.strptime(shift.get("end", ""), TIME_FMT)
                except (TypeError, ValueError):
                    continue

                if end_time <= start_time:
                    end_time += timedelta(days=1)
                hours = (end_time - start_time).total_seconds() / 3600
                month_key = date(shift_date.year, shift_date.month, 1)
                week_key = shift_date - timedelta(days=shift_date.weekday())
                monthly_hours[month_key] = monthly_hours.get(month_key, 0.0) + hours
                weekly_hours[week_key] = weekly_hours.get(week_key, 0.0) + hours

                start_hour = start_time.hour
                if start_hour < 12:
                    shift_distribution["Morning Shifts"] += 1
                elif start_hour < 17:
                    shift_distribution["Afternoon Shifts"] += 1
                else:
                    shift_distribution["Evening Shifts"] += 1

    return (
        sorted(monthly_hours.items()),
        shift_distribution,
        sorted(weekly_hours.items()))

def friendly_weekday_name(dt):
    return dt.strftime("%A")  # 'Monday' etc.

def format_time_simple(time_str):
    """Convert '7:00 PM' format to '7' or '7:30' format."""
    try:
        dt = datetime.strptime(time_str, TIME_FMT)
        hour = dt.hour
        if hour > 12:
            hour -= 12
        elif hour == 0:
            hour = 12
        if dt.minute == 0:
            return str(hour)
        return f"{hour}:{dt.minute:02d}"
    except ValueError:
        return time_str  # Return original if parsing fails
