"""Core application lifecycle, dialogs, settings, and update UI."""
import sys
from datetime import date
import tkinter as tk
from tkinter import messagebox, ttk

from scheduler_data import load_data, save_data
from update_manager import (
    APP_VERSION,
    GITHUB_REPO,
    apply_update,
    check_for_updates,
    version_compare,
)

class AppShellMixin:
    def __init__(self, root):
        self.root = root
        self.root.title("Work Scheduler")  # No version for testing

        # Set initial window size and maximize to fullscreen
        self.root.geometry("1024x768")  # Fallback size
        self.root.state('zoomed')  # Maximize window (Windows equivalent of fullscreen)

        # Dark palette with clear contrast and restrained blue accents.
        self.colors = {
            'primary': '#38bdf8',
            'primary_dark': '#0284c7',
            'secondary': '#475569',
            'background': '#0b1120',
            'surface': '#111827',
            'surface_alt': '#1f2937',
            'text_primary': '#f8fafc',
            'text_secondary': '#cbd5e1',
            'text_muted': '#94a3b8',
            'success': '#10b981',
            'warning': '#f59e0b',
            'danger': '#ef4444',
            'border': '#334155',
            'accent': '#a78bfa'
        }

        # Add error handling for color access
        def get_color(self, key, fallback='#000000'):
            """Safely get a color from the palette with fallback"""
            return self.colors.get(key, fallback)

        # Bind the method to the instance
        self.get_color = get_color.__get__(self, type(self))

        # Set modern background for main window
        self.root.configure(bg=self.colors['background'])

        self.style = ttk.Style()
        self.style.configure(
            'TNotebook',
            background=self.colors['surface'],
            borderwidth=0,
            tabmargins=[4, 8, 4, 0],
        )
        self.style.configure(
            'TNotebook.Tab',
            background=self.colors['surface_alt'],
            foreground=self.colors['text_secondary'],
            padding=[20, 11],
            borderwidth=0,
            font=('Segoe UI', 10, 'bold'),
        )
        self.style.map(
            'TNotebook.Tab',
            background=[
                ('selected', self.colors['primary_dark']),
                ('active', self.colors['surface']),
            ],
            foreground=[
                ('selected', self.colors['text_primary']),
                ('active', self.colors['text_primary']),
            ],
        )
        self.style.configure(
            'TFrame',
            background=self.colors['surface'],
            bordercolor=self.colors['border'],
        )
        self.style.configure(
            'TLabel',
            background=self.colors['surface'],
            foreground=self.colors['text_primary'],
            font=('Segoe UI', 10),
        )
        self.style.configure(
            'TLabelframe',
            background=self.colors['surface'],
            bordercolor=self.colors['border'],
        )
        self.style.configure(
            'TLabelframe.Label',
            background=self.colors['surface'],
            foreground=self.colors['text_secondary'],
            font=('Segoe UI', 10, 'bold'),
        )
        self.style.configure(
            'TButton',
            background=self.colors['surface_alt'],
            foreground=self.colors['text_primary'],
            bordercolor=self.colors['border'],
            focuscolor=self.colors['primary'],
            padding=(12, 8),
            font=('Segoe UI', 10),
        )
        self.style.map(
            'TButton',
            background=[
                ('disabled', self.colors['surface']),
                ('pressed', self.colors['primary_dark']),
                ('active', self.colors['primary']),
            ],
            foreground=[
                ('disabled', self.colors['text_muted']),
                ('pressed', 'white'),
                ('active', 'white'),
            ],
        )
        self.style.configure(
            'TEntry',
            fieldbackground=self.colors['surface_alt'],
            foreground=self.colors['text_primary'],
            bordercolor=self.colors['border'],
            lightcolor=self.colors['border'],
            darkcolor=self.colors['border'],
            padding=(8, 6),
        )
        self.style.map(
            'TEntry',
            fieldbackground=[('disabled', self.colors['surface'])],
            foreground=[('disabled', self.colors['text_muted'])],
            bordercolor=[('focus', self.colors['primary'])],
        )
        self.style.configure(
            'TCombobox',
            fieldbackground=self.colors['surface_alt'],
            background=self.colors['surface_alt'],
            bordercolor=self.colors['border'],
            arrowcolor=self.colors['text_secondary'],
            focuscolor=self.colors['primary'],
            foreground=self.colors['text_primary'],
            padding=(8, 6),
        )
        self.style.map(
            'TCombobox',
            fieldbackground=[
                ('disabled', self.colors['surface']),
                ('readonly', self.colors['surface_alt']),
            ],
            selectbackground=[
                ('disabled', self.colors['surface']),
                ('readonly', self.colors['primary_dark']),
            ],
            selectforeground=[
                ('disabled', self.colors['text_muted']),
                ('readonly', 'white'),
            ],
            foreground=[
                ('disabled', self.colors['text_muted']),
                ('readonly', self.colors['text_primary']),
            ],
        )
        self.style.configure(
            'TSpinbox',
            fieldbackground=self.colors['surface_alt'],
            background=self.colors['surface_alt'],
            foreground=self.colors['text_primary'],
            arrowcolor=self.colors['text_secondary'],
            bordercolor=self.colors['border'],
            padding=(8, 6),
        )
        self.style.configure(
            'TCheckbutton',
            background=self.colors['surface'],
            foreground=self.colors['text_primary'],
            focuscolor=self.colors['primary'],
            padding=4,
        )
        self.style.map(
            'TCheckbutton',
            background=[('active', self.colors['surface'])],
            foreground=[('disabled', self.colors['text_muted'])],
        )
        self.style.configure(
            'TRadiobutton',
            background=self.colors['surface'],
            foreground=self.colors['text_primary'],
            focuscolor=self.colors['primary'],
            padding=4,
        )
        self.style.map(
            'TRadiobutton',
            background=[('active', self.colors['surface'])],
            foreground=[('disabled', self.colors['text_muted'])],
        )
        self.style.configure(
            'TScrollbar',
            background=self.colors['surface_alt'],
            troughcolor=self.colors['background'],
            bordercolor=self.colors['background'],
            arrowcolor=self.colors['text_secondary'],
            lightcolor=self.colors['surface_alt'],
            darkcolor=self.colors['surface_alt'],
        )
        self.style.map(
            'TScrollbar',
            background=[('active', self.colors['primary_dark'])],
        )
        self.style.configure(
            'TScale',
            background=self.colors['surface'],
            troughcolor=self.colors['surface_alt'],
            bordercolor=self.colors['surface'],
            lightcolor=self.colors['surface'],
            darkcolor=self.colors['surface'],
            sliderlength=18,
        )
        self.style.configure(
            'Treeview',
            background=self.colors['surface_alt'],
            fieldbackground=self.colors['surface_alt'],
            foreground=self.colors['text_primary'],
            bordercolor=self.colors['border'],
            rowheight=30,
            font=('Segoe UI', 10),
        )
        self.style.map(
            'Treeview',
            background=[('selected', self.colors['primary_dark'])],
            foreground=[('selected', 'white')],
        )
        self.style.configure(
            'Treeview.Heading',
            background=self.colors['surface'],
            foreground=self.colors['text_secondary'],
            bordercolor=self.colors['border'],
            font=('Segoe UI', 9, 'bold'),
            padding=(8, 7),
        )
        self.style.map(
            'Treeview.Heading',
            background=[('active', self.colors['surface_alt'])],
            foreground=[('active', self.colors['text_primary'])],
        )
        self.style.configure(
            'TProgressbar',
            background=self.colors['primary'],
            troughcolor=self.colors['surface_alt'],
            bordercolor=self.colors['surface_alt'],
            lightcolor=self.colors['primary'],
            darkcolor=self.colors['primary'],
        )
        self.style.configure(
            'TSeparator',
            background=self.colors['border'],
        )

        # Initialize size parameters
        self.min_font_size = 8
        self.max_font_size = 24
        self._resize_timer = None
        self._last_width = 0
        self._last_height = 0
        self._last_calendar_size = None  # Track calendar size for smart resize
        self._cached_font_sizes = {}

        # List to track schedule labels that need to be updated during resize
        self.schedule_labels = []

        # Auto-save controls for Employee Manager
        self._auto_save_timer = None
        self._suspend_auto_save = False

        # Initialize font-trackable widget lists
        self.employee_tab_widgets = {
            'headers': [],
            'labels': [],
            'buttons': [],
            'listbox': None
        }

        self.store_hours_tab_widgets = {
            'headers': [],
            'labels': []
        }

        # Initialize clipboard for copy/paste functionality
        self.copied_shifts = None

        # Employee color display toggle
        # This will be set properly after settings are loaded
        self.show_employee_colors = True  # Temporary default

        # Calendar state tracking for performance optimization
        self._calendar_state = {
            'year': None,
            'month': None,
            'created': False,
            'cells': {}  # Store references to calendar cells
        }
        self._month_view_dirty = True
        self._week_view_dirty = True
        self._schedule_transition_overlay = None
        self._schedule_transition_timer = None
        self._schedule_transition_view = None
        self._schedule_transition_phase = None
        self._schedule_transition_active = False
        self._schedule_transition_needs_render = False
        self._schedule_transition_alpha = 0.0
        self._schedule_transition_start_alpha = 0.0
        self._schedule_transition_step = 0
        self._schedule_transition_frames = 10
        self._schedule_transition_interval_ms = 18

        # Data
        self.data = load_data()
        if "schedule" not in self.data:
            self.data["schedule"] = {}

        # Initialize application settings
        self.init_settings()

        # Load color toggle preference from settings
        self.show_employee_colors = self.get_setting('show_employee_colors', True)

        # Current month shown
        today = date.today()
        self.current_year = today.year
        self.current_month = today.month
        self.current_week_start = self.get_week_start_for_date(today)

        # Configure root window to be responsive
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        # Create notebook for tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.grid(row=0, column=0, sticky="nsew")

        # Create menu bar
        self.create_menu_bar()

        # Create tabs
        self.employee_tab = tk.Frame(
            self.notebook, bg=self.colors["surface"]
        )
        self.schedule_tab = tk.Frame(
            self.notebook, bg=self.colors["surface"]
        )
        self.week_schedule_tab = tk.Frame(
            self.notebook, bg=self.colors["surface"]
        )
        self.store_hours_tab = tk.Frame(
            self.notebook, bg=self.colors["surface"]
        )
        self.notes_tab = tk.Frame(
            self.notebook, bg=self.colors["surface"]
        )

        # Make tabs responsive
        self.employee_tab.grid_rowconfigure(0, weight=1)
        self.employee_tab.grid_columnconfigure(1, weight=3)  # Make center column expand more
        self.schedule_tab.grid_rowconfigure(1, weight=1)
        self.schedule_tab.grid_columnconfigure(0, weight=1)
        self.week_schedule_tab.grid_rowconfigure(1, weight=1)
        self.week_schedule_tab.grid_columnconfigure(0, weight=1)
        self.store_hours_tab.grid_rowconfigure(0, weight=1)
        self.store_hours_tab.grid_columnconfigure(0, weight=1)
        self.notes_tab.grid_rowconfigure(0, weight=1)
        self.notes_tab.grid_columnconfigure(0, weight=1)

        # Add tabs to notebook
        self.notebook.add(self.employee_tab, text="Employee Manager")
        self.notebook.add(self.notes_tab, text="Notes")
        self.notebook.add(self.schedule_tab, text="Schedule (Month View)")
        self.notebook.add(self.week_schedule_tab, text="Schedule (Week View)")
        self.notebook.add(self.store_hours_tab, text="Store Hours")
        self.notebook.bind("<<NotebookTabChanged>>", self.on_schedule_tab_changed)

        # Build UI
        self.setup_employee_tab()
        self.setup_schedule_tab()
        self.setup_week_schedule_tab()
        self.setup_store_hours_tab()
        self.setup_notes_tab()

        # Show splash screen if enabled
        if self.get_setting('show_splash_screen', True):
            self.show_splash_screen()
        else:
            # If splash screen is disabled, show the main window immediately
            self.root.deiconify()

        # Check for updates on startup (in background)
        self.check_for_updates_on_startup()

        # Check if this was started after an update
        self.check_for_update_completion()

        # Bind resize event
        self.root.bind("<Configure>", self.on_window_resize)

    def on_schedule_tab_changed(self, event=None):
        """Animate schedule tabs and refresh them when selected."""
        selected_tab = self.notebook.select()
        if self._schedule_transition_active:
            if selected_tab == str(self.schedule_tab):
                self._request_schedule_transition(
                    "month", render=self._month_view_dirty
                )
            elif selected_tab == str(self.week_schedule_tab):
                self._request_schedule_transition(
                    "week", render=self._week_view_dirty
                )
            else:
                self._cancel_schedule_transition()
        elif selected_tab == str(self.schedule_tab):
            if self._month_view_dirty:
                self.draw_calendar(mark_week_dirty=False)
            else:
                self._request_schedule_transition("month", render=False)
        elif selected_tab == str(self.week_schedule_tab):
            if self._week_view_dirty:
                self.draw_week_view()
            else:
                self._request_schedule_transition("week", render=False)

    def _render_schedule_view(self, view):
        if view == "month":
            self._render_calendar()
        elif view == "week":
            self._render_week_view()
        else:
            raise ValueError(f"Unknown schedule view: {view}")

    def _request_schedule_transition(self, view, render=True):
        """Refresh a schedule view while covered, then fade it into view."""
        if self._schedule_transition_active and view != self._schedule_transition_view:
            self._schedule_transition_needs_render = render
        else:
            self._schedule_transition_needs_render = (
                self._schedule_transition_needs_render or render
            )
        self._schedule_transition_view = view

        if self._schedule_transition_active:
            if self._schedule_transition_timer is not None:
                self.root.after_cancel(self._schedule_transition_timer)
                self._schedule_transition_timer = None

        frame = self.schedule_tab if view == "month" else self.week_schedule_tab
        if not frame.winfo_ismapped() or frame.winfo_width() <= 1 or frame.winfo_height() <= 1:
            if self._schedule_transition_needs_render:
                self._render_schedule_view(view)
            self._schedule_transition_needs_render = False
            return

        overlay = self._schedule_transition_overlay
        if overlay is None or not overlay.winfo_exists():
            overlay = tk.Toplevel(self.root)
            overlay.withdraw()
            overlay.overrideredirect(True)
            overlay.configure(bg=self.colors["background"])
            overlay.transient(self.root)
            try:
                overlay.attributes("-alpha", 1.0)
            except tk.TclError as error:
                overlay.destroy()
                needs_render = self._schedule_transition_needs_render
                self._schedule_transition_needs_render = False
                print(f"Schedule fade unavailable; refreshing without animation: {error}")
                if needs_render:
                    self._render_schedule_view(view)
                return

            self._schedule_transition_overlay = overlay
            self._schedule_transition_active = True
        else:
            try:
                overlay.attributes("-alpha", 1.0)
            except tk.TclError as error:
                needs_render = self._schedule_transition_needs_render
                self._cancel_schedule_transition()
                print(f"Schedule fade stopped; refreshing without animation: {error}")
                if needs_render:
                    self._render_schedule_view(view)
                return

        self._schedule_transition_alpha = 1.0
        self._position_schedule_transition_overlay(frame)
        overlay.deiconify()
        self._stack_schedule_transition_overlay()
        self.root.update_idletasks()
        if self._schedule_transition_needs_render:
            try:
                self._render_schedule_view(view)
            except Exception:
                self._cancel_schedule_transition()
                raise
            self._schedule_transition_needs_render = False
        self._schedule_transition_phase = "waiting_for_display"
        self._schedule_transition_timer = self.root.after_idle(
            self._begin_schedule_fade_in
        )

    def _position_schedule_transition_overlay(self, frame=None):
        overlay = self._schedule_transition_overlay
        if overlay is None or not overlay.winfo_exists():
            return
        if frame is None:
            frame = (
                self.schedule_tab
                if self._schedule_transition_view == "month"
                else self.week_schedule_tab
            )

        width = frame.winfo_width()
        height = frame.winfo_height()
        x = frame.winfo_rootx()
        y = frame.winfo_rooty()
        overlay.geometry(f"{width}x{height}+{x}+{y}")

    def _stack_schedule_transition_overlay(self):
        overlay = self._schedule_transition_overlay
        if overlay is None or not overlay.winfo_exists():
            return

        modal = self._active_modal_toplevel()
        if modal is not None:
            overlay.lower(modal)
        else:
            overlay.lift()

    def _start_schedule_fade(self, phase):
        if self._schedule_transition_timer is not None:
            self.root.after_cancel(self._schedule_transition_timer)
            self._schedule_transition_timer = None

        self._schedule_transition_phase = phase
        self._schedule_transition_start_alpha = self._schedule_transition_alpha
        self._schedule_transition_step = 0
        self._animate_schedule_transition()

    def _animate_schedule_transition(self):
        self._schedule_transition_timer = None
        overlay = self._schedule_transition_overlay
        if overlay is None or not overlay.winfo_exists():
            self._cancel_schedule_transition()
            return

        self._schedule_transition_step += 1
        progress = min(
            self._schedule_transition_step / self._schedule_transition_frames, 1.0
        )
        target_alpha = 0.0
        alpha = self._schedule_transition_start_alpha + (
            target_alpha - self._schedule_transition_start_alpha
        ) * progress

        frame = (
            self.schedule_tab
            if self._schedule_transition_view == "month"
            else self.week_schedule_tab
        )
        try:
            self._position_schedule_transition_overlay(frame)
            overlay.attributes("-alpha", alpha)
            self._stack_schedule_transition_overlay()
        except tk.TclError as error:
            needs_render = self._schedule_transition_needs_render
            view = self._schedule_transition_view
            self._cancel_schedule_transition()
            print(f"Schedule fade stopped; refreshing without animation: {error}")
            if needs_render:
                self._render_schedule_view(view)
            return
        self._schedule_transition_alpha = alpha

        if progress < 1.0:
            self._schedule_transition_timer = self.root.after(
                self._schedule_transition_interval_ms,
                self._animate_schedule_transition
            )
        elif self._schedule_transition_needs_render:
            self._request_schedule_transition(
                self._schedule_transition_view, render=True
            )
        else:
            self._cancel_schedule_transition()

    def _active_modal_toplevel(self):
        grabbed_widget = self.root.grab_current()
        if grabbed_widget is None:
            return None

        toplevel = grabbed_widget.winfo_toplevel()
        return toplevel if toplevel is not self.root else None

    def _begin_schedule_fade_in(self):
        self._schedule_transition_timer = None
        self.root.update_idletasks()
        self._start_schedule_fade("fade_in")

    def _cancel_schedule_transition(self):
        if self._schedule_transition_timer is not None:
            self.root.after_cancel(self._schedule_transition_timer)
            self._schedule_transition_timer = None
        overlay = self._schedule_transition_overlay
        self._schedule_transition_overlay = None
        if overlay is not None and overlay.winfo_exists():
            overlay.destroy()
        self._schedule_transition_active = False
        self._schedule_transition_phase = None
        self._schedule_transition_view = None
        self._schedule_transition_needs_render = False
        self._schedule_transition_alpha = 0.0

    def create_modern_button(self, parent, text, command=None, style='primary', width=None, font_size_offset=0):
        """Create a modern styled button with hover effects"""
        if style == 'primary':
            bg_color = self.colors['primary']
            hover_color = self.colors['primary_dark']
            text_color = 'white'
        elif style == 'secondary':
            bg_color = self.colors['secondary']
            hover_color = self.colors['text_primary']
            text_color = 'white'
        elif style == 'primary_dark':
            bg_color = self.colors['primary_dark']
            hover_color = self.colors['primary']
            text_color = 'white'
        elif style == 'success':
            bg_color = self.colors['success']
            hover_color = '#047857'
            text_color = 'white'
        elif style == 'danger':
            bg_color = self.colors['danger']
            hover_color = '#b91c1c'
            text_color = 'white'
        else:  # default/surface
            bg_color = self.colors['surface']
            hover_color = self.colors['surface_alt']
            text_color = self.colors['text_primary']

        base_font_size = self.calculate_font_size() + font_size_offset

        btn = tk.Button(parent,
                       text=text,
                       command=command,
                       bg=bg_color,
                       fg=text_color,
                       font=("Segoe UI", base_font_size, "normal"),
                       relief='flat',
                       borderwidth=0,
                       pady=8,
                       padx=16,
                       cursor='hand2')

        if width:
            btn.configure(width=width)

        # Add hover effects
        def on_enter(e):
            btn.configure(bg=hover_color)
        def on_leave(e):
            btn.configure(bg=bg_color)

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

        return btn

    def create_modern_frame(self, parent, padding=15):
        """Create a modern styled frame with subtle shadow effect"""
        frame = tk.Frame(parent,
                        bg=self.colors['surface'],
                        relief='flat',
                        bd=1,
                        highlightbackground=self.colors['border'],
                        highlightthickness=1)
        return frame

    def center_dialog(self, dialog, width=None, height=None):
        """Center a dialog window relative to the main window and apply modern styling"""
        # Apply modern styling to dialog
        dialog.configure(bg=self.colors['background'])

        # Set size first
        if width and height:
            dialog.geometry(f"{width}x{height}")

        # Make sure dialog is fully created
        dialog.update_idletasks()

        # Get dialog size if not specified
        if width is None:
            width = dialog.winfo_width()
        if height is None:
            height = dialog.winfo_height()

        # Get main window position and size
        main_x = self.root.winfo_x()
        main_y = self.root.winfo_y()
        main_width = self.root.winfo_width()
        main_height = self.root.winfo_height()

        # Calculate position
        x = main_x + (main_width - width) // 2
        y = main_y + (main_height - height) // 2

        # Position dialog and set minimum size
        dialog.geometry(f"{width}x{height}+{x}+{y}")
        dialog.minsize(width, height)

    def create_menu_bar(self):
        """Create the application menu bar."""
        menu_options = {
            'bg': self.colors['surface'],
            'fg': self.colors['text_primary'],
            'activebackground': self.colors['primary_dark'],
            'activeforeground': 'white',
            'disabledforeground': self.colors['text_muted'],
            'borderwidth': 0,
            'relief': 'flat',
            'tearoff': 0,
        }
        menubar = tk.Menu(self.root, **menu_options)
        self.root.config(menu=menubar)

        # Settings menu
        settings_menu = tk.Menu(menubar, **menu_options)
        menubar.add_cascade(label="Settings", menu=settings_menu)
        settings_menu.add_command(label="Preferences", command=self.show_settings_dialog)
        settings_menu.add_separator()
        settings_menu.add_command(label="Reset to Defaults", command=self.reset_settings_to_defaults)

        # Help menu
        help_menu = tk.Menu(menubar, **menu_options)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Check for Updates", command=self.manual_check_for_updates)
        help_menu.add_separator()
        help_menu.add_command(label=f"About Work Scheduler v{APP_VERSION}", command=self.show_about_dialog)

    def _show_name_required_error(self):
        """Show standardized error for when name fields are empty."""
        messagebox.showerror("Invalid Input", "At least one name field must be filled.")

    def _show_employee_selection_warning(self):
        """Show standardized warning for when no employee is selected."""
        messagebox.showwarning("Select Employee", "Please select an employee first.")

    def show_about_dialog(self):
        """Show the about dialog."""
        dialog = tk.Toplevel(self.root)
        dialog.title("About Work Scheduler")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        self.center_dialog(dialog, 350, 250)

        # Header
        header_frame = tk.Frame(dialog, bg="#49D3E6", height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="Work Scheduler",
                font=("Arial", 18, "bold"),
                bg="#49D3E6", fg="white").pack(expand=True)

        # Content
        content_frame = tk.Frame(dialog, padx=20, pady=20)
        content_frame.pack(fill="both", expand=True)

        info_text = f"""Version: {APP_VERSION}

A comprehensive employee scheduling application
with auto-update capabilities.

Brought to you by WILLSTER"""

        tk.Label(content_frame, text=info_text, font=("Arial", 10), justify="center").pack(expand=True)

        # Close button
        tk.Button(content_frame, text="Close", command=dialog.destroy).pack(pady=(20, 0))

    def show_splash_screen(self):
        """Show a simple splash screen on startup"""
        # Create simple splash window
        splash = tk.Toplevel(self.root)
        splash.title("Work Scheduler")
        splash.resizable(False, False)
        splash.overrideredirect(True)  # Remove window decorations

        # Center splash on screen
        splash_width = 400
        splash_height = 300
        screen_width = splash.winfo_screenwidth()
        screen_height = splash.winfo_screenheight()
        x = (screen_width - splash_width) // 2
        y = (screen_height - splash_height) // 2
        splash.geometry(f"{splash_width}x{splash_height}+{x}+{y}")

        splash.configure(bg=self.colors['background'])
        splash.attributes("-topmost", True)

        # Header section
        header_frame = tk.Frame(splash, bg=self.colors['primary'], height=100)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="📅", font=("Arial", 32),
                bg=self.colors['primary'], fg="white").pack(pady=(20, 5))

        tk.Label(header_frame, text="Work Scheduler",
                font=("Arial", 18, "bold"),
                bg=self.colors['primary'], fg="white").pack()

        # Content section
        content_frame = tk.Frame(splash, bg=self.colors['background'], pady=30)
        content_frame.pack(fill="both", expand=True)

        tk.Label(content_frame, text="Starting Employee Scheduler...",
                font=("Arial", 12),
                bg=self.colors['background'], fg=self.colors['text_primary']).pack(pady=20)

        # Progress bar
        progress_frame = tk.Frame(content_frame, bg=self.colors['border'], height=6, width=250)
        progress_frame.pack(pady=10)
        progress_frame.pack_propagate(False)

        progress_bar = tk.Frame(progress_frame, bg=self.colors['primary'], height=4)
        progress_bar.pack(side="left", fill="y", padx=1, pady=1)

        # Bottom section
        bottom_frame = tk.Frame(splash, bg=self.colors['background'], height=60)
        bottom_frame.pack(fill="x", side="bottom")
        bottom_frame.pack_propagate(False)

        tk.Label(bottom_frame, text=f"Version {APP_VERSION}",
                font=("Arial", 9),
                bg=self.colors['background'], fg=self.colors['text_secondary']).pack(pady=(10, 5))

        tk.Label(bottom_frame, text="Brought to you by WILLSTER",
                font=("Arial", 9),
                bg=self.colors['background'], fg=self.colors['text_secondary']).pack()

        # Don't show again option
        dont_show_var = tk.BooleanVar()
        dont_show_cb = tk.Checkbutton(bottom_frame, text="Don't show again",
                                     variable=dont_show_var,
                                     font=("Arial", 8),
                                     bg=self.colors['background'],
                                     fg=self.colors['text_secondary'],
                                     selectcolor=self.colors['surface'])
        dont_show_cb.pack(side="bottom", pady=5)

        def on_dont_show_changed():
            if dont_show_var.get():
                self.set_setting('show_splash_screen', False)

        dont_show_var.trace('w', lambda *args: on_dont_show_changed())

        # Animate progress bar
        def animate_progress():
            current_width = progress_bar.winfo_width()
            if current_width < 240:  # Target width
                progress_bar.configure(width=current_width + 6)
                splash.after(50, animate_progress)
            else:
                # Animation complete, close splash
                splash.after(1000, close_and_show)

        # Timer to close and show main window
        def close_and_show():
            splash.destroy()
            self.root.deiconify()
            self.root.lift()

        # Start animation and set backup timer
        splash.after(100, animate_progress)
        splash.after(3000, close_and_show)  # Backup timer

    def close_splash_and_show_main(self, splash):
        """Helper method to properly close splash and show main window"""
        try:
            splash.grab_release()
        except Exception:
            pass  # Ignore any grab release errors during splash cleanup
        splash.destroy()
        # Show the main window
        self.root.deiconify()
        self.root.lift()  # Bring to front
        self.root.focus_force()  # Give it focus

    def show_changelog_dialog(self, old_version, new_version):
        """Show changelog dialog after an update"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Update Complete!")
        dialog.geometry("500x400")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_reqwidth() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_reqheight() // 2)
        dialog.geometry(f"+{x}+{y}")

        # Header
        header_frame = tk.Frame(dialog, bg="#4CAF50", height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="🎉 Update Complete!", font=("Arial", 16, "bold"),
                bg="#4CAF50", fg="white").pack(expand=True)

        # Content
        content_frame = tk.Frame(dialog, padx=20, pady=20)
        content_frame.pack(fill="both", expand=True)

        # Update info
        update_text = f"Successfully updated from v{old_version} to v{new_version}!"
        tk.Label(content_frame, text=update_text, font=("Arial", 12, "bold")).pack(pady=(0, 15))

        # Changelog
        tk.Label(content_frame, text="What's New:", font=("Arial", 11, "bold")).pack(anchor="w")

        changelog_frame = tk.Frame(content_frame, relief="sunken", bd=1)
        changelog_frame.pack(fill="both", expand=True, pady=(5, 15))

        changelog_text = tk.Text(changelog_frame, wrap="word", font=("Arial", 9),
                               height=10, bg="#f8f9fa", state="normal")
        scrollbar = tk.Scrollbar(changelog_frame, orient="vertical", command=changelog_text.yview)
        changelog_text.configure(yscrollcommand=scrollbar.set)

        # Initially show loading message
        changelog_text.insert("1.0", "Loading release notes...")
        changelog_text.config(state="disabled")

        changelog_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Buttons frame
        button_frame = tk.Frame(content_frame)
        button_frame.pack(fill="x", pady=(10, 0))

        def close_and_cleanup():
            """Close dialog and clean up old executable"""
            dialog.destroy()
            self.cleanup_old_executable()

        tk.Button(button_frame, text="Continue", command=close_and_cleanup,
                 bg="#4CAF50", fg="white", font=("Arial", 10, "bold")).pack(side="right")

        # Fetch release notes asynchronously
        def fetch_release_notes_callback(latest_version, download_url, release_notes):
            """Callback to update changelog with fetched release notes"""
            try:
                changelog_text.config(state="normal")
                changelog_text.delete("1.0", tk.END)

                if release_notes and release_notes.strip():
                    # Format the GitHub markdown for better display
                    formatted_notes = self.format_github_markdown(release_notes)
                    changelog_text.insert("1.0", formatted_notes)
                else:
                    # Fallback content if no release notes available
                    fallback_content = f"""✨ Employee Scheduler v{new_version}

