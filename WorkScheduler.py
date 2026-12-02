# work_scheduler.py
import tkinter as tk
from tkinter import ttk

from app import WorkSchedulerApp
from schedule_reports import (
    build_employee_chart_data,
    build_weekly_staff_coverage,
    format_time_simple,
    friendly_weekday_name,
)
from scheduler_data import (
    DATA_FILE,
    DATE_FMT,
    TIME_FMT,
    clean_old_data,
    ensure_data_file,
    generate_times,
    get_date_months_ago,
    get_store_hours_for_date,
    load_data,
    save_data,
)
from update_manager import (
    APP_VERSION,
    GITHUB_REPO,
    UPDATE_CHECK_URL,
    apply_update,
    check_for_updates,
    version_compare,
)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Work Scheduler")

    # Hide main window initially
    root.withdraw()

    # Set theme for better looking widgets
    style = ttk.Style()
    if "clam" in style.theme_names():
        style.theme_use("clam")

    # Create app - splash screen will be handled by the app itself
    app = WorkSchedulerApp(root)
    root.mainloop()
