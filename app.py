"""Composed application class assembled from focused UI mixins."""
from app_shell import AppShellMixin
from employee_management import EmployeeManagementMixin
from notes_ui import NotesUIMixin
from preferences_ui import PreferencesUIMixin
from schedule_management import ScheduleManagementMixin


class WorkSchedulerApp(
    AppShellMixin,
    EmployeeManagementMixin,
    ScheduleManagementMixin,
    PreferencesUIMixin,
    NotesUIMixin,
):
    """Employee scheduling application."""