🎉 Successfully updated from v{old_version} to v{new_version}!

🔧 Improvements and fixes included in this release.

📋 For detailed release notes, visit:
https://github.com/{GITHUB_REPO}/releases/tag/v{new_version}

Thank you for keeping your application up to date!"""
                    changelog_text.insert("1.0", fallback_content)

                changelog_text.config(state="disabled")
            except Exception as e:
                # Fallback if there's an error updating the text
                print(f"Error updating changelog: {e}")

        # Fetch the latest release notes
        check_for_updates(fetch_release_notes_callback)

    def format_github_markdown(self, markdown_text):
        """Convert GitHub markdown to plain text suitable for Tkinter Text widget"""
        import re

        # Start with the original text
        text = markdown_text

        # Remove markdown headers (keep the text but make it stand out)
        text = re.sub(r'^#{1,6}\s*(.+)$', r'🔹 \1', text, flags=re.MULTILINE)

        # Convert bullet points
        text = re.sub(r'^\s*[-*+]\s+(.+)$', r'• \1', text, flags=re.MULTILINE)

        # Convert numbered lists
        text = re.sub(r'^\s*\d+\.\s+(.+)$', r'• \1', text, flags=re.MULTILINE)

        # Remove bold/italic markdown (keep the text)
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
        text = re.sub(r'\*(.+?)\*', r'\1', text)
        text = re.sub(r'__(.+?)__', r'\1', text)
        text = re.sub(r'_(.+?)_', r'\1', text)

        # Convert code blocks to simple quotes
        text = re.sub(r'```[\s\S]*?```', r'[Code block]', text)
        text = re.sub(r'`(.+?)`', r'"\1"', text)

        # Clean up links (show just the text part)
        text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)

        # Clean up excessive whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = text.strip()

        return text

    def init_settings(self):
        """Initialize application settings with defaults"""
        default_settings = {
            'auto_save_interval': 600,  # milliseconds (10 minutes)
            'default_shift_length': 8,  # hours
            'time_format_24h': False,   # Use 12-hour format by default
            'start_week_on_monday': True,  # Calendar week start
            'show_employee_icons': True,  # Show emoji icons
            'show_employee_colors': True,  # Show custom employee colors in schedule
            'auto_backup': True,        # Auto backup data
            'backup_frequency': 7,      # days
            'confirm_deletions': True,  # Confirm before deleting
            'theme': 'dark',            # UI theme
            'font_scaling': 1.0,        # Font scale multiplier
            'window_geometry': '1024x768',  # Default window size
            'remember_window_state': True,  # Remember window position/size
            'pdf_company_name': 'Your Company',  # For PDF headers
            'pdf_include_logo': False,  # Include logo in PDFs
            'default_break_time': 30,   # minutes
            'overtime_threshold': 40,   # hours per week
            'show_splash_screen': True  # Show splash screen on startup
        }

        # Load settings from data file or use defaults
        if 'settings' not in self.data:
            self.data['settings'] = default_settings.copy()
            save_data(self.data)
        else:
            # Merge any new default settings that don't exist
            for key, value in default_settings.items():
                if key not in self.data['settings']:
                    self.data['settings'][key] = value
            save_data(self.data)

        self.settings = self.data['settings']

    def get_setting(self, key, default=None):
        """Get a setting value with optional default"""
        return self.settings.get(key, default)

    def set_setting(self, key, value):
        """Set a setting value and save to file"""
        self.settings[key] = value
        self.data['settings'] = self.settings
        save_data(self.data)

    def show_settings_dialog(self):
        """Show the settings/preferences dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Settings & Preferences")
        dialog.resizable(True, True)
        dialog.transient(self.root)
        dialog.grab_set()

        # Set size and center the dialog
        self.center_dialog(dialog, width=600, height=500)

        # Apply modern styling
        dialog.configure(bg=self.colors['background'])

        # Create notebook for tabbed settings
        settings_notebook = ttk.Notebook(dialog)
        settings_notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # General settings tab
        general_frame = ttk.Frame(settings_notebook, padding="15")
        settings_notebook.add(general_frame, text="General")

        # Schedule settings tab
        schedule_frame = ttk.Frame(settings_notebook, padding="15")
        settings_notebook.add(schedule_frame, text="Schedule")

        # Appearance settings tab
        appearance_frame = ttk.Frame(settings_notebook, padding="15")
        settings_notebook.add(appearance_frame, text="Appearance")

        # PDF settings tab
        pdf_frame = ttk.Frame(settings_notebook, padding="15")
        settings_notebook.add(pdf_frame, text="PDF Export")

        # Store references to setting widgets for saving
        setting_vars = {}
        # SECTION Preferences menu
        # SECTION === GENERAL SETTINGS ===
        ttk.Label(general_frame, text="General Settings", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 15))

        # ANCHOR Auto-save interval
        auto_save_frame = ttk.Frame(general_frame)
        auto_save_frame.pack(fill="x", pady=5)
        ttk.Label(auto_save_frame, text="Auto-save interval (seconds):").pack(side="left")
        setting_vars['auto_save_interval'] = tk.IntVar(value=self.get_setting('auto_save_interval', 600) // 1000)
        auto_save_spin = ttk.Spinbox(auto_save_frame, from_=1, to=60, textvariable=setting_vars['auto_save_interval'], width=10)
        auto_save_spin.pack(side="right")

        # ANCHOR Confirm deletions
        setting_vars['confirm_deletions'] = tk.BooleanVar(value=self.get_setting('confirm_deletions', True))
        ttk.Checkbutton(general_frame, text="Confirm before deleting items",
                       variable=setting_vars['confirm_deletions']).pack(anchor="w", pady=5)

        # ANCHOR Auto backup
        setting_vars['auto_backup'] = tk.BooleanVar(value=self.get_setting('auto_backup', True))
        ttk.Checkbutton(general_frame, text="Enable automatic data backup",
                       variable=setting_vars['auto_backup']).pack(anchor="w", pady=5)

        # ANCHOR Remember window state
        setting_vars['remember_window_state'] = tk.BooleanVar(value=self.get_setting('remember_window_state', True))
        ttk.Checkbutton(general_frame, text="Remember window size and position",
                       variable=setting_vars['remember_window_state']).pack(anchor="w", pady=5)
        #!SECTION
        # SECTION === SCHEDULE SETTINGS ===
        ttk.Label(schedule_frame, text="Schedule Settings", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 15))

        # ANCHOR Default shift length
        shift_length_frame = ttk.Frame(schedule_frame)
        shift_length_frame.pack(fill="x", pady=5)
        ttk.Label(shift_length_frame, text="Default shift length (hours):").pack(side="left")
        setting_vars['default_shift_length'] = tk.IntVar(value=self.get_setting('default_shift_length', 8))
        shift_spin = ttk.Spinbox(shift_length_frame, from_=1, to=24, textvariable=setting_vars['default_shift_length'], width=10)
        shift_spin.pack(side="right")

        # ANCHOR Break time
        break_frame = ttk.Frame(schedule_frame)
        break_frame.pack(fill="x", pady=5)
        ttk.Label(break_frame, text="Default break time (minutes):").pack(side="left")
        setting_vars['default_break_time'] = tk.IntVar(value=self.get_setting('default_break_time', 30))
        break_spin = ttk.Spinbox(break_frame, from_=0, to=120, increment=15, textvariable=setting_vars['default_break_time'], width=10)
        break_spin.pack(side="right")

        # ANCHOR Overtime threshold
        overtime_frame = ttk.Frame(schedule_frame)
        overtime_frame.pack(fill="x", pady=5)
        ttk.Label(overtime_frame, text="Overtime threshold (hours per week):").pack(side="left")
        setting_vars['overtime_threshold'] = tk.IntVar(value=self.get_setting('overtime_threshold', 40))
        overtime_spin = ttk.Spinbox(overtime_frame, from_=20, to=60, textvariable=setting_vars['overtime_threshold'], width=10)
        overtime_spin.pack(side="right")

        # ANCHOR Time format
        setting_vars['time_format_24h'] = tk.BooleanVar(value=self.get_setting('time_format_24h', False))
        ttk.Checkbutton(schedule_frame, text="Use 24-hour time format",
                       variable=setting_vars['time_format_24h']).pack(anchor="w", pady=5)

        # ANCHOR Start week on Monday
        setting_vars['start_week_on_monday'] = tk.BooleanVar(value=self.get_setting('start_week_on_monday', True))
        ttk.Checkbutton(schedule_frame, text="Start calendar week on Monday",
                       variable=setting_vars['start_week_on_monday']).pack(anchor="w", pady=5)
        #!SECTION
        # SECTION === APPEARANCE SETTINGS ===
        ttk.Label(appearance_frame, text="Appearance Settings", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 15))

        # ANCHOR Font scaling
        font_scale_frame = ttk.Frame(appearance_frame)
        font_scale_frame.pack(fill="x", pady=5)
        ttk.Label(font_scale_frame, text="Font scaling:").pack(side="left")
        setting_vars['font_scaling'] = tk.DoubleVar(value=self.get_setting('font_scaling', 1.0))
        font_scale = ttk.Scale(font_scale_frame, from_=0.8, to=1.5, variable=setting_vars['font_scaling'],
                              orient="horizontal", length=200)
        font_scale.pack(side="right", padx=(10, 0))
        font_label = ttk.Label(font_scale_frame, text="1.0x")
        font_label.pack(side="right", padx=(5, 10))

        def update_font_label(*args):
            font_label.configure(text=f"{setting_vars['font_scaling'].get():.1f}x")
        setting_vars['font_scaling'].trace('w', update_font_label)

        # ANCHOR Show employee icons
        setting_vars['show_employee_icons'] = tk.BooleanVar(value=self.get_setting('show_employee_icons', True))
        ttk.Checkbutton(appearance_frame, text="Show emoji icons for employees",
                       variable=setting_vars['show_employee_icons']).pack(anchor="w", pady=5)

        # ANCHOR Show splash screen
        setting_vars['show_splash_screen'] = tk.BooleanVar(value=self.get_setting('show_splash_screen', True))
        ttk.Checkbutton(appearance_frame, text="Show splash screen on startup",
                       variable=setting_vars['show_splash_screen']).pack(anchor="w", pady=5)
        #!SECTION
        # SECTION === PDF SETTINGS ===
        ttk.Label(pdf_frame, text="PDF Export Settings", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 15))

        # ANCHOR Company name
        company_frame = ttk.Frame(pdf_frame)
        company_frame.pack(fill="x", pady=5)
        ttk.Label(company_frame, text="Company name for PDF headers:").pack(anchor="w")
        setting_vars['pdf_company_name'] = tk.StringVar(value=self.get_setting('pdf_company_name', 'Your Company'))
        ttk.Entry(company_frame, textvariable=setting_vars['pdf_company_name'], width=40).pack(anchor="w", pady=(5, 0))

        # ANCHOR Include logo
        setting_vars['pdf_include_logo'] = tk.BooleanVar(value=self.get_setting('pdf_include_logo', False))
        ttk.Checkbutton(pdf_frame, text="Include company logo in PDFs",
                       variable=setting_vars['pdf_include_logo']).pack(anchor="w", pady=5)

        # ANCHOR Buttons frame
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill="x", padx=10, pady=(0, 10))
        #!SECTION
        # SECTION === DIALOG BUTTONS ===
        def save_settings():
            """Save all settings and close dialog"""
            try:
                # ANCHOR Save all settings
                self.set_setting('auto_save_interval', setting_vars['auto_save_interval'].get() * 1000)  # Convert to milliseconds
                self.set_setting('confirm_deletions', setting_vars['confirm_deletions'].get())
                self.set_setting('auto_backup', setting_vars['auto_backup'].get())
                self.set_setting('remember_window_state', setting_vars['remember_window_state'].get())
                self.set_setting('default_shift_length', setting_vars['default_shift_length'].get())
                self.set_setting('default_break_time', setting_vars['default_break_time'].get())
                self.set_setting('overtime_threshold', setting_vars['overtime_threshold'].get())
                self.set_setting('time_format_24h', setting_vars['time_format_24h'].get())
                self.set_setting('start_week_on_monday', setting_vars['start_week_on_monday'].get())
                self.set_setting('font_scaling', setting_vars['font_scaling'].get())
                self.set_setting('show_employee_icons', setting_vars['show_employee_icons'].get())
                self.set_setting('show_splash_screen', setting_vars['show_splash_screen'].get())
                self.set_setting('pdf_company_name', setting_vars['pdf_company_name'].get())
                self.set_setting('pdf_include_logo', setting_vars['pdf_include_logo'].get())

                # ANCHOR Show success message
                messagebox.showinfo("Settings Saved", "Settings have been saved successfully!")
                dialog.destroy()

                # ANCHOR Apply immediate changes that affect UI
                self.apply_settings_changes()

            except Exception as e:
                messagebox.showerror("Error", f"Failed to save settings: {str(e)}")

        def cancel_settings():
            """Close dialog without saving"""
            dialog.destroy()

        # ANCHOR Buttons
        ttk.Button(button_frame, text="Save", command=save_settings).pack(side="right", padx=(5, 0))
        ttk.Button(button_frame, text="Cancel", command=cancel_settings).pack(side="right")
        ttk.Button(button_frame, text="Reset to Defaults", command=lambda: self.reset_settings_in_dialog(setting_vars)).pack(side="left")

    def reset_settings_in_dialog(self, setting_vars):
        """Reset settings to defaults within the dialog"""
        if messagebox.askyesno("Reset Settings", "Are you sure you want to reset all settings to their default values?"):
            # ANCHOR Reset all variables to defaults
            setting_vars['auto_save_interval'].set(10)  # 10 seconds (will be converted to 10000ms)
            setting_vars['confirm_deletions'].set(True)
            setting_vars['auto_backup'].set(True)
            setting_vars['remember_window_state'].set(True)
            setting_vars['default_shift_length'].set(8)
            setting_vars['default_break_time'].set(30)
            setting_vars['overtime_threshold'].set(40)
            setting_vars['time_format_24h'].set(False)
            setting_vars['start_week_on_monday'].set(True)
            setting_vars['font_scaling'].set(1.0)
            setting_vars['show_employee_icons'].set(True)
            setting_vars['show_splash_screen'].set(True)
            setting_vars['pdf_company_name'].set('Your Company')
            setting_vars['pdf_include_logo'].set(False)

    def reset_settings_to_defaults(self):
        """Reset all settings to default values"""
        if messagebox.askyesno("Reset Settings",
                              "Are you sure you want to reset all settings to their default values?\n\n"
                              "This action cannot be undone."):
            self.init_settings()  # This will reload defaults
            messagebox.showinfo("Settings Reset", "All settings have been reset to their default values.")
            self.apply_settings_changes()

    def apply_settings_changes(self):
        """Apply settings changes that affect the UI immediately"""
        try:
            # Apply font scaling if it changed
            current_scaling = getattr(self, '_current_font_scaling', 1.0)
            new_scaling = self.get_setting('font_scaling', 1.0)
            if abs(current_scaling - new_scaling) > 0.1:  # Significant change
                self._current_font_scaling = new_scaling
                # Update UI fonts - this will trigger a full UI refresh
                self.update_ui_sizes_optimized()

            # Other immediate changes can be added here

        except Exception as e:
            print(f"Error applying settings changes: {e}")

    def cleanup_old_executable(self):
        """Clean up the old executable file after successful update"""
        try:
            import os
            import glob
            current_dir = os.path.dirname(sys.executable) if hasattr(sys, 'frozen') else os.getcwd()

            # Look for backup files to clean up
            backup_files = glob.glob(os.path.join(current_dir, "*.backup"))
            old_files = glob.glob(os.path.join(current_dir, "*_old.exe"))

            for file_path in backup_files + old_files:
                try:
                    os.remove(file_path)
                    print(f"Cleaned up: {file_path}")
                except:
                    pass  # Ignore cleanup errors

        except Exception as e:
            print(f"Cleanup error (non-critical): {e}")
            pass  # Non-critical error

    def check_for_update_completion(self):
        """Check if app was updated by looking for update log and show success message"""
        try:
            import os
            current_dir = os.path.dirname(sys.executable) if hasattr(sys, 'frozen') else os.getcwd()
            log_file = os.path.join(current_dir, 'update_log.txt')

            # Check if update log exists and was modified recently (within last 5 minutes)
            if os.path.exists(log_file):
                import time
                file_mod_time = os.path.getmtime(log_file)
                current_time = time.time()

                # If log file was modified within last 5 minutes, likely an update just happened
                if (current_time - file_mod_time) < 300:  # 5 minutes
                    # Check if log contains successful update
                    try:
                        with open(log_file, 'r') as f:
                            log_content = f.read()
                            if "File replacement successful" in log_content and "Update completed successfully" in log_content:
                                # Schedule success message after UI loads
                                self.root.after(1000, self.show_update_success_message)
                    except:
                        pass  # Ignore errors reading log

        except Exception as e:
            print(f"Error checking update completion: {e}")
            pass  # Non-critical error

    def show_update_success_message(self):
        """Show a simple success message when update is detected"""
        try:
            from tkinter import messagebox
            messagebox.showinfo(
                "Update Successful! 🎉",
                f"Employee Scheduler has been successfully updated to version {APP_VERSION}!\n\n"
                "All your data and settings have been preserved.\n\n"
                "Thank you for keeping your application up to date!"
            )
        except Exception as e:
            print(f"Error showing update success: {e}")
            pass

    def calculate_font_size(self, base_size=10):
        """Calculate font size based on window dimensions with improved caching"""
        width = self.root.winfo_width()
        height = self.root.winfo_height()

        # Return cached value if dimensions haven't changed significantly
        cache_key = (width // 25, height // 25)  # Finer grouping for better responsiveness
        if cache_key in self._cached_font_sizes:
            calculated_size = self._cached_font_sizes[cache_key]
        else:
            if width <= 100 or height <= 100:  # Window not yet properly realized
                calculated_size = base_size
            else:
                # Calculate new size based on smaller dimension for better scaling
                size = min(width, height)
                # More responsive scaling formula
                if size < 400:
                    scale_factor = 0.012  # Smaller scaling for small windows
                elif size < 800:
                    scale_factor = 0.014
                else:
                    scale_factor = 0.016  # Larger scaling for big windows

                calculated_size = max(int(size * scale_factor), self.min_font_size)
                calculated_size = min(calculated_size, self.max_font_size)

                # Cache the result and limit cache size
                if len(self._cached_font_sizes) > 50:  # Prevent memory bloat
                    self._cached_font_sizes.clear()
                self._cached_font_sizes[cache_key] = calculated_size

        # Apply font scaling setting
        font_scaling = self.get_setting('font_scaling', 1.0) if hasattr(self, 'settings') else 1.0
        scaled_size = int(calculated_size * font_scaling)

        # Ensure the scaled size stays within bounds
        return max(min(scaled_size, self.max_font_size), self.min_font_size)

    def on_window_resize(self, event=None):
        """Handle window resize events with improved debouncing and dialog detection"""
        # Only respond to root window resizes
        if event and event.widget != self.root:
            return

        # Get current dimensions
        width = self.root.winfo_width()
        height = self.root.winfo_height()

        # Skip if dimensions are too small (likely minimized or dialog opened)
        if width < 200 or height < 150:
            return

        # Skip if change is too small (reduces unnecessary updates)
        if (abs(width - self._last_width) < 30 and
            abs(height - self._last_height) < 30):
            return

        self._last_width = width
        self._last_height = height

        # Cancel previous timer if it exists
        if self._resize_timer is not None:
            self.root.after_cancel(self._resize_timer)

        # Set timer with appropriate delay - shorter for better responsiveness
        self._resize_timer = self.root.after(150, self._on_resize_complete)

    def _on_resize_complete(self):
        """Complete resize operations including responsive sizing"""
        # Check if calendar needs full redraw or just font updates
        if hasattr(self, '_last_calendar_size') and self._last_calendar_size is not None:
            current_size = (self.root.winfo_width(), self.root.winfo_height())
            last_size = self._last_calendar_size

            # Calculate percentage change in size
            width_change = abs(current_size[0] - last_size[0]) / max(last_size[0], 1)
            height_change = abs(current_size[1] - last_size[1]) / max(last_size[1], 1)

            # If change is small (less than 15%), just update fonts
            if width_change < 0.15 and height_change < 0.15:
                self._update_calendar_fonts_only()
                self.update_hours_container_size()
                self.update_hover_managers_on_resize()
                return

        # Store current size for next comparison
        self._last_calendar_size = (self.root.winfo_width(), self.root.winfo_height())

        # Perform full resize update for significant changes
        self.update_ui_sizes_optimized()
        self.update_hours_container_size()
        self.update_hover_managers_on_resize()

    def update_hover_managers_on_resize(self):
        """Update all hover managers after window resize"""
        try:
            # Update hover managers for all calendar cells
            if hasattr(self, 'calendar_frame') and self.calendar_frame.winfo_exists():
                for child in self.calendar_frame.winfo_children():
                    if hasattr(child, '_hover_mgr'):
                        # Trigger resize handling for each hover manager
                        child._hover_mgr.on_cell_resize()
        except:
            pass  # Silently handle any errors

    def _update_calendar_fonts_only(self):
        """Update only calendar fonts without full redraw for minor resizes"""
        try:
            if not hasattr(self, 'calendar_frame') or not self.calendar_frame.winfo_exists():
                return

            # Calculate new font sizes using the existing method
            base_font_size = self.calculate_font_size()
            header_font_size = max(base_font_size + 2, 10)

            # Update calendar headers if they exist
            for child in self.calendar_frame.winfo_children():
                try:
                    widget_class = child.winfo_class()
                    if widget_class == 'Label':
                        # Check if it's a day header (row 0) or time header (column 0)
                        grid_info = child.grid_info()
                        if grid_info.get('row') == 0 and grid_info.get('column', 0) > 0:
                            # Day header
                            child.configure(font=('Arial', header_font_size, 'bold'))
                        elif grid_info.get('column') == 0 and grid_info.get('row', 0) > 0:
                            # Time header
                            child.configure(font=('Arial', base_font_size))
                    elif widget_class == 'Frame':
                        # Calendar cell - update any labels inside
                        for cell_child in child.winfo_children():
                            if cell_child.winfo_class() == 'Label':
                                cell_child.configure(font=('Arial', base_font_size - 1))
                except Exception as e:
                    # Continue processing other widgets if one fails
                    continue

        except Exception as e:
            # Check if log_error method exists, otherwise use print
            if hasattr(self, 'log_error'):
                self.log_error(f"Error updating calendar fonts: {e}")
            else:
                print(f"Error updating calendar fonts: {e}")
            # Fall back to full redraw if font update fails
            self.update_ui_sizes_optimized()

    def update_hours_container_size(self):
        """Update the store hours layout for responsive sizing"""
        try:
            if not hasattr(self, 'content_frame') or not hasattr(self, 'hours_container'):
                return

            if not self.content_frame.winfo_exists():
                return

            # Force update of the grid layout
            self.content_frame.update_idletasks()

            # The grid automatically handles responsive sizing with the 3-column layout
            # Left and right spacers will scale, center content stays proportional

        except Exception as e:
            pass  # Silently handle any sizing errors

    def check_for_updates_on_startup(self):
        """Check for updates when the application starts."""
        def update_callback(latest_version, download_url, release_notes):
            if latest_version and version_compare(latest_version, APP_VERSION) > 0:
                # New version available
                self.show_update_available_dialog(latest_version, download_url, release_notes)

        # Check in background
        check_for_updates(update_callback)

    def show_update_available_dialog(self, latest_version, download_url, release_notes):
        """Show dialog when update is available."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Update Available")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        self.center_dialog(dialog, 500, 400)

        # Header
        header_frame = tk.Frame(dialog, bg="#49D3E6", height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        tk.Label(header_frame, text="🔄 Update Available",
                font=("Arial", 16, "bold"),
                bg="#49D3E6", fg="white").pack(expand=True)

        # Content
        content_frame = tk.Frame(dialog, padx=20, pady=20)
        content_frame.pack(fill="both", expand=True)

        # Version info
        info_text = f"A new version ({latest_version}) is available!\nYour current version: {APP_VERSION}"
        tk.Label(content_frame, text=info_text, font=("Arial", 11)).pack(pady=(0, 15))

        # Release notes
        if release_notes:
            tk.Label(content_frame, text="What's New:", font=("Arial", 10, "bold")).pack(anchor="w")

            notes_frame = tk.Frame(content_frame)
            notes_frame.pack(fill="both", expand=True, pady=(5, 15))

            notes_text = tk.Text(notes_frame, height=8, wrap="word", font=("Arial", 9))
            scrollbar = tk.Scrollbar(notes_frame, orient="vertical", command=notes_text.yview)
            notes_text.configure(yscrollcommand=scrollbar.set)

            notes_text.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            notes_text.insert("1.0", release_notes)
            notes_text.config(state="disabled")

        # Buttons
        button_frame = tk.Frame(content_frame)
        button_frame.pack(fill="x", pady=(10, 0))

        def open_update_assistant():
            dialog.destroy()
            apply_update()

        def skip_update():
            dialog.destroy()

        tk.Button(button_frame, text="Get Update Guide",
                 command=open_update_assistant,
                 bg="#49D3E6", fg="white",
                 font=("Arial", 10, "bold")).pack(side="right", padx=(10, 0))

        tk.Button(button_frame, text="Skip This Update",
                 command=skip_update).pack(side="right")

    def manual_check_for_updates(self):
        """Manually check for updates (called from menu)."""
        # Show checking dialog
        checking_dialog = tk.Toplevel(self.root)
        checking_dialog.title("Checking for Updates")
        checking_dialog.resizable(False, False)
        checking_dialog.transient(self.root)
        checking_dialog.grab_set()

        self.center_dialog(checking_dialog, 300, 150)

        tk.Label(checking_dialog, text="Checking for updates...",
                font=("Arial", 12)).pack(expand=True, pady=20)

        # Prevent closing
        checking_dialog.protocol("WM_DELETE_WINDOW", lambda: None)

        def update_callback(latest_version, download_url, release_notes):
            checking_dialog.destroy()

            if latest_version:
                if version_compare(latest_version, APP_VERSION) > 0:
                    # New version available
                    self.show_update_available_dialog(latest_version, download_url, release_notes)
                else:
                    # Up to date
                    messagebox.showinfo("No Updates",
                                       f"You're running the latest version ({APP_VERSION})!")
            else:
                # Error occurred
                messagebox.showerror("Update Check Failed",
                                   "Could not check for updates. Please check your internet connection.")

        check_for_updates(update_callback)
