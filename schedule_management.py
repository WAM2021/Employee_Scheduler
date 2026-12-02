"""Schedule views, calendar interactions, and PDF generation."""
import calendar
from datetime import date, datetime, timedelta
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, ttk
from tkcalendar import DateEntry
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from schedule_reports import (
    build_employee_chart_data,
    build_weekly_staff_coverage,
    format_time_simple,
)
from scheduler_data import DATE_FMT, TIME_FMT, save_data

class ScheduleManagementMixin:
    def get_week_start_for_date(self, ref_date=None):
        """Return the start date for the week view using the current week-start setting."""
        if ref_date is None:
            ref_date = date.today()

        if self.get_setting('start_week_on_monday', True):
            return ref_date - timedelta(days=ref_date.weekday())
        return ref_date - timedelta(days=(ref_date.weekday() + 1) % 7)

    def setup_schedule_tab(self):
        # Set tab background
        self.schedule_tab.configure(bg=self.colors['background'])

        # Top navigation and controls with modern styling
        top = tk.Frame(self.schedule_tab, bg=self.colors['background'], pady=15)
        top.grid(row=0, column=0, sticky="ew")
        self.schedule_tab.grid_columnconfigure(0, weight=1)

        # Navigation frame with modern styling
        nav_container = tk.Frame(top, bg=self.colors['surface'],
                               relief='flat', padx=20, pady=15)
        nav_container.grid(row=0, column=0, sticky="ew", padx=10)
        top.grid_columnconfigure(0, weight=1)

        nav = tk.Frame(nav_container, bg=self.colors['surface'])
        nav.pack(fill="x")

        # Navigation buttons
        base_font_size = self.calculate_font_size()

        self.prev_btn = self.create_modern_button(nav, "◀ Previous Month", self.prev_month, 'secondary', font_size_offset=2)
        self.prev_btn.grid(row=0, column=0, padx=(0, 15))

        self.month_label = tk.Label(nav, text="",
                                   font=("Segoe UI", base_font_size + 4, "bold"),
                                   bg=self.colors['surface'],
                                   fg=self.colors['text_primary'])
        self.month_label.grid(row=0, column=1, padx=15)

        self.next_btn = self.create_modern_button(nav, "Next Month ▶", self.next_month, 'secondary', font_size_offset=2)
        self.next_btn.grid(row=0, column=2, padx=(15, 0))

        # Configure navigation frame columns for center alignment
        nav.grid_columnconfigure(1, weight=1)

        # Employee color editor button
        color_editor_btn = self.create_modern_button(nav_container, "🎨 Edit Colors",
                                                   self.show_color_editor, 'primary_dark', width=15, font_size_offset=2)
        color_editor_btn.pack(side="left", padx=(5, 10))

        # Color toggle button
        color_toggle_btn = self.create_modern_button(nav_container, "🎨 Toggle Colors",
                                                    self.toggle_employee_colors, 'primary_dark', width=15, font_size_offset=2)
        color_toggle_btn.pack(side="left", padx=(5, 10))


        # Employee stats button
        stats_btn = self.create_modern_button(nav_container, "📊 Employee Stats",
                                            self.show_employee_stats, 'primary_dark', width=15, font_size_offset=2)
        stats_btn.pack(side="left", padx=(5, 10))

        # PDF button
        pdf_btn = self.create_modern_button(nav_container, "📄 Generate PDF",
                                          self.generate_month_pdf, 'primary', width=15, font_size_offset=2)
        pdf_btn.pack(side="right", padx=(10, 0))

        # Calendar frame with shadow effect
        calendar_container = tk.Frame(self.schedule_tab, bg=self.colors['background'])
        calendar_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        self.calendar_frame = tk.Frame(calendar_container,
                                     bg=self.colors['surface'],
                                     relief='flat',
                                     bd=1,
                                     highlightbackground=self.colors['border'],
                                     highlightthickness=1,
                                     padx=10, pady=10)
        self.calendar_frame.pack(fill="both", expand=True)

        # Make calendar frame expand to fill space but constrain its growth
        self.schedule_tab.grid_rowconfigure(1, weight=1)
        self.schedule_tab.grid_columnconfigure(0, weight=1)

        # draw initial calendar
        self.draw_calendar()

    def setup_week_schedule_tab(self):
        """Create the week view tab with the same controls and action style as the month view."""
        self.week_schedule_tab.configure(bg=self.colors['background'])

        top = tk.Frame(self.week_schedule_tab, bg=self.colors['background'], pady=15)
        top.grid(row=0, column=0, sticky="ew")
        self.week_schedule_tab.grid_columnconfigure(0, weight=1)

        nav_container = tk.Frame(top, bg=self.colors['surface'], relief='flat', padx=20, pady=15)
        nav_container.grid(row=0, column=0, sticky="ew", padx=10)
        top.grid_columnconfigure(0, weight=1)

        nav = tk.Frame(nav_container, bg=self.colors['surface'])
        nav.pack(fill="x")

        base_font_size = self.calculate_font_size()

        self.week_prev_btn = self.create_modern_button(nav, "◀ Previous Week", self.prev_week, 'secondary', font_size_offset=2)
        self.week_prev_btn.grid(row=0, column=0, padx=(0, 15))

        self.week_label = tk.Label(nav, text="", font=("Segoe UI", base_font_size + 4, "bold"), bg=self.colors['surface'], fg=self.colors['text_primary'])
        self.week_label.grid(row=0, column=1, padx=15)

        self.week_next_btn = self.create_modern_button(nav, "Next Week ▶", self.next_week, 'secondary', font_size_offset=2)
        self.week_next_btn.grid(row=0, column=2, padx=(15, 0))

        nav.grid_columnconfigure(1, weight=1)

        color_editor_btn = self.create_modern_button(nav_container, "🎨 Edit Colors", self.show_color_editor, 'primary_dark', width=15, font_size_offset=2)
        color_editor_btn.pack(side="left", padx=(5, 10))

        color_toggle_btn = self.create_modern_button(nav_container, "🎨 Toggle Colors", self.toggle_employee_colors, 'primary_dark', width=15, font_size_offset=2)
        color_toggle_btn.pack(side="left", padx=(5, 10))

        stats_btn = self.create_modern_button(nav_container, "📊 Employee Stats", self.show_employee_stats, 'primary_dark', width=15, font_size_offset=2)
        stats_btn.pack(side="left", padx=(5, 10))

        pdf_btn = self.create_modern_button(nav_container, "📄 Generate PDF", self.generate_month_pdf, 'primary', width=15, font_size_offset=2)
        pdf_btn.pack(side="right", padx=(10, 0))

        calendar_container = tk.Frame(self.week_schedule_tab, bg=self.colors['background'])
        calendar_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        self.week_calendar_frame = tk.Frame(calendar_container, bg=self.colors['surface'], relief='flat', bd=1, highlightbackground=self.colors['border'], highlightthickness=1, padx=10, pady=10)
        self.week_calendar_frame.pack(fill="both", expand=True)

        self.week_schedule_tab.grid_rowconfigure(1, weight=1)
        self.week_schedule_tab.grid_columnconfigure(0, weight=1)

        self.draw_week_view()

    def prev_month(self):
        if self.current_month == 1:
            self.current_month = 12
            self.current_year -= 1
        else:
            self.current_month -= 1
        self.draw_calendar(mark_week_dirty=False)

    def next_month(self):
        if self.current_month == 12:
            self.current_month = 1
            self.current_year += 1
        else:
            self.current_month += 1
        self.draw_calendar(mark_week_dirty=False)

    def prev_week(self):
        self.current_week_start -= timedelta(days=7)
        self.draw_week_view()

    def next_week(self):
        self.current_week_start += timedelta(days=7)
        self.draw_week_view()

    def toggle_employee_colors(self):
        """Toggle the display of custom employee colors in the schedule view"""
        self.show_employee_colors = not self.show_employee_colors

        # Save the preference to settings
        self.set_setting('show_employee_colors', self.show_employee_colors)

        # Redraw the calendar to apply the color change
        self.draw_calendar()

    def show_color_editor(self):
        """Show comprehensive employee color editor dialog"""
        # Create dialog window
        dialog = tk.Toplevel(self.root)
        dialog.title("Employee Color Editor")
        dialog.transient(self.root)
        dialog.grab_set()

        # Set size and center the dialog
        self.center_dialog(dialog, width=700, height=900)

        # Main frame with padding
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill="both", expand=True)

        # Header
        header = tk.Label(main_frame,
                         text="Edit Employee Display Colors",
                         font=("Segoe UI", 14, "bold"),
                         bg=self.colors['background'],
                         fg=self.colors['text_primary'])
        header.pack(pady=(0, 20))

        # Instructions
        instructions = tk.Label(main_frame,
                               text="Select an employee from the list, then choose a color using the color picker or quick colors.",
                               font=("Segoe UI", 10),
                               bg=self.colors['background'],
                               fg=self.colors['text_secondary'],
                               wraplength=600)
        instructions.pack(pady=(0, 15))

        # Main content frame
        content_frame = tk.Frame(main_frame, bg=self.colors['background'])
        content_frame.pack(fill="both", expand=True)

        # Left side - Employee list
        left_frame = tk.Frame(content_frame, bg=self.colors['surface'], padx=15, pady=15)
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(left_frame, text="Select Employee:",
                font=("Segoe UI", 11, "bold"),
                bg=self.colors['surface'],
                fg=self.colors['text_primary']).pack(anchor="w", pady=(0, 10))

        # Employee listbox
        listbox_frame = tk.Frame(left_frame, bg=self.colors['surface'])
        listbox_frame.pack(fill="both", expand=True, pady=(0, 10))

        emp_listbox = tk.Listbox(listbox_frame,
                               font=("Segoe UI", 10),
                               bg=self.colors['surface_alt'],
                               fg=self.colors['text_primary'],
                               selectbackground=self.colors['primary'],
                               selectforeground='white',
                               relief='flat',
                               borderwidth=1,
                               highlightbackground=self.colors['border'],
                               highlightthickness=1,
                               activestyle='none')
        emp_listbox.pack(fill="both", expand=True)

        # Populate employee list
        employees = sorted(self.data.get("employees", []), key=lambda emp: emp.get("name", "").lower())
        for emp in employees:
            emp_listbox.insert(tk.END, emp["name"])

        # Right side - Color picker
        right_frame = tk.Frame(content_frame, bg=self.colors['surface'], padx=15, pady=15)
        right_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))

        tk.Label(right_frame, text="Choose Color:",
                font=("Segoe UI", 11, "bold"),
                bg=self.colors['surface'],
                fg=self.colors['text_primary']).pack(anchor="w", pady=(0, 10))

        # Current color display
        current_frame = tk.Frame(right_frame, bg=self.colors['surface'])
        current_frame.pack(fill="x", pady=(0, 15))

        tk.Label(current_frame, text="Current Color:",
                bg=self.colors['surface'],
                fg=self.colors['text_secondary']).pack(side="left")

        # Color preview
        color_preview = tk.Frame(current_frame, bg="#000000", width=80, height=30,
                               relief="solid", bd=1)
        color_preview.pack(side="left", padx=(10, 0))
        color_preview.pack_propagate(False)

        # Sample text preview
        sample_text = tk.Label(current_frame, text="Sample Name",
                             font=("Segoe UI", 10, "bold"),
                             bg=self.colors['surface'],
                             fg="#000000")
        sample_text.pack(side="left", padx=(10, 0))

        # Color picker section
        picker_frame = tk.Frame(right_frame, bg=self.colors['surface'])
        picker_frame.pack(fill="x", pady=(0, 15))

        # Built-in color chooser button
        def open_color_chooser():
            sel = emp_listbox.curselection()
            if not sel:
                messagebox.showwarning("No Selection", "Please select an employee first.")
                return

            # Get current color for the employee
            current_color = selected_color.get()

            # Center the color chooser dialog by temporarily positioning the parent
            # Get the current position of the main window
            root_x = self.root.winfo_x()
            root_y = self.root.winfo_y()
            root_width = self.root.winfo_width()
            root_height = self.root.winfo_height()

            # Calculate center position for the color chooser (approximate size 350x450)
            chooser_width = 350
            chooser_height = 450
            center_x = root_x + (root_width - chooser_width) // 2
            center_y = root_y + (root_height - chooser_height) // 2

            # Create a temporary invisible window to act as parent and position it
            temp_parent = tk.Toplevel(self.root)
            temp_parent.withdraw()  # Hide the window
            temp_parent.geometry(f"1x1+{center_x}+{center_y}")
            temp_parent.update()  # Force update to apply geometry

            # Open the color chooser dialog with the positioned parent
            color_result = colorchooser.askcolor(
                color=current_color,
                title="Choose Color for Employee",
                parent=temp_parent
            )

            # Clean up the temporary parent window
            temp_parent.destroy()

            # color_result is a tuple: (rgb_tuple, hex_string)
            if color_result[1]:  # If user didn't cancel
                chosen_color = color_result[1]
                auto_apply_color(chosen_color)

        color_chooser_btn = self.create_modern_button(picker_frame, "🎨 Open Color Picker",
                                                    open_color_chooser, 'primary')
        color_chooser_btn.pack(fill="x", pady=(0, 10))

        # Quick colors section
        quick_frame = tk.Frame(right_frame, bg=self.colors['surface'])
        quick_frame.pack(fill="x", pady=(0, 15))

        tk.Label(quick_frame, text="Quick Colors:",
                bg=self.colors['surface'],
                fg=self.colors['text_primary']).pack(anchor="w", pady=(0, 5))

        # Predefined colors (smaller set for quick access)
        quick_colors = [
            ["#ff4444", "#ff8800", "#ffdd00", "#88ff00", "#00ff44"],
            ["#00ffff", "#0088ff", "#4400ff", "#8800ff", "#ff00aa"],
            ["#ffffff", "#dddddd", "#999999", "#555555", "#000000"]
        ]

        selected_color = tk.StringVar(value="#000000")

        def update_preview():
            color = selected_color.get()
            color_preview.configure(bg=color)
            sample_text.configure(fg=color)

        def auto_apply_color(color):
            """Automatically apply color to selected employee"""
            sel = emp_listbox.curselection()
            if not sel:
                messagebox.showwarning("No Selection", "Please select an employee first.")
                return

            selected_color.set(color)
            update_preview()

            emp_name = emp_listbox.get(sel[0])

            # Find and update employee
            for emp in self.data.get("employees", []):
                if emp.get("name") == emp_name:
                    emp["color"] = color
                    break

            # Save data
            save_data(self.data)

            # Refresh calendar if it exists
            if hasattr(self, 'draw_calendar'):
                self.draw_calendar()

            # Show visual confirmation
            color_preview.flash()

        # Create quick color grid
        for row, color_row in enumerate(quick_colors):
            color_row_frame = tk.Frame(quick_frame, bg=self.colors['surface'])
            color_row_frame.pack(pady=2)

            for col, color in enumerate(color_row):
                color_button = tk.Button(color_row_frame, bg=color, width=3, height=1,
                                       relief="solid", bd=1, cursor="hand2",
                                       command=lambda c=color: auto_apply_color(c))
                color_button.pack(side="left", padx=1)

        # Manual hex entry (smaller, for advanced users)
        hex_frame = tk.Frame(right_frame, bg=self.colors['surface'])
        hex_frame.pack(fill="x", pady=(10, 15))

        tk.Label(hex_frame, text="Or enter hex color:",
                bg=self.colors['surface'],
                fg=self.colors['text_secondary'],
                font=("Segoe UI", 9)).pack(anchor="w")

        hex_entry_frame = tk.Frame(hex_frame, bg=self.colors['surface'])
        hex_entry_frame.pack(fill="x", pady=(5, 0))

        hex_color_var = tk.StringVar()
        hex_entry = ttk.Entry(hex_entry_frame, textvariable=hex_color_var, width=10)
        hex_entry.pack(side="left", padx=(0, 5))

        def apply_hex_color():
            hex_color = hex_color_var.get().strip()
            if hex_color.startswith('#') and len(hex_color) == 7:
                try:
                    # Validate hex color
                    int(hex_color[1:], 16)
                    auto_apply_color(hex_color)
                    hex_color_var.set("")  # Clear the entry
                except ValueError:
                    messagebox.showerror("Invalid Color", "Please enter a valid hex color (e.g., #ff0000)")
            else:
                messagebox.showerror("Invalid Format", "Please enter color in hex format (e.g., #ff0000)")

        ttk.Button(hex_entry_frame, text="Apply", command=apply_hex_color).pack(side="left")

        # Function to load employee's current color when selected
        def on_employee_select(event):
            sel = emp_listbox.curselection()
            if sel:
                emp_name = emp_listbox.get(sel[0])
                # Find employee's current color
                for emp in self.data.get("employees", []):
                    if emp.get("name") == emp_name:
                        current_color = emp.get("color", "#000000")
                        selected_color.set(current_color)
                        update_preview()
                        break

        emp_listbox.bind("<<ListboxSelect>>", on_employee_select)

        # Bottom buttons
        btn_frame = tk.Frame(main_frame, bg=self.colors['background'])
        btn_frame.pack(fill="x", pady=(20, 0))

        def reset_all_colors():
            if messagebox.askyesno("Reset All Colors",
                                    "Reset all employee colors to black?\n\nThis cannot be undone."):
                for emp in self.data.get("employees", []):
                    emp["color"] = "#000000"
                save_data(self.data)
                selected_color.set("#000000")
                update_preview()
                if hasattr(self, 'draw_calendar'):
                    self.draw_calendar()

        reset_btn = ttk.Button(btn_frame, text="Reset All to Black", command=reset_all_colors)
        reset_btn.pack(side="left")

        close_btn = ttk.Button(btn_frame, text="Close", command=dialog.destroy)
        close_btn.pack(side="right")

        # Select first employee if available
        if employees:
            emp_listbox.selection_set(0)
            on_employee_select(None)

    def get_heatmap_color_for_hours(self, hours, target_hours=20.0):
        """Calculate a color for the heatmap based on hours vs target
        Green at target (20 hours)
        Blue for hours < target
        Red for hours > target
        Returns a hex color string"""
        # Clamp hours to 0-40 range for gradient calculation
        hours = max(0, min(hours, 40))

        if hours <= target_hours:
            # Transition from blue (0,0,255) to green (0,255,0)
            ratio = hours / target_hours  # 0 to 1

            red = 0
            green = int(255 * ratio)
            blue = int(255 * (1 - ratio))
        else:
            # Transition from green (0,255,0) to red (255,0,0)
            ratio = (hours - target_hours) / (40 - target_hours)  # 0 to 1

            red = int(255 * ratio)
            green = int(255 * (1 - ratio))
            blue = 0

        # Convert to hex color
        return f"#{red:02x}{green:02x}{blue:02x}"

    def show_employee_stats(self):
        """Show employee hours and weekly staff coverage reports."""
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Employee Statistics - {calendar.month_name[self.current_month]} {self.current_year}")
        dialog.transient(self.root)
        dialog.grab_set()
        self.center_dialog(dialog, width=800, height=600)

        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill="both", expand=True)

        stats_notebook = ttk.Notebook(main_frame)
        stats_notebook.pack(fill="both", expand=True)
        heatmap_tab = ttk.Frame(stats_notebook, padding=12)
        coverage_tab = ttk.Frame(stats_notebook, padding=12)
        charts_tab = ttk.Frame(stats_notebook, padding=12)
        stats_notebook.add(heatmap_tab, text="Hours Heatmap")
        stats_notebook.add(coverage_tab, text="Staff Coverage")
        stats_notebook.add(charts_tab, text="Employee Charts")

        header = tk.Label(
            heatmap_tab,
            text=f"Employee Hours Summary - {calendar.month_name[self.current_month]} {self.current_year}",
            font=("Segoe UI", 14, "bold"),
            bg=self.colors['background'],
            fg=self.colors['text_primary'])
        header.pack(pady=(0, 16))

        table_frame = tk.Frame(heatmap_tab, bg=self.colors['surface'])
        table_frame.pack(fill="both", expand=True)

        month_start = datetime(self.current_year, self.current_month, 1)
        if self.current_month == 12:
            next_month = datetime(self.current_year + 1, 1, 1)
        else:
            next_month = datetime(self.current_year, self.current_month + 1, 1)
        month_end = next_month - timedelta(days=1)

        weeks = []
        current_start = month_start
        while current_start <= month_end:
            week_start = current_start - timedelta(days=current_start.weekday())
            week_end = week_start + timedelta(days=6)
            week_start = max(week_start, month_start)
            week_end = min(week_end, month_end)
            weeks.append((week_start, week_end))
            current_start = week_end + timedelta(days=1)
            if current_start.month != self.current_month:
                break

        headers = ["Employee"] + [
            f"Week {i + 1}\n({week[0].strftime('%m/%d')} - {week[1].strftime('%m/%d')})"
            for i, week in enumerate(weeks)]
        header_font = ("Segoe UI", 10, "bold")
        cell_font = ("Segoe UI", 9)

        for col, header_text in enumerate(headers):
            tk.Label(
                table_frame, text=header_text, font=header_font,
                bg=self.colors['primary'], fg='white', relief='solid',
                borderwidth=1, padx=10, pady=8).grid(
                    row=0, column=col, sticky="nsew")

        employees = sorted(
            self.data.get("employees", []),
            key=lambda emp: emp.get("name", "").lower())
        month_key = f"{self.current_year}-{self.current_month:02d}"
        schedule_data = self.data.get("schedule", {}).get(month_key, {})

        for row, employee in enumerate(employees, 1):
            emp_name = employee.get("name", "")
            tk.Label(
                table_frame, text=emp_name, font=cell_font,
                bg=self.colors['surface_alt'] if row % 2 == 0 else self.colors['surface'],
                fg=self.colors['text_primary'], relief='solid', borderwidth=1,
                padx=10, pady=6, anchor='w').grid(
                    row=row, column=0, sticky="nsew")

            for week_idx, (week_start, week_end) in enumerate(weeks):
                total_hours = 0
                current_day = week_start
                while current_day <= week_end:
                    day_str = current_day.strftime(DATE_FMT)
                    for shift in schedule_data.get(day_str, []):
                        if shift.get("employee") != emp_name:
                            continue
                        try:
                            start_time = shift.get("start", "")
                            end_time = shift.get("end", "")
                            if start_time and end_time:
                                start_dt = datetime.strptime(start_time, TIME_FMT)
                                end_dt = datetime.strptime(end_time, TIME_FMT)
                                if end_dt <= start_dt:
                                    end_dt += timedelta(days=1)
                                total_hours += (end_dt - start_dt).total_seconds() / 3600
                        except (ValueError, TypeError):
                            continue
                    current_day += timedelta(days=1)

                hours_text = f"{total_hours:.1f}" if total_hours > 0 else "0"
                bg_color = self.get_heatmap_color_for_hours(total_hours, target_hours=20.0)
                distance_from_target = abs(total_hours - 20)
                text_color = 'white' if distance_from_target > 10 else 'black'
                tk.Label(
                    table_frame, text=hours_text, font=cell_font,
                    bg=bg_color, fg=text_color, relief='solid', borderwidth=1,
                    padx=10, pady=6).grid(
                        row=row, column=week_idx + 1, sticky="nsew")

        for col in range(len(headers)):
            table_frame.grid_columnconfigure(col, weight=1)

        coverage_controls = ttk.Frame(coverage_tab)
        coverage_controls.pack(fill="x", pady=(0, 8))
        ttk.Label(coverage_controls, text="Week containing:").pack(side="left", padx=(0, 6))
        coverage_date = DateEntry(
            coverage_controls, width=12, date_pattern="mm/dd/yyyy",
            background=self.colors['primary'], foreground="white",
            borderwidth=0)
        coverage_date.set_date(date.today())
        coverage_date.pack(side="left")

        week_range_label = ttk.Label(coverage_controls, font=("Segoe UI", 10, "bold"))
        week_range_label.pack(side="left", padx=12)

        coverage_summary = tk.Label(
            coverage_tab, anchor="w", justify="left",
            bg=self.colors['surface'], fg=self.colors['text_primary'],
            font=("Segoe UI", 10), padx=8, pady=8)
        coverage_summary.pack(fill="x", pady=(0, 8))

        coverage_table_frame = ttk.Frame(coverage_tab)
        coverage_table_frame.pack(fill="both", expand=True)
        coverage_columns = ("day", "time", "staff_count", "employees")
        self.style.configure(
            "Coverage.Treeview",
            background=self.colors['surface'],
            foreground=self.colors['text_primary'],
            fieldbackground=self.colors['surface'],
            rowheight=24)
        self.style.configure(
            "Coverage.Treeview.Heading",
            background=self.colors['surface_alt'],
            foreground=self.colors['text_primary'],
            font=("Segoe UI", 9, "bold"))
        coverage_tree = ttk.Treeview(
            coverage_table_frame, columns=coverage_columns,
            show="headings", height=16, style="Coverage.Treeview")
        for column, title, width, anchor in (
                ("day", "Day", 145, "w"),
                ("time", "Time", 155, "center"),
                ("staff_count", "Staff", 65, "center"),
                ("employees", "Employees on duty", 330, "w")):
            coverage_tree.heading(column, text=title)
            coverage_tree.column(column, width=width, anchor=anchor, stretch=column in ("day", "employees"))
        coverage_tree.tag_configure("covered", background=self.colors['surface'])
        coverage_tree.tag_configure("uncovered", background="#7f1d1d", foreground="white")
        coverage_tree.tag_configure("closed", background=self.colors['surface_alt'])
        coverage_scrollbar = ttk.Scrollbar(
            coverage_table_frame, orient="vertical", command=coverage_tree.yview)
        coverage_tree.configure(yscrollcommand=coverage_scrollbar.set)
        coverage_tree.pack(side="left", fill="both", expand=True)
        coverage_scrollbar.pack(side="right", fill="y")

        def refresh_coverage(*_):
            selected_date = coverage_date.get_date()
            week_start = selected_date - timedelta(days=selected_date.weekday())
            week_end = week_start + timedelta(days=6)
            week_range_label.config(
                text=f"{week_start.strftime('%b %d')} - {week_end.strftime('%b %d, %Y')}")
            coverage_tree.delete(*coverage_tree.get_children())
            rows, totals = build_weekly_staff_coverage(self.data, week_start)
            for day_label, time_range, staff_count, employees_on_duty, status in rows:
                coverage_tree.insert(
                    "", "end",
                    values=(day_label, time_range, staff_count, employees_on_duty),
                    tags=(status,))

            coverage_summary.config(
                text=(
                    f"Open: {totals['open_hours']:.1f} hrs    "
                    f"Staffed: {totals['covered_hours']:.1f} hrs    "
                    f"Uncovered: {totals['uncovered_hours']:.1f} hrs    "
                    f"Staff-hours: {totals['staff_hours']:.1f}"))

        def change_coverage_week(offset):
            selected_date = coverage_date.get_date()
            selected_week = selected_date - timedelta(days=selected_date.weekday())
            coverage_date.set_date(selected_week + timedelta(days=offset * 7))
            refresh_coverage()

        ttk.Button(
            coverage_controls, text="Next Week",
            command=lambda: change_coverage_week(1)).pack(side="right")
        ttk.Button(
            coverage_controls, text="Previous Week",
            command=lambda: change_coverage_week(-1)).pack(side="right", padx=(0, 6))
        coverage_date.bind("<<DateEntrySelected>>", refresh_coverage)
        refresh_coverage()

        charts_controls = ttk.Frame(charts_tab)
        charts_controls.pack(fill="x", pady=(0, 8))
        ttk.Label(charts_controls, text="Employee:").pack(side="left", padx=(0, 6))
        chart_employees = sorted(
            emp.get("name", "") for emp in self.data.get("employees", [])
            if emp.get("name"))
        chart_employee = tk.StringVar(
            value=chart_employees[0] if chart_employees else "")
        chart_employee_combo = ttk.Combobox(
            charts_controls,
            textvariable=chart_employee,
            values=chart_employees,
            state="readonly" if chart_employees else "disabled",
            width=24)
        chart_employee_combo.pack(side="left", padx=(0, 12))

        ttk.Label(charts_controls, text="From:").pack(side="left", padx=(0, 6))
        chart_start_date = DateEntry(
            charts_controls, width=11, date_pattern="mm/dd/yyyy",
            background=self.colors['primary'], foreground="white", borderwidth=0)
        chart_start_date.set_date(date.today().replace(day=1))
        chart_start_date.pack(side="left", padx=(0, 10))
        ttk.Label(charts_controls, text="To:").pack(side="left", padx=(0, 6))
        chart_end_date = DateEntry(
            charts_controls, width=11, date_pattern="mm/dd/yyyy",
            background=self.colors['primary'], foreground="white", borderwidth=0)
        chart_end_date.set_date(date.today())
        chart_end_date.pack(side="left")

        charts_view = tk.Canvas(
            charts_tab, bg=self.colors['background'], highlightthickness=0)
        charts_scrollbar = ttk.Scrollbar(
            charts_tab, orient="vertical", command=charts_view.yview)
        charts_view.configure(yscrollcommand=charts_scrollbar.set)
        charts_scrollbar.pack(side="right", fill="y")
        charts_view.pack(side="left", fill="both", expand=True)
        charts_content = tk.Frame(charts_view, bg=self.colors['background'])
        charts_window = charts_view.create_window(
            (0, 0), window=charts_content, anchor="nw")
        charts_content.bind(
            "<Configure>",
            lambda _event: charts_view.configure(
                scrollregion=charts_view.bbox("all")))
        charts_view.bind(
            "<Configure>",
            lambda event: charts_view.itemconfigure(
                charts_window, width=event.width))

        chart_background = self.colors['surface']
        chart_foreground = self.colors['text_primary']
        monthly_chart = tk.Canvas(
            charts_content, height=280, bg=chart_background, highlightthickness=0)
        distribution_chart = tk.Canvas(
            charts_content, height=280, bg=chart_background, highlightthickness=0)
        weekly_chart = tk.Canvas(
            charts_content, height=280, bg=chart_background, highlightthickness=0)
        for chart in (monthly_chart, distribution_chart, weekly_chart):
            chart.pack(fill="x", expand=True, pady=(0, 10))

        chart_colors = ("#60a5fa", "#34d399", "#f59e0b")

        def draw_bar_chart(chart, title, values, label_format):
            chart.delete("all")
            width = max(chart.winfo_width(), 640)
            height = max(chart.winfo_height(), 250)
            chart.create_text(
                width / 2, 22, text=title, fill=chart_foreground,
                font=("Segoe UI", 13, "bold"))
            if not values:
                chart.create_text(
                    width / 2, height / 2, text="No schedule data in this range",
                    fill=self.colors['text_muted'], font=("Segoe UI", 10))
                return

            left, right, top, bottom = 58, width - 24, 55, height - 58
            plot_height = bottom - top
            max_value = max((value for _, value in values), default=0)
            scale_max = max_value if max_value > 0 else 1
            chart.create_line(left, top, left, bottom, fill=self.colors['border'])
            chart.create_line(left, bottom, right, bottom, fill=self.colors['border'])
            for tick in range(5):
                y = bottom - plot_height * tick / 4
                tick_value = scale_max * tick / 4
                chart.create_line(left, y, right, y, fill=self.colors['border'])
                chart.create_text(
                    left - 8, y, text=f"{tick_value:.0f}",
                    fill=self.colors['text_secondary'], anchor="e",
                    font=("Segoe UI", 8))

            slot_width = (right - left) / len(values)
            bar_width = max(2, min(34, slot_width * 0.62))
            label_step = max(1, (len(values) + 11) // 12)
            for index, (label, value) in enumerate(values):
                center_x = left + slot_width * (index + 0.5)
                bar_top = bottom - plot_height * value / scale_max
                chart.create_rectangle(
                    center_x - bar_width / 2, bar_top,
                    center_x + bar_width / 2, bottom,
                    fill=chart_colors[0], outline="")
                if len(values) <= 16:
                    chart.create_text(
                        center_x, max(top + 8, bar_top - 9),
                        text=f"{value:.1f}".rstrip("0").rstrip("."),
                        fill=chart_foreground, font=("Segoe UI", 8))
                if index % label_step == 0 or index == len(values) - 1:
                    chart.create_text(
                        center_x, bottom + 18, text=label_format(label),
                        fill=self.colors['text_secondary'], font=("Segoe UI", 8))

        def draw_distribution_chart(chart, distribution, range_text):
            chart.delete("all")
            width = max(chart.winfo_width(), 640)
            height = max(chart.winfo_height(), 250)
            chart.create_text(
                width / 2, 22, text=f"Shift Distribution ({range_text})",
                fill=chart_foreground, font=("Segoe UI", 13, "bold"))
            total_shifts = sum(distribution.values())
            if not total_shifts:
                chart.create_text(
                    width / 2, height / 2, text="No shifts in this range",
                    fill=self.colors['text_muted'], font=("Segoe UI", 10))
                return

            center_x, center_y, radius = width * 0.36, height * 0.55, 82
            start_angle = 90
            for index, (label, count) in enumerate(distribution.items()):
                if not count:
                    continue
                extent = count / total_shifts * 360
                chart.create_arc(
                    center_x - radius, center_y - radius,
                    center_x + radius, center_y + radius,
                    start=start_angle, extent=extent,
                    fill=chart_colors[index], outline=chart_background, width=2)
                start_angle += extent

            legend_x = width * 0.58
            for index, (label, count) in enumerate(distribution.items()):
                y = center_y - 34 + index * 30
                chart.create_rectangle(
                    legend_x, y - 7, legend_x + 14, y + 7,
                    fill=chart_colors[index], outline="")
                chart.create_text(
                    legend_x + 24, y, text=f"{label}: {count} ({count / total_shifts:.0%})",
                    fill=chart_foreground, anchor="w",
                    font=("Segoe UI", 10))

        def refresh_employee_charts(*_):
            if not chart_employees:
                for chart in (monthly_chart, distribution_chart, weekly_chart):
                    chart.delete("all")
                    chart.create_text(
                        max(chart.winfo_width(), 640) / 2, 130,
                        text="Add employees and schedule shifts to view charts",
                        fill=self.colors['text_muted'], font=("Segoe UI", 10))
                return

            start_date = chart_start_date.get_date()
            end_date = chart_end_date.get_date()
            if start_date > end_date:
                for chart in (monthly_chart, distribution_chart, weekly_chart):
                    chart.delete("all")
                    chart.create_text(
                        max(chart.winfo_width(), 640) / 2, 130,
                        text="The start date must be on or before the end date",
                        fill=self.colors['warning'], font=("Segoe UI", 10))
                return

            monthly, distribution, weekly = build_employee_chart_data(
                self.data, chart_employee.get(), start_date, end_date)
            range_text = (
                f"{start_date.strftime('%b %d, %Y')} - "
                f"{end_date.strftime('%b %d, %Y')}")
            draw_bar_chart(
                monthly_chart, f"Monthly Hours Worked ({range_text})",
                monthly, lambda month: month.strftime("%b %y"))
            draw_distribution_chart(distribution_chart, distribution, range_text)
            draw_bar_chart(
                weekly_chart, f"Weekly Hours Trend ({range_text})",
                weekly, lambda monday: monday.strftime("%b %d"))

        chart_employee_combo.bind(
            "<<ComboboxSelected>>", refresh_employee_charts)
        chart_start_date.bind(
            "<<DateEntrySelected>>", refresh_employee_charts)
        chart_end_date.bind(
            "<<DateEntrySelected>>", refresh_employee_charts)
        for chart in (monthly_chart, distribution_chart, weekly_chart):
            chart.bind("<Configure>", refresh_employee_charts)
        def scroll_charts(event):
            charts_view.yview_scroll(int(-event.delta / 120), "units")
            return "break"

        for scroll_widget in (charts_view, charts_content,
                              monthly_chart, distribution_chart, weekly_chart):
            scroll_widget.bind("<MouseWheel>", scroll_charts)
        refresh_employee_charts()

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill="x", pady=(20, 0))
        ttk.Button(btn_frame, text="Close", command=dialog.destroy).pack(side="right")

    def draw_calendar(self, mark_week_dirty=True):
        """Request a month-view refresh, animating only the visible schedule tab."""
        self._month_view_dirty = True
        if mark_week_dirty:
            self._week_view_dirty = True

        selected_tab = self.notebook.select()
        if selected_tab == str(self.week_schedule_tab):
            self._request_schedule_transition("week")
        elif selected_tab == str(self.schedule_tab):
            self._request_schedule_transition("month")

    def _render_calendar(self):
        """Rebuild the month calendar beneath the transition overlay."""

        # Clear old labels list
        self.schedule_labels = []
        self.day_labels = []  # Track day number labels for font updates

        # Check if this is just a font update (don't rebuild if not needed)
        if hasattr(self, '_skip_calendar_rebuild') and self._skip_calendar_rebuild:
            self._update_calendar_fonts_only()
            self._month_view_dirty = False
            return

        # Clear calendar
        for w in self.calendar_frame.winfo_children():
            w.destroy()

        # Calculate font sizes once for the entire calendar with modern fonts
        base_font_size = self.calculate_font_size()
        header_font = ("Segoe UI", base_font_size, "bold")
        day_font = ("Segoe UI", max(base_font_size - 3, 6), "bold")  # Much smaller day numbers
        shift_font_size = max(int(base_font_size * 0.85), self.min_font_size)
        shift_font = ("Segoe UI", shift_font_size)

        # Header label
        month_name = datetime(self.current_year, self.current_month, 1).strftime("%B %Y")
        self.month_label.config(text=month_name, font=("Segoe UI", base_font_size + 4, "bold"))

        # Configure calendar frame to expand cells evenly with proper constraints
        for i in range(7):  # 7 columns for days
            self.calendar_frame.grid_columnconfigure(i, weight=1, minsize=140)
        for i in range(7):  # 6 rows for weeks + 1 for headers
            if i == 0:  # Header row
                self.calendar_frame.grid_rowconfigure(i, weight=0, minsize=35)
            else:  # Calendar rows
                self.calendar_frame.grid_rowconfigure(i, weight=1, minsize=100, uniform="calendar_row")

        # Add global click handler to close menus when clicking outside cells
        def close_all_menus(event=None):
            # Import the class here to avoid circular reference
            if hasattr(self, '_temp_cell_menu_class'):
                if self._temp_cell_menu_class.active_manager:
                    self._temp_cell_menu_class.active_manager.hide_menu()

        self.calendar_frame.bind("<Button-1>", close_all_menus)

        # Weekday headers
        days_header = ["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"]
        day_abbrev = ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"]
        for c, (dh, abbrev) in enumerate(zip(days_header, day_abbrev)):
            header_frame = tk.Frame(self.calendar_frame,
                                  bg=self.colors['primary'],
                                  relief='flat',
                                  bd=0)
            header_frame.grid(row=0, column=c, padx=1, pady=1, sticky="nsew")

            lbl = tk.Label(header_frame, text=abbrev,
                         font=header_font,
                         bg=self.colors['primary'],
                         fg='white',
                         pady=8)
            lbl.pack(fill="both", expand=True)

        # Set calendar to start on Sunday (6 = Sunday in Python's calendar module)
        cal = calendar.Calendar(firstweekday=6)
        month_days = cal.monthdayscalendar(self.current_year, self.current_month)
        # Rows for weeks start at row 1
        for r, week in enumerate(month_days, start=1):
            for c, day in enumerate(week):
                # Create modern cell frame
                cell_bg = self.colors['surface'] if day > 0 else self.colors['surface_alt']
                if day > 0:
                    # Check if this day is a weekend for different styling
                    day_of_week = c  # 0=Sunday, 6=Saturday
                    if day_of_week == 0 or day_of_week == 6:  # Weekend
                        cell_bg = self.colors['surface_alt']

                cell_frame = tk.Frame(self.calendar_frame,
                                    bg=cell_bg,
                                    relief='flat',
                                    bd=1,
                                    highlightbackground=self.colors['border'],
                                    highlightthickness=1)
                cell_frame.grid(row=r, column=c, padx=1, pady=1, sticky="nsew")

                # Make the cell contents expand with the cell but with constraints
                cell_frame.grid_columnconfigure(0, weight=1)
                cell_frame.grid_rowconfigure(0, weight=0, minsize=25)  # Header row - fixed height
                cell_frame.grid_rowconfigure(1, weight=1)  # Content row - expandable but constrained
                cell_frame.grid_rowconfigure(2, weight=0, minsize=15)  # Bottom space for trigger icon

                # Create simple menu manager for this cell
                class CellMenuManager:
                    # Class variable to track currently active menu
                    active_manager = None

                    def __init__(self, master):
                        self.master = master
                        self.menu_visible = False
                        self.day_str = None
                        self.shifts = None
                        self.parent_app = None

                        # Create clean menu container
                        self.menu_frame = tk.Frame(master, bg="#2C2C2C", relief="raised", bd=2)
                        self.menu_frame.place_forget()  # Hidden initially

                        # Store original cell background for vignette effect
                        self.original_bg = master.cget('bg')

                        # Create menu buttons
                        self.create_menu_buttons()

                        # Track widgets for click binding
                        self.cell_widgets = []

                    def create_menu_buttons(self):
                        """Create clean, responsive menu buttons"""
                        # Base button configurations
                        button_configs = [
                            ("✎", "#4A90E2", "Edit shifts for this day", self.edit_action),
                            ("📋", "#50C878", "Copy all shifts from this day", self.handle_copy_action),
                            ("📄", "#FF8C42", "Paste copied shifts to this day", self.handle_paste_action),
                            ("🗑", "#FF6B6B", "Delete all shifts from this day", self.handle_delete_action)
                        ]

                        # Check if this day has store modifications and add undo button if so
                        if hasattr(self, 'day_str') and self.day_str and hasattr(self, 'parent_app') and self.parent_app:
                            store_modifications = self.parent_app.data.get("store_modifications", {})
                            if self.day_str in store_modifications:
                                modification = store_modifications[self.day_str]
                                if modification["type"] == "closure":
                                    tooltip = "Remove store closure and revert to normal hours"
                                else:  # modified_hours
                                    tooltip = "Remove modified hours and revert to normal hours"

                                # Add undo button as the first button
                                button_configs.insert(0, ("⟲", "#9B59B6", tooltip, self.handle_undo_modification))

                        for i, (icon, color, tooltip, action) in enumerate(button_configs):
                            btn = tk.Button(
                                self.menu_frame,
                                text=icon,
                                font=("Segoe UI", 12),
                                bg=color,
                                fg="white",
                                relief="flat",
                                bd=0,
                                width=3,
                                height=1,
                                cursor="hand2",
                                command=action
                            )
                            btn.pack(side="left", padx=2, pady=4)

                            # Add hover effects and tooltip
                            btn.bind("<Enter>", lambda e, b=btn, c=color, t=tooltip: self.on_button_enter_with_tooltip(b, e, c, t))
                            btn.bind("<Leave>", lambda e, b=btn, c=color: self.on_button_leave_with_tooltip(b, e, c))

                    def on_button_enter_with_tooltip(self, button, event, original_color, tooltip_text):
                        """Button hover effect with tooltip"""
                        # Lighten the color on hover
                        button.configure(bg=self.lighten_color(original_color))

                        # Show tooltip
                        self.show_tooltip(button, event, tooltip_text)

                    def on_button_leave_with_tooltip(self, button, event, original_color):
                        """Button leave effect with tooltip cleanup"""
                        button.configure(bg=original_color)

                        # Hide tooltip
                        self.hide_tooltip(button, event)

                    def show_tooltip(self, widget, event, text):
                        """Show tooltip with delay"""
                        # Cancel any existing tooltip timer
                        if hasattr(widget, 'tooltip_timer'):
                            widget.after_cancel(widget.tooltip_timer)

                        # Store event coordinates for use in delayed callback
                        widget.tooltip_x = event.x_root
                        widget.tooltip_y = event.y_root
                        widget.tooltip_text_stored = text

                        # Add a small delay before showing tooltip
                        widget.tooltip_timer = widget.after(500, lambda: self.do_show_tooltip(widget))

                    def do_show_tooltip(self, widget):
                        """Actually create and show the tooltip"""
                        try:
                            # Check if we still have coordinates (mouse might have left)
                            if not hasattr(widget, 'tooltip_x') or not hasattr(widget, 'tooltip_text_stored'):
                                return

                            tooltip = tk.Toplevel()
                            tooltip.wm_overrideredirect(True)
                            tooltip.wm_geometry(f"+{widget.tooltip_x+15}+{widget.tooltip_y+10}")

                            label = tk.Label(tooltip, text=widget.tooltip_text_stored, background="#2C3E50",
                                           fg="white", relief="solid", borderwidth=1,
                                           font=("Segoe UI", 9), padx=8, pady=4)
                            label.pack()

                            # Store tooltip reference
                            widget.tooltip = tooltip

                            # Auto-hide after 4 seconds
                            tooltip.after(4000, lambda: tooltip.destroy() if tooltip.winfo_exists() else None)
                        except Exception as e:
                            # DEBUG: Tooltip error
                            # print(f"Tooltip error: {e}")  # Debug output
                            pass

                    def hide_tooltip(self, widget, event):
                        """Hide tooltip and clean up"""
                        # Cancel pending tooltip if mouse leaves quickly
                        if hasattr(widget, 'tooltip_timer'):
                            widget.after_cancel(widget.tooltip_timer)
                            delattr(widget, 'tooltip_timer')

                        # Clear stored data
                        if hasattr(widget, 'tooltip_x'):
                            delattr(widget, 'tooltip_x')
                        if hasattr(widget, 'tooltip_y'):
                            delattr(widget, 'tooltip_y')
                        if hasattr(widget, 'tooltip_text_stored'):
                            delattr(widget, 'tooltip_text_stored')

                        # Hide existing tooltip
                        if hasattr(widget, 'tooltip'):
                            try:
                                if widget.tooltip.winfo_exists():
                                    widget.tooltip.destroy()
                            except:
                                pass

                    def on_button_enter(self, button, original_color):
                        """Button hover effect"""
                        # Lighten the color on hover
                        button.configure(bg=self.lighten_color(original_color))

                    def on_button_leave(self, button, original_color):
                        """Button leave effect"""
                        button.configure(bg=original_color)

                    def lighten_color(self, color):
                        """Lighten a hex color"""
                        try:
                            color = color.lstrip('#')
                            rgb = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
                            # Lighten by adding 30 to each component, max 255
                            lighter_rgb = tuple(min(255, c + 30) for c in rgb)
                            return f"#{lighter_rgb[0]:02x}{lighter_rgb[1]:02x}{lighter_rgb[2]:02x}"
                        except:
                            return color

                    def show_menu(self):
                        """Show menu in center of cell"""
                        if CellMenuManager.active_manager and CellMenuManager.active_manager != self:
                            CellMenuManager.active_manager.hide_menu()

                        CellMenuManager.active_manager = self
                        self.menu_visible = True

                        # Apply vignette effect
                        self.apply_vignette()

                        # Position menu in center of cell
                        self.position_menu()
                        self.menu_frame.tkraise()

                    def hide_menu(self):
                        """Hide menu and restore cell appearance"""

                        if self.menu_visible:
                            self.menu_visible = False
                            # Safety check: only hide menu if it still exists
                            try:
                                if self.menu_frame and self.menu_frame.winfo_exists():
                                    self.menu_frame.place_forget()
                            except tk.TclError:
                                # Menu frame was already destroyed, ignore the error
                                pass
                            self.remove_vignette()

                            if CellMenuManager.active_manager == self:
                                CellMenuManager.active_manager = None

                    def position_menu(self):
                        """Position menu in center of cell"""
                        self.master.update_idletasks()
                        self.menu_frame.update_idletasks()

                        # Get cell dimensions
                        cell_width = self.master.winfo_width()
                        cell_height = self.master.winfo_height()
                        menu_width = self.menu_frame.winfo_reqwidth()
                        menu_height = self.menu_frame.winfo_reqheight()

                        # Center the menu
                        x = (cell_width - menu_width) // 2
                        y = (cell_height - menu_height) // 2

                        self.menu_frame.place(x=x, y=y)

                    def apply_vignette(self):
                        """Apply subtle vignette effect to cell"""
                        darkened = self.darken_color(self.original_bg)
                        self.master.configure(bg=darkened)

                    def remove_vignette(self):
                        """Remove vignette effect"""
                        try:
                            if self.master and self.master.winfo_exists():
                                self.master.configure(bg=self.original_bg)
                        except tk.TclError:
                            # Master widget was already destroyed, ignore the error
                            pass

                    def darken_color(self, color):
                        """Darken a color by 20%"""
                        try:
                            if color.startswith('#'):
                                color = color[1:]

                            r, g, b = int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)
                            r, g, b = int(r * 0.8), int(g * 0.8), int(b * 0.8)
                            return f"#{r:02x}{g:02x}{b:02x}"
                        except:
                            return "#E0E0E0"

                    def toggle_menu(self):
                        """Toggle menu visibility"""
                        if self.menu_visible:
                            self.hide_menu()
                        else:
                            self.show_menu()

                    def setup_cell_click(self, day_str, shifts, parent_app):
                        """Setup cell for click interaction"""
                        self.day_str = day_str
                        self.shifts = shifts
                        self.parent_app = parent_app

                        # Recreate menu buttons now that we have all the context
                        self.refresh_menu_buttons()

                        # Bind click to entire cell
                        self.master.bind("<Button-1>", self.handle_cell_click)

                        # Bind click to all child widgets too
                        self.bind_widget_clicks(self.master)

                    def refresh_menu_buttons(self):
                        """Refresh menu buttons with current context"""
                        # Clear existing buttons
                        for widget in self.menu_frame.winfo_children():
                            widget.destroy()

                        # Recreate buttons with current context
                        self.create_menu_buttons()

                    def bind_widget_clicks(self, widget):
                        """Recursively bind clicks to all widgets in cell"""
                        try:
                            for child in widget.winfo_children():
                                if child != self.menu_frame:
                                    child.bind("<Button-1>", self.handle_cell_click)
                                    self.bind_widget_clicks(child)
                        except:
                            pass

                    def handle_cell_click(self, event=None):
                        """Handle cell click to toggle menu"""
                        if event:
                            # Prevent event propagation
                            try:
                                event.widget.tk.call('break')
                            except:
                                pass

                        # If there's already an active menu from another cell, hide it first
                        if CellMenuManager.active_manager and CellMenuManager.active_manager != self:
                            CellMenuManager.active_manager.hide_menu()

                        # If this cell's menu is visible, hide it (click to close)
                        if self.menu_visible:
                            self.hide_menu()
                        else:
                            # Show this cell's menu
                            self.show_menu()

                        return "break"

                    # Action methods
                    def edit_action(self):
                        """Handle edit action"""
                        self.hide_menu()
                        if self.parent_app:
                            self.parent_app.open_day_editor_dialog(self.day_str, self.shifts)

                    def create_modern_bubble_button(self, icon, primary_color, hover_color, tooltip):
                        """Create a modern bubble-style button with smooth hover effects"""
                        btn_frame = tk.Frame(self.button_container, bg=self.button_container.cget('bg'))

                        # Main button with fixed icon and consistent styling
                        btn = tk.Label(btn_frame, text=icon, font=("Segoe UI", 14, "bold"),
                                     fg="white", bg=primary_color, cursor="hand2",
                                     width=3, height=1, relief="raised", bd=2)
                        btn.pack(padx=2, pady=2)

                        # Store colors and icon for hover effects (icon never changes)
                        btn.primary_color = primary_color
                        btn.hover_color = hover_color
                        btn.tooltip_text = tooltip
                        btn.original_icon = icon  # Store the original icon

                        # Add shadow effect by creating a background frame
                        shadow_frame = tk.Frame(btn_frame, bg="#CCCCCC", height=2)
                        shadow_frame.pack(fill="x", padx=4)

                        # Bind hover effects and tooltip together
                        btn.bind("<Enter>", lambda e: self.on_bubble_button_enter_with_tooltip(btn, e))
                        btn.bind("<Leave>", lambda e: self.on_bubble_button_leave_with_tooltip(btn, e))

                        return btn_frame

                    def on_bubble_button_enter_with_tooltip(self, btn, event):
                        """Handle button enter with both hover effect and tooltip"""
                        # Apply hover effect
                        self.on_button_hover_enter(btn)

                        # Show tooltip
                        self.show_bubble_tooltip(btn, event, btn.tooltip_text)

                    def on_bubble_button_leave_with_tooltip(self, btn, event):
                        """Handle button leave with both hover effect and tooltip cleanup"""
                        # Remove hover effect
                        self.on_button_hover_leave(btn)

                        # Hide tooltip
                        self.hide_bubble_tooltip(btn, event)

                    def show_bubble_tooltip(self, widget, event, text):
                        """Show tooltip with delay"""
                        # Cancel any existing tooltip timer
                        if hasattr(widget, 'tooltip_timer'):
                            widget.after_cancel(widget.tooltip_timer)

                        # Store event coordinates for use in delayed callback
                        widget.tooltip_x = event.x_root
                        widget.tooltip_y = event.y_root
                        widget.tooltip_text_stored = text

                        # Add a small delay before showing tooltip
                        widget.tooltip_timer = widget.after(500, lambda: self.do_show_bubble_tooltip(widget))

                    def do_show_bubble_tooltip(self, widget):
                        """Actually create and show the tooltip"""
                        try:
                            # Check if we still have coordinates (mouse might have left)
                            if not hasattr(widget, 'tooltip_x') or not hasattr(widget, 'tooltip_text_stored'):
                                return

                            tooltip = tk.Toplevel()
                            tooltip.wm_overrideredirect(True)
                            tooltip.wm_geometry(f"+{widget.tooltip_x+15}+{widget.tooltip_y+10}")

                            label = tk.Label(tooltip, text=widget.tooltip_text_stored, background="#2C3E50",
                                           fg="white", relief="solid", borderwidth=1,
                                           font=("Segoe UI", 9), padx=8, pady=4)
                            label.pack()

                            # Store tooltip reference
                            widget.tooltip = tooltip

                            # Auto-hide after 4 seconds
                            tooltip.after(4000, lambda: tooltip.destroy() if tooltip.winfo_exists() else None)
                        except Exception as e:
                            # DEBUG: Tooltip error
                            # print(f"Tooltip error: {e}")  # Debug output
                            pass

                    def hide_bubble_tooltip(self, widget, event):
                        """Hide tooltip and clean up"""
                        # Cancel pending tooltip if mouse leaves quickly
                        if hasattr(widget, 'tooltip_timer'):
                            widget.after_cancel(widget.tooltip_timer)
                            delattr(widget, 'tooltip_timer')

                        # Clear stored data
                        if hasattr(widget, 'tooltip_x'):
                            delattr(widget, 'tooltip_x')
                        if hasattr(widget, 'tooltip_y'):
                            delattr(widget, 'tooltip_y')
                        if hasattr(widget, 'tooltip_text_stored'):
                            delattr(widget, 'tooltip_text_stored')

                        # Hide existing tooltip
                        if hasattr(widget, 'tooltip'):
                            try:
                                if widget.tooltip.winfo_exists():
                                    widget.tooltip.destroy()
                            except:
                                pass

                    def on_button_hover_enter(self, btn):
                        """Smooth hover enter effect for buttons - no size changes"""
                        btn.configure(bg=btn.hover_color, relief="solid", bd=2)

                    def on_button_hover_leave(self, btn):
                        """Smooth hover leave effect for buttons - no size changes"""
                        btn.configure(bg=btn.primary_color, relief="raised", bd=2)

                    def on_cell_resize(self, event=None):
                        """Handle cell resize events to update hover areas"""
                        # Only process resize events for the master cell frame
                        if event and event.widget != self.master:
                            return

                        # Update trigger icon size based on new cell size
                        self.update_trigger_icon_for_size()

                        # If buttons are visible, reposition them
                        if self.menu_visible:
                            try:
                                # Reposition button container
                                self.button_container.place(relx=0.5, rely=0.70, anchor="center")
                                self.button_container.lift()
                            except:
                                pass
                        elif self.hover_active:
                            # Reposition trigger icon if it's visible
                            try:
                                self.trigger_icon.place(relx=0.5, rely=0.95, anchor="s")
                                self.trigger_icon.lift()
                            except:
                                pass

                        # Start continuous tracking for a short period after resize
                        self.start_continuous_tracking()

                    def start_continuous_tracking(self):
                        """Start continuous mouse tracking for better resize responsiveness"""
                        if not self.continuous_tracking:
                            self.continuous_tracking = True
                            self.track_mouse_continuously()
                            # Stop continuous tracking after 2 seconds
                            if self.tracking_timer:
                                self.master.after_cancel(self.tracking_timer)
                            self.tracking_timer = self.master.after(2000, self.stop_continuous_tracking)

                    def stop_continuous_tracking(self):
                        """Stop continuous mouse tracking"""
                        self.continuous_tracking = False
                        if self.tracking_timer:
                            self.master.after_cancel(self.tracking_timer)
                            self.tracking_timer = None

                    def track_mouse_continuously(self):
                        """Continuously track mouse position during resize periods"""
                        if not self.continuous_tracking:
                            return

                        try:
                            # Check current mouse position
                            mouse_over_cell = self.is_mouse_over_cell()
                            mouse_over_buttons = self.mouse_over_buttons()

                            if mouse_over_cell and not self.hover_active:
                                # Hide trigger icon from previously active hover manager
                                if CellMenuManager.active_manager and CellMenuManager.active_manager != self:
                                    CellMenuManager.active_manager.hide_menu()

                                # Set this as the active hover manager
                                CellMenuManager.active_manager = self

                                self.hover_active = True
                                self.mouse_inside = True
                                self.show_trigger_icon()
                            elif not mouse_over_cell and not mouse_over_buttons and self.hover_active:
                                self.hover_active = False
                                self.mouse_inside = False
                                self.hide_trigger_icon()
                                if self.menu_visible:
                                    self.hide_menu()
                        except:
                            pass

                        # Continue tracking
                        if self.continuous_tracking:
                            self.master.after(100, self.track_mouse_continuously)

                    def show_buttons(self):
                        """Show buttons with instant pop-in effect and vignette"""
                        if self.menu_visible:
                            return

                        self.menu_visible = True

                        # Add vignette effect - darken the cell background slightly
                        self.apply_vignette()

                        # Position button container at final position
                        self.button_container.place(relx=0.5, rely=0.70, anchor="center")

                        # Pack buttons horizontally with spacing
                        for i, btn_frame in enumerate([self.edit_btn, self.copy_btn, self.paste_btn, self.delete_btn]):
                            if self.should_show_button(i):
                                btn_frame.pack(side="left", padx=2)

                        # Ensure button container is on top
                        self.button_container.lift()

                    def hide_buttons(self):
                        """Hide buttons with instant pop-out effect and remove vignette"""
                        if not self.menu_visible:
                            return

                        self.menu_visible = False

                        # Remove vignette effect - restore original background
                        self.remove_vignette()

                        # Hide button container immediately
                        try:
                            self.button_container.place_forget()
                            # Unpack all buttons
                            for btn_frame in [self.edit_btn, self.copy_btn, self.paste_btn, self.delete_btn]:
                                btn_frame.pack_forget()
                        except:
                            pass

                    def apply_vignette(self):
                        """Apply vignette effect to highlight the active cell"""
                        try:
                            # Store original colors if not already stored
                            if not hasattr(self, 'original_colors'):
                                self.original_colors = {}
                                for widget in self.widgets_to_tint:
                                    try:
                                        self.original_colors[widget] = widget.cget('bg')
                                    except:
                                        pass

                            # Apply darker background to create vignette effect
                            for widget in self.widgets_to_tint:
                                try:
                                    original_color = self.original_colors.get(widget, "#F5F5F5")
                                    # Darken the color by reducing RGB values
                                    darkened_color = self.darken_color(original_color, 0.15)
                                    widget.configure(bg=darkened_color)
                                except:
                                    pass
                        except:
                            pass

                    def remove_vignette(self):
                        """Remove vignette effect and restore original colors"""
                        try:
                            if hasattr(self, 'original_colors'):
                                for widget in self.widgets_to_tint:
                                    try:
                                        original_color = self.original_colors.get(widget, "#F5F5F5")
                                        widget.configure(bg=original_color)
                                    except:
                                        pass
                        except:
                            pass

                    def darken_color(self, color, factor):
                        """Darken a color by the given factor (0.0 to 1.0)"""
                        try:
                            # Handle different color formats
                            if color.startswith('#'):
                                # Hex color
                                r = int(color[1:3], 16)
                                g = int(color[3:5], 16)
                                b = int(color[5:7], 16)
                            else:
                                # Named color - convert to approximate RGB
                                color_map = {
                                    'white': (255, 255, 255),
                                    'SystemButtonFace': (240, 240, 240),
                                    'lightgray': (211, 211, 211),
                                    'gray': (128, 128, 128)
                                }
                                r, g, b = color_map.get(color.lower(), (240, 240, 240))

                            # Darken by reducing RGB values
                            r = int(r * (1 - factor))
                            g = int(g * (1 - factor))
                            b = int(b * (1 - factor))

                            return f"#{r:02x}{g:02x}{b:02x}"
                        except:
                            return "#E0E0E0"  # Fallback darkened color

                    def should_show_button(self, button_index):
                        """Determine which buttons to show based on shifts"""
                        has_shifts = self.shifts and len(self.shifts) > 0
                        has_copied_shifts = hasattr(self.parent_app, 'copied_shifts') and self.parent_app.copied_shifts

                        if button_index == 0:  # Edit button - always show
                            return True
                        elif button_index == 1:  # Copy button - only if has shifts
                            return has_shifts
                        elif button_index == 2:  # Paste button - only if has copied shifts
                            return has_copied_shifts
                        elif button_index == 3:  # Delete button - only if has shifts
                            return has_shifts
                        return False

                    def set_actions(self, day_str, shifts, parent_app):
                        """Set up action bindings for the new cell-click system"""
                        self.day_str = day_str
                        self.shifts = shifts
                        self.parent_app = parent_app

                        # Set up button actions with event stopping
                        edit_btn = self.edit_btn.winfo_children()[0]  # Get the actual button label
                        copy_btn = self.copy_btn.winfo_children()[0]
                        paste_btn = self.paste_btn.winfo_children()[0]
                        delete_btn = self.delete_btn.winfo_children()[0]

                        # Edit button - open day editor
                        edit_btn.bind("<Button-1>", lambda e: self.handle_edit_action_with_stop(e))

                        # Copy button - start copy operation
                        copy_btn.bind("<Button-1>", lambda e: self.handle_copy_action_with_stop(e))

                        # Paste button - paste copied shifts
                        paste_btn.bind("<Button-1>", lambda e: self.handle_paste_action_with_stop(e))

                        # Delete button - delete shifts with confirmation
                        delete_btn.bind("<Button-1>", lambda e: self.handle_delete_action_with_stop(e))

                    def handle_cell_click(self, event):
                        """Handle clicking anywhere in the cell"""
                        # Prevent rapid double-clicks from causing issues
                        current_time = self.master.tk.call('clock', 'milliseconds')
                        if hasattr(self, 'last_click_time') and (current_time - self.last_click_time) < 200:
                            return
                        self.last_click_time = current_time

                        # First, hide UI from any other active cell
                        if CellMenuManager.active_manager and CellMenuManager.active_manager != self:
                            CellMenuManager.active_manager.hide_menu()

                        # Set this as the active manager
                        CellMenuManager.active_manager = self

                        # Toggle buttons for this cell
                        if self.menu_visible:
                            # Hide buttons if they're visible
                            self.hide_menu()
                            # Clear active manager when hiding
                            if CellMenuManager.active_manager == self:
                                CellMenuManager.active_manager = None
                        else:
                            # Show buttons if they're not visible
                            self.show_menu()

                    def is_click_on_button(self, event):
                        """Check if the click was on a button"""
                        if not self.menu_visible:
                            return False

                        # Get click coordinates relative to the master widget
                        try:
                            # Convert click coordinates to master widget coordinates
                            click_x = event.x_root - self.master.winfo_rootx()
                            click_y = event.y_root - self.master.winfo_rooty()

                            # Check if click is in button area
                            return self.is_point_in_button_area(click_x, click_y)
                        except:
                            return False

                    def is_point_in_button_area(self, x, y):
                        """Check if a point is in the button area"""
                        try:
                            cell_width = self.master.winfo_width()
                            cell_height = self.master.winfo_height()

                            if cell_width <= 0 or cell_height <= 0:
                                return False

                            # Calculate button area (same as mouse_over_buttons method)
                            button_center_y = cell_height * 0.70
                            button_area_height = 40

                            button_area_x1 = cell_width * 0.2
                            button_area_x2 = cell_width * 0.8
                            button_area_y1 = button_center_y - button_area_height // 2
                            button_area_y2 = button_center_y + button_area_height // 2

                            return (button_area_x1 <= x <= button_area_x2 and
                                   button_area_y1 <= y <= button_area_y2)
                        except:
                            return False

                    def handle_edit_action(self):
                        """Handle edit button click"""
                        self.parent_app.open_day_editor(self.day_str)
                        self.hide_menu()  # Hide buttons after action
                        # Clear active manager after action
                        if CellMenuManager.active_manager == self:
                            CellMenuManager.active_manager = None

                    def handle_copy_action(self):
                        """Handle copy button click"""
                        if self.shifts and len(self.shifts) > 0:
                            # Start copy operation
                            self.parent_app.copy_day_shifts(self.day_str, self.shifts)
                            self.hide_menu()  # Hide buttons after action
                            # Clear active manager after action
                            if CellMenuManager.active_manager == self:
                                CellMenuManager.active_manager = None

                    def handle_paste_action(self):
                        """Handle paste button click"""
                        # DEBUG: Paste action debugging
                        # print(f"\n🖱️  PASTE BUTTON CLICKED for day: {self.day_str}")

                        if hasattr(self.parent_app, 'copied_shifts'):
                            if self.parent_app.copied_shifts:
                                # Hide menu BEFORE calling paste to prevent widget destruction issues
                                self.hide_menu()
                                # Clear active manager after action
                                if CellMenuManager.active_manager == self:
                                    CellMenuManager.active_manager = None
                                self.parent_app.paste_day_shifts(self.day_str)

                    def handle_delete_action(self):
                        """Handle delete button click with confirmation"""
                        if not self.shifts or len(self.shifts) == 0:
                            self.hide_menu()  # Hide buttons even if no shifts
                            # Clear active manager
                            if CellMenuManager.active_manager == self:
                                CellMenuManager.active_manager = None
                            return

                        # Show confirmation dialog
                        from tkinter import messagebox
                        day_date = datetime.strptime(self.day_str, "%Y-%m-%d").strftime("%A, %B %d, %Y")

                        result = messagebox.askyesno(
                            "Confirm Delete",
                            f"Are you sure you want to delete all shifts for {day_date}?\n\n"
                            f"This will remove {len(self.shifts)} shift(s) and cannot be undone.",
                            icon="warning"
                        )

                        if result:
                            self.parent_app.delete_day_shifts(self.day_str)

                        self.hide_menu()  # Hide buttons after action
                        # Clear active manager after action
                        if CellMenuManager.active_manager == self:
                            CellMenuManager.active_manager = None

                    def handle_undo_modification(self):
                        """Handle undo store modification button click"""
                        if self.day_str and self.parent_app:
                            # Hide menu before calling undo to prevent widget destruction issues
                            self.hide_menu()
                            # Clear active manager after action
                            if CellMenuManager.active_manager == self:
                                CellMenuManager.active_manager = None
                            # Call the undo method from the parent app
                            self.parent_app.undo_store_modification(self.day_str)

                    # New action methods that stop event propagation
                    def handle_edit_action_with_stop(self, event):
                        """Handle edit button click and stop event propagation"""
                        event.stopPropagation() if hasattr(event, 'stopPropagation') else None
                        self.handle_edit_action()
                        return "break"  # Tkinter way to stop event propagation

                    def handle_copy_action_with_stop(self, event):
                        """Handle copy button click and stop event propagation"""
                        event.stopPropagation() if hasattr(event, 'stopPropagation') else None
                        self.handle_copy_action()
                        return "break"

                    def handle_paste_action_with_stop(self, event):
                        """Handle paste button click and stop event propagation"""
                        event.stopPropagation() if hasattr(event, 'stopPropagation') else None
                        self.handle_paste_action()
                        return "break"

                    def handle_delete_action_with_stop(self, event):
                        """Handle delete button click and stop event propagation"""
                        event.stopPropagation() if hasattr(event, 'stopPropagation') else None
                        self.handle_delete_action()
                        return "break"

                    def add_widget(self, widget):
                        """Add widget to click tracking"""
                        self.widgets_to_tint.append(widget)
                        # Bind click events to the widget
                        widget.bind("<Button-1>", self.handle_cell_click)

                    def on_mouse_motion(self, event=None):
                        """Handle mouse motion for continuous tracking"""
                        current_time = self.master.tk.call('clock', 'milliseconds')

                        # Throttle motion events to avoid performance issues
                        if current_time - self.last_mouse_check < 50:  # 50ms throttle
                            return

                        self.last_mouse_check = current_time

                        # Check if we should show/hide UI elements based on current position
                        mouse_over_cell = self.is_mouse_over_cell()

                        if mouse_over_cell and not self.hover_active:
                            # Hide trigger icon from previously active hover manager
                            if CellMenuManager.active_manager and CellMenuManager.active_manager != self:
                                CellMenuManager.active_manager.hide_menu()

                            # Set this as the active hover manager
                            CellMenuManager.active_manager = self

                            self.hover_active = True
                            self.mouse_inside = True
                            self.show_trigger_icon()
                        elif not mouse_over_cell and self.hover_active and not self.mouse_over_buttons():
                            self.hover_active = False
                            self.mouse_inside = False
                            self.master.after(50, self.check_hide_ui)

                    def on_cell_enter(self, event=None):
                        """Handle mouse entering the cell - show trigger icon"""
                        # Force hide UI from previously active hover manager (including buttons)
                        if CellMenuManager.active_manager and CellMenuManager.active_manager != self:
                            CellMenuManager.active_manager.hide_menu()

                        # Set this as the active hover manager
                        CellMenuManager.active_manager = self

                        self.hover_active = True
                        self.mouse_inside = True
                        self.show_trigger_icon()

                    def on_cell_leave(self, event=None):
                        """Handle mouse leaving the cell - hide trigger icon and buttons"""
                        self.hover_active = False
                        self.mouse_inside = False
                        # Shorter delay for more responsive behavior
                        self.master.after(50, self.check_hide_ui)

                    def ensure_clean_state(self):
                        """Ensure UI is in a clean state before showing new elements"""
                        # Hide buttons immediately if they're visible
                        if self.menu_visible:
                            self.menu_visible = False
                            try:
                                self.button_container.place_forget()
                                for btn_frame in [self.edit_btn, self.copy_btn, self.paste_btn, self.delete_btn]:
                                    btn_frame.pack_forget()
                            except:
                                pass

                    def check_hide_ui(self):
                        """Check if we should hide the UI elements with improved detection"""
                        current_time = self.master.tk.call('clock', 'milliseconds')

                        # Prevent excessive checking
                        if current_time - self.last_mouse_check < self.mouse_check_interval:
                            return

                        self.last_mouse_check = current_time

                        # Check if mouse is still over the cell or buttons
                        mouse_over_cell = self.is_mouse_over_cell()
                        mouse_over_buttons = self.mouse_over_buttons()

                        if not mouse_over_cell and not mouse_over_buttons:
                            self.hide_trigger_icon()
                            if self.menu_visible:
                                self.hide_menu()
                        elif mouse_over_cell and not self.hover_active:
                            # Mouse re-entered cell area
                            self.hover_active = True
                            self.show_trigger_icon()

                    def is_mouse_over_cell(self):
                        """Check if mouse is over the cell with improved accuracy"""
                        try:
                            # Get mouse position relative to master widget
                            mouse_x = self.master.winfo_pointerx() - self.master.winfo_rootx()
                            mouse_y = self.master.winfo_pointery() - self.master.winfo_rooty()

                            # Get actual cell dimensions
                            cell_width = self.master.winfo_width()
                            cell_height = self.master.winfo_height()

                            # Check if within cell bounds with small margin
                            margin = 2
                            return (0 - margin <= mouse_x <= cell_width + margin and
                                   0 - margin <= mouse_y <= cell_height + margin)
                        except:
                            return False

                    def mouse_over_buttons(self):
                        """Check if mouse is over the button area with improved accuracy"""
                        try:
                            # Only check if buttons are actually visible
                            if not self.menu_visible:
                                return False

                            # Get mouse position relative to master widget
                            mouse_x = self.master.winfo_pointerx() - self.master.winfo_rootx()
                            mouse_y = self.master.winfo_pointery() - self.master.winfo_rooty()

                            # Get actual cell dimensions
                            cell_width = self.master.winfo_width()
                            cell_height = self.master.winfo_height()

                            # Check if cell dimensions are valid
                            if cell_width <= 0 or cell_height <= 0:
                                return False

                            # Calculate button area based on actual positioning (70% from top)
                            button_center_y = cell_height * 0.70
                            button_area_height = 40  # More precise button area

                            button_area_x1 = cell_width * 0.2   # More conservative horizontal area
                            button_area_x2 = cell_width * 0.8
                            button_area_y1 = button_center_y - button_area_height // 2
                            button_area_y2 = button_center_y + button_area_height // 2

                            return (button_area_x1 <= mouse_x <= button_area_x2 and
                                   button_area_y1 <= mouse_y <= button_area_y2)
                        except:
                            return False

                # Create and configure menu manager for this cell
                hover_mgr = CellMenuManager(cell_frame)

                # Store reference to the class for global access (only once)
                if not hasattr(self, '_temp_cell_menu_class'):
                    self._temp_cell_menu_class = CellMenuManager

                # Store reference for font updates
                cell_frame._hover_mgr = hover_mgr

                if day == 0:
                    # empty cell - set minimum size and darken background
                    cell_frame.config(bg="#D3D3D3")  # Light gray for empty cells
                    spacer = tk.Frame(cell_frame, width=140, height=100, bg="#D3D3D3")
                    spacer.grid(row=0, column=0)
                    continue

                # Check if store is closed on this day
                day_dt = date(self.current_year, self.current_month, day)
                day_str = day_dt.strftime(DATE_FMT)
                day_name = day_dt.strftime("%A").lower()
                store_hours = self.data.get("store_hours", {})
                is_closed = store_hours.get(day_name) is None

                # Check for store modifications
                store_modifications = self.data.get("store_modifications", {})
                modification = store_modifications.get(day_str)
                has_modification = modification is not None
                month_key = f"{self.current_year}-{self.current_month:02d}"
                day_shifts = self.data.get("schedule", {}).get(month_key, {}).get(day_str, [])
                has_conflicted_shift = self.has_active_schedule_conflict(day_str)

                # Set background color based on store status
                if has_modification:
                    if modification["type"] == "closure":
                        bg_color = "#FFE6E6"  # Light red for closure days
                        is_closed = True
                    else:  # modified_hours
                        bg_color = "#FFB74D"  # Saturated orange for modified hours
                elif has_conflicted_shift:
                    bg_color = "#FFB74D"  # Saturated orange for confirmed scheduling conflicts
                elif is_closed:
                    bg_color = "#F0F0F0"  # Light grey for regular closed days
                else:
                    bg_color = "white"  # White for open days

                cell_frame.config(bg=bg_color)

                # Header frame (day number)
                header_frame = tk.Frame(cell_frame, bg=bg_color)
                header_frame.grid(row=0, column=0, sticky="ew")
                # Use pre-calculated day font
                day_label = tk.Label(header_frame, text=str(day), anchor="nw", font=day_font, bg=bg_color)
                day_label.pack(side="left", padx=1, pady=1)  # Minimal padding for tiny day numbers

                # Track day labels for font updates
                self.day_labels.append(day_label)

                # Content frame (shifts or modification info)
                content_frame = tk.Frame(cell_frame, bg=bg_color)
                content_frame.grid(row=1, column=0, sticky="nsew", padx=2, pady=2)

                # Display store modification information if present
                if has_modification:
                    if modification["type"] == "closure":
                        # Store closure - display normally as it replaces shifts
                        mod_frame = tk.Frame(content_frame, bg=bg_color)
                        mod_frame.pack(fill="x", pady=2)

                        closure_label = tk.Label(mod_frame,
                                               text="🔒 CLOSED",
                                               font=("Segoe UI", max(shift_font_size - 1, 8), "bold"),
                                               bg=bg_color,
                                               fg="#CC0000",
                                               anchor="center")
                        closure_label.pack(fill="x")

                        # Show reason (truncated if too long)
                        reason = modification.get("reason", "")
                        if len(reason) > 20:
                            reason = reason[:17] + "..."

                        reason_label = tk.Label(mod_frame,
                                              text=reason,
                                              font=("Segoe UI", max(shift_font_size - 2, 7)),
                                              bg=bg_color,
                                              fg="#666666",
                                              anchor="center")
                        reason_label.pack(fill="x")

                        # Track for font updates
                        self.schedule_labels.append((closure_label, 'modification'))
                        self.schedule_labels.append((reason_label, 'modification_reason'))

                        # No shifts displayed for closure days
                        shifts = []
                    else:
                        # Modified hours - create background overlay that doesn't affect layout
                        # Create a background label that will be positioned behind shifts
                        bg_mod_frame = tk.Frame(content_frame, bg=bg_color)
                        bg_mod_frame.place(x=0, y=0, relwidth=1.0, relheight=1.0)  # Cover entire content area

                        # Semi-transparent background for modification info
                        mod_text = f"⏰ {modification['opening_time']} - {modification['closing_time']}"
                        reason = modification.get("reason", "")
                        if len(reason) > 12:
                            reason = reason[:9] + "..."
                        if reason:
                            mod_text += f"\n{reason}"

                        bg_label = tk.Label(bg_mod_frame,
                                          text=mod_text,
                                          font=("Segoe UI", max(shift_font_size - 2, 7)),
                                          bg=bg_color,
                                          fg="#FFB366",  # Light orange color for transparency effect
                                          anchor="center",
                                          justify="center")
                        bg_label.place(relx=0.5, rely=0.5, anchor="center")  # Center in background

                        # Track for font updates
                        self.schedule_labels.append((bg_label, 'modification_bg'))

                        # Get shifts for display (they will appear over the background)
                        month_key = f"{self.current_year}-{self.current_month:02d}"
                        shifts = self.data.get("schedule", {}).get(month_key, {}).get(day_str, [])
                else:
                    # Get shifts for normal days
                    month_key = f"{self.current_year}-{self.current_month:02d}"
                    shifts = self.data.get("schedule", {}).get(month_key, {}).get(day_str, [])

                # Add shifts with dynamic font sizing and display limit
                num_shifts = len(shifts)
                max_display_shifts = 24  # Show up to 24 shifts in 2 columns (12 rows x 2)

                # Determine shift background based on modification status
                has_bg_modification = has_modification and modification["type"] == "modified_hours"
                shift_bg = bg_color if not has_bg_modification else bg_color  # Keep same bg but use transparency effect

                if num_shifts > 0:
                    # Sort shifts by start time for better organization (earliest first)
                    sorted_shifts = self.sort_shifts_by_start_time(shifts)

                    # Use larger, more readable fonts for shifts - increased further for 2-column layout
                    if num_shifts <= 4:
                        # Large readable font for low density
                        cell_shift_font = ("Segoe UI", 13)  # Was 11, now 13 (+2)
                    elif num_shifts <= 8:
                        # Medium-large readable font for medium density
                        cell_shift_font = ("Segoe UI", 12)  # Was 10, now 12 (+2)
                    else:
                        # Still very readable font for high density
                        cell_shift_font = ("Segoe UI", 11)  # Was 9, now 11 (+2)

                    # Display up to max_display_shifts in 2 columns
                    shifts_to_show = sorted_shifts[:max_display_shifts]

                    # Create shifts in pairs for 2-column layout
                    for i in range(0, len(shifts_to_show), 2):
                        row_frame = tk.Frame(content_frame, bg=bg_color)
                        row_frame.pack(fill="x", pady=0)

                        # Configure 2 equal columns
                        row_frame.grid_columnconfigure(0, weight=1)
                        row_frame.grid_columnconfigure(1, weight=1)

                        # Left column shift
                        left_shift = shifts_to_show[i]
                        left_name = left_shift['employee']
                        if len(left_name) > 12:  # Shorter for 2-column layout
                            left_name = left_name[:9] + "..."
                        left_text = f"{left_name} ({format_time_simple(left_shift['start'])}-{format_time_simple(left_shift['end'])})"

                        # Get custom employee color
                        left_employee_color = self.get_employee_color(left_shift['employee'])

                        # Make text more prominent if there's background modification
                        if has_bg_modification:
                            # Use a semi-transparent background with white outline for better visibility
                            left_relief = "solid"
                            left_bd = 1
                            left_bg = "#FFFFFF"  # White background for better contrast
                            left_alpha_effect = True
                        else:
                            left_relief = "flat"
                            left_bd = 0
                            left_bg = shift_bg
                            left_alpha_effect = False

                        left_label = tk.Label(row_frame,
                                            text=left_text,
                                            font=cell_shift_font,
                                            anchor="w", bg=left_bg,
                                            fg=left_employee_color,  # Use custom color
                                            justify="left",
                                            relief=left_relief,
                                            bd=left_bd)
                        left_label._custom_font_size = True
                        left_label._dynamic_font = cell_shift_font
                        left_label.grid(row=0, column=0, sticky="w", padx=(0, 2))
                        self.schedule_labels.append((left_label, 'shift'))

                        # Right column shift (if exists)
                        if i + 1 < len(shifts_to_show):
                            right_shift = shifts_to_show[i + 1]
                            right_name = right_shift['employee']
                            if len(right_name) > 12:  # Shorter for 2-column layout
                                right_name = right_name[:9] + "..."
                            right_text = f"{right_name} ({format_time_simple(right_shift['start'])}-{format_time_simple(right_shift['end'])})"

                            # Get custom employee color
                            right_employee_color = self.get_employee_color(right_shift['employee'])

                            # Make text more prominent if there's background modification
                            if has_bg_modification:
                                # Use a semi-transparent background with white outline for better visibility
                                right_relief = "solid"
                                right_bd = 1
                                right_bg = "#FFFFFF"  # White background for better contrast
                            else:
                                right_relief = "flat"
                                right_bd = 0
                                right_bg = shift_bg

                            right_label = tk.Label(row_frame,
                                                 text=right_text,
                                                 font=cell_shift_font,
                                                 anchor="w", bg=right_bg,
                                                 fg=right_employee_color,  # Use custom color
                                                 justify="left",
                                                 relief=right_relief,
                                                 bd=right_bd)
                            right_label._custom_font_size = True
                            right_label._dynamic_font = cell_shift_font
                            right_label.grid(row=0, column=1, sticky="w", padx=(2, 0))
                            self.schedule_labels.append((right_label, 'shift'))

                    # If there are more shifts than we can display, show "+n more"
                    if num_shifts > max_display_shifts:
                        remaining_count = num_shifts - max_display_shifts

                        # Adjust background for "+n more" label based on modification status
                        if has_bg_modification:
                            more_bg = "#FFFFFF"
                            more_relief = "solid"
                            more_bd = 1
                        else:
                            more_bg = bg_color
                            more_relief = "flat"
                            more_bd = 0

                        more_frame = tk.Frame(content_frame, bg=bg_color)
                        more_frame.pack(fill="x", pady=1)  # Minimal spacing for "+n more"

                        # Create a more visually distinct "+n more" indicator
                        more_label = tk.Label(more_frame,
                                            text=f"    +{remaining_count} more shifts...",
                                            font=("Segoe UI", cell_shift_font[1], "italic"),
                                            anchor="w", bg=more_bg,
                                            fg="#888",
                                            relief=more_relief,
                                            bd=more_bd)
                        more_label.pack(fill="x", padx=0)  # No horizontal padding

                        # Add to schedule labels for font updates
                        self.schedule_labels.append((more_label, 'more'))

                # No longer need cell-wide bindings - icons handle their own actions

                # Set up the three action icons (edit, copy, delete)
                hover_mgr.setup_cell_click(day_str, shifts, self)

        self._month_view_dirty = False

    def draw_week_view(self):
        """Request a week-view refresh, animating only the visible schedule tab."""
        self._week_view_dirty = True

        if not hasattr(self, 'week_calendar_frame') or not self.week_calendar_frame.winfo_exists():
            return
        if self.notebook.select() != str(self.week_schedule_tab):
            return

        self._request_schedule_transition("week")

    def _render_week_view(self):
        """Render the week calendar beneath the transition overlay."""

        self.schedule_labels = []
        self.day_labels = []

        for w in self.week_calendar_frame.winfo_children():
            w.destroy()

        base_font_size = self.calculate_font_size()
        header_font = ("Segoe UI", base_font_size, "bold")
        day_font = ("Segoe UI", max(base_font_size - 3, 6), "bold")
        shift_font_size = max(int(base_font_size * 0.85), self.min_font_size)

        week_start = self.current_week_start
        week_end = week_start + timedelta(days=6)
        self.week_label.config(
            text=f"{week_start.strftime('%b %d')} - {week_end.strftime('%b %d, %Y')}",
            font=("Segoe UI", base_font_size + 4, "bold")
        )

        for i in range(7):
            self.week_calendar_frame.grid_columnconfigure(i, weight=1, minsize=140)
        self.week_calendar_frame.grid_rowconfigure(0, weight=0, minsize=35)
        self.week_calendar_frame.grid_rowconfigure(1, weight=1, minsize=560)

        def close_all_menus(event=None):
            if hasattr(self, '_temp_cell_menu_class') and self._temp_cell_menu_class.active_manager:
                self._temp_cell_menu_class.active_manager.hide_menu()

        self.week_calendar_frame.bind("<Button-1>", close_all_menus)

        weekday_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"] if self.get_setting('start_week_on_monday', True) else ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]

        for c, day_name in enumerate(weekday_names):
            header_frame = tk.Frame(self.week_calendar_frame, bg=self.colors['primary'], relief='flat', bd=0)
            header_frame.grid(row=0, column=c, padx=1, pady=1, sticky="nsew")
            lbl = tk.Label(header_frame, text=day_name, font=header_font, bg=self.colors['primary'], fg='white', pady=8)
            lbl.pack(fill="both", expand=True)

        for c in range(7):
            day_dt = week_start + timedelta(days=c)
            day_str = day_dt.strftime(DATE_FMT)
            day_of_week = day_dt.strftime('%A').lower()
            cell_bg = self.colors['surface_alt'] if day_of_week in ('saturday', 'sunday') else self.colors['surface']

            cell_frame = tk.Frame(self.week_calendar_frame, bg=cell_bg, relief='flat', bd=1, highlightbackground=self.colors['border'], highlightthickness=1)
            cell_frame.grid(row=1, column=c, padx=1, pady=1, sticky="nsew")
            cell_frame.grid_columnconfigure(0, weight=1)
            cell_frame.grid_rowconfigure(0, weight=0, minsize=28)
            cell_frame.grid_rowconfigure(1, weight=1)
            cell_frame.grid_rowconfigure(2, weight=0, minsize=18)

            store_hours = self.data.get("store_hours", {})
            is_closed = store_hours.get(day_of_week) is None
            store_modifications = self.data.get("store_modifications", {})
            modification = store_modifications.get(day_str)
            has_modification = modification is not None
            month_key = f"{day_dt.year}-{day_dt.month:02d}"
            shifts = self.data.get("schedule", {}).get(month_key, {}).get(day_str, [])
            has_conflicted_shift = self.has_active_schedule_conflict(day_str)

            if has_modification:
                if modification["type"] == "closure":
                    bg_color = "#FFE6E6"
                    is_closed = True
                else:
                    bg_color = "#FFB74D"
            elif has_conflicted_shift:
                bg_color = "#FFB74D"
            elif is_closed:
                bg_color = "#F0F0F0"
            else:
                bg_color = "white"

            cell_frame.config(bg=bg_color)

            header_frame = tk.Frame(cell_frame, bg=bg_color)
            header_frame.grid(row=0, column=0, sticky="ew")
            day_label = tk.Label(header_frame, text=f"{day_dt.strftime('%a')} {day_dt.day}", anchor="nw", font=day_font, bg=bg_color)
            day_label.pack(side="left", padx=1, pady=1)
            self.day_labels.append(day_label)

            content_frame = tk.Frame(cell_frame, bg=bg_color)
            content_frame.grid(row=1, column=0, sticky="nsew", padx=2, pady=2)

            if has_modification:
                if modification["type"] == "closure":
                    mod_frame = tk.Frame(content_frame, bg=bg_color)
                    mod_frame.pack(fill="x", pady=2)
                    closure_label = tk.Label(mod_frame, text="🔒 CLOSED", font=("Segoe UI", max(shift_font_size - 1, 8), "bold"), bg=bg_color, fg="#CC0000", anchor="center")
                    closure_label.pack(fill="x")
                    reason = modification.get("reason", "")
                    if len(reason) > 18:
                        reason = reason[:15] + "..."
                    reason_label = tk.Label(mod_frame, text=reason, font=("Segoe UI", max(shift_font_size - 2, 7)), bg=bg_color, fg="#666666", anchor="center")
                    reason_label.pack(fill="x")
                    self.schedule_labels.append((closure_label, 'modification'))
                    self.schedule_labels.append((reason_label, 'modification_reason'))
                    shifts = []
                else:
                    mod_text = f"⏰ {modification['opening_time']} - {modification['closing_time']}"
                    reason = modification.get("reason", "")
                    if len(reason) > 12:
                        reason = reason[:9] + "..."
                    if reason:
                        mod_text += f"\n{reason}"
                    bg_label = tk.Label(content_frame, text=mod_text, font=("Segoe UI", max(shift_font_size - 2, 7)), bg=bg_color, fg="#FFB366", anchor="center", justify="center")
                    bg_label.pack(fill="both", expand=True)
                    self.schedule_labels.append((bg_label, 'modification_bg'))

            if shifts:
                sorted_shifts = self.sort_shifts_by_start_time(shifts)
                for idx, shift in enumerate(sorted_shifts[:8]):
                    employee_name = shift['employee']
                    label_text = f"{employee_name} ({format_time_simple(shift['start'])}-{format_time_simple(shift['end'])})"
                    if len(label_text) > 26:
                        label_text = label_text[:23] + "..."

                    employee_color = self.get_employee_color(shift['employee'])
                    shift_label = tk.Label(content_frame, text=label_text, font=("Segoe UI", shift_font_size), anchor="w", bg=bg_color, fg=employee_color, justify="left")
                    shift_label.pack(fill="x", pady=1)
                    shift_label._custom_font_size = True
                    shift_label._dynamic_font = ("Segoe UI", shift_font_size)
                    self.schedule_labels.append((shift_label, 'shift'))

                if len(sorted_shifts) > 8:
                    more_label = tk.Label(content_frame, text=f"+{len(sorted_shifts) - 8} more shifts...", font=("Segoe UI", shift_font_size, "italic"), anchor="w", bg=bg_color, fg="#888888")
                    more_label.pack(fill="x", pady=1)
                    self.schedule_labels.append((more_label, 'more'))

            if hasattr(self, '_temp_cell_menu_class'):
                hover_mgr = self._temp_cell_menu_class(cell_frame)
                cell_frame._hover_mgr = hover_mgr
                hover_mgr.setup_cell_click(day_str, shifts, self)

        self._week_view_dirty = False

    def copy_day_shifts(self, day_str, shifts):
        """Copy shifts to clipboard for later pasting"""
        try:
            # Store shifts in a temporary clipboard
            self.copied_shifts = {
                'source_day': day_str,
                'shifts': shifts.copy()
            }

            day_date = datetime.strptime(day_str, "%Y-%m-%d").strftime("%A, %B %d, %Y")
            messagebox.showinfo("Shifts Copied",
                              f"Copied {len(shifts)} shift(s) from {day_date}.\n\n"
                              f"Use the paste button on any day to add these shifts.")

        except Exception as e:
            messagebox.showerror("Copy Error", f"Failed to copy shifts: {str(e)}")

    def paste_day_shifts(self, target_day_str):
        """Paste copied shifts to the target day with conflict detection"""
        try:
            # Check if we have copied shifts
            if not hasattr(self, 'copied_shifts'):
                messagebox.showwarning("No Shifts Copied", "No shifts available to paste.")
                return

            if not self.copied_shifts:
                messagebox.showwarning("No Shifts Copied", "No shifts available to paste.")
                return

            source_day = self.copied_shifts['source_day']
            shifts_to_paste = self.copied_shifts['shifts']

            # Parse dates
            target_dt = datetime.strptime(target_day_str, DATE_FMT).date()
            source_dt = datetime.strptime(source_day, DATE_FMT).date()

            # Check for conflicts before pasting
            conflicting_shifts = []
            non_conflicting_shifts = []

            for shift in shifts_to_paste:
                # DEBUG: Individual shift checking
                # print(f"   🔍 Checking shift: {shift.get('employee', 'Unknown')} - {shift.get('start', '?')} to {shift.get('end', '?')}")

                # Use the existing validation method to check for conflicts
                is_valid, conflicts = self.validate_shift_scheduling(
                    shift["employee"], target_day_str,
                    shift["start"], shift["end"], show_dialog=False)

                if not is_valid and conflicts:
                    # DEBUG: Conflicts found
                    # print(f"   ❌ Conflicts found: {conflicts}")
                    conflicting_shifts.append({
                        'shift': shift,
                        'conflicts': conflicts
                    })
                else:
                    # DEBUG: No conflicts
                    # print(f"   ✅ No conflicts found")
                    non_conflicting_shifts.append(shift)

            confirmed_conflict = False

            # If there are conflicts, show conflict resolution dialog
            if conflicting_shifts:
                # DEBUG: Conflict resolution
                # print(f"⚠️  Found {len(conflicting_shifts)} conflicting shifts")
                user_choice = self.show_paste_conflict_dialog(
                    target_day_str, conflicting_shifts, non_conflicting_shifts)

                if user_choice == "cancel":
                    # DEBUG: User cancelled
                    # print(f"❌ User cancelled paste operation")
                    return
                elif user_choice == "non_conflicting":
                    shifts_to_paste = non_conflicting_shifts
                    # DEBUG: Paste only non-conflicting
                    # print(f"📝 Pasting only {len(shifts_to_paste)} non-conflicting shifts")
                elif user_choice == "all":
                    # Keep all shifts (conflicting + non-conflicting)
                    # DEBUG: Paste all including conflicts
                    # print(f"⚠️  User chose to paste all shifts including conflicts")
                    confirmed_conflict = True
            else:
                # DEBUG: No conflicts found
                # print(f"✅ No conflicts found, proceeding with all shifts")
                pass

            # If no shifts to paste after conflict resolution, exit
            if not shifts_to_paste:
                # DEBUG: No shifts after resolution
                # print(f"❌ No shifts to paste after conflict resolution")
                messagebox.showinfo("No Shifts Pasted", "No shifts were pasted.")
                return

            # Get month key for target
            month_key = f"{target_dt.year}-{target_dt.month:02d}"
            # DEBUG: Target month
            # print(f"📆 Target month key: {month_key}")

            # Ensure schedule structure exists
            if "schedule" not in self.data:
                # DEBUG: Creating schedule structure
                # print(f"🏗️  Creating 'schedule' structure in data")
                self.data["schedule"] = {}
            if month_key not in self.data["schedule"]:
                # DEBUG: Creating month
                # print(f"🏗️  Creating month '{month_key}' in schedule")
                self.data["schedule"][month_key] = {}
            if target_day_str not in self.data["schedule"][month_key]:
                # DEBUG: Creating day
                # print(f"🏗️  Creating day '{target_day_str}' in month")
                self.data["schedule"][month_key][target_day_str] = []

            # Show existing shifts before pasting
            existing_shifts = self.data["schedule"][month_key][target_day_str]
            # DEBUG: Existing shifts
            # print(f"📋 Existing shifts on target day: {len(existing_shifts)}")
            # for i, shift in enumerate(existing_shifts):
            #     print(f"   Existing Shift {i+1}: {shift.get('employee', 'Unknown')} - {shift.get('start', '?')} to {shift.get('end', '?')}")

            # Do not carry conflict state from the copied source date.
            conflicting_shift_ids = {
                id(conflict_info["shift"])
                for conflict_info in conflicting_shifts
            }
            shifts_to_add = []
            for shift in shifts_to_paste:
                pasted_shift = dict(shift)
                pasted_shift.pop("schedule_conflict", None)
                if confirmed_conflict and id(shift) in conflicting_shift_ids:
                    pasted_shift["schedule_conflict"] = True
                shifts_to_add.append(pasted_shift)

            self.data["schedule"][month_key][target_day_str].extend(shifts_to_add)

            # Save data and refresh calendar
            save_data(self.data)
            self.draw_calendar()

            # Show success message
            target_date = target_dt.strftime("%A, %B %d, %Y")
            source_date = source_dt.strftime("%A, %B %d, %Y")

            if len(conflicting_shifts) > 0:
                skipped_count = len(self.copied_shifts['shifts']) - len(shifts_to_paste)
                success_msg = f"Successfully pasted {len(shifts_to_paste)} shift(s) from {source_date} to {target_date}."
                if skipped_count > 0:
                    success_msg += f"\n\n⚠️ {skipped_count} conflicting shift(s) were skipped."
                messagebox.showinfo("Shifts Pasted", success_msg)
            else:
                messagebox.showinfo("Shifts Pasted",
                                  f"Successfully pasted {len(shifts_to_paste)} shift(s) from {source_date} to {target_date}.")

        except Exception as e:
            messagebox.showerror("Paste Error", f"Failed to paste shifts: {str(e)}")

    def show_paste_conflict_dialog(self, target_day_str, conflicting_shifts, non_conflicting_shifts):
        """Show dialog for resolving paste conflicts"""

        # Create the dialog window
        dialog = tk.Toplevel(self.root)
        dialog.title("Shift Conflicts Detected")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        # Center the dialog
        self.center_dialog(dialog, 650, 500)

        # Result variable to store user choice
        result = tk.StringVar(value="cancel")

        # Header frame
        header_frame = tk.Frame(dialog, bg="#FF8C42", height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        header_container = tk.Frame(header_frame, bg="#FF8C42")
        header_container.pack(expand=True, fill="both")

        tk.Label(header_container, text="⚠️ Scheduling Conflicts Detected",
                font=("Segoe UI", 16, "bold"),
                bg="#FF8C42", fg="white").pack(expand=True)

        # Main content frame
        content_frame = tk.Frame(dialog, padx=20, pady=20)
        content_frame.pack(fill="both", expand=True)

        # Target day info
        target_date = datetime.strptime(target_day_str, DATE_FMT).strftime("%A, %B %d, %Y")
        info_text = f"Conflicts found when pasting shifts to {target_date}:"
        tk.Label(content_frame, text=info_text, font=("Segoe UI", 12, "bold"),
                wraplength=600).pack(pady=(0, 15))

        # Scrollable frame for conflicts
        canvas = tk.Canvas(content_frame, height=200)
        scrollbar = tk.Scrollbar(content_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Add conflicts to scrollable frame
        for i, conflict_info in enumerate(conflicting_shifts):
            shift = conflict_info['shift']
            conflicts = conflict_info['conflicts']

            # Shift info frame
            shift_frame = tk.Frame(scrollable_frame, relief="solid", bd=1, padx=10, pady=8)
            shift_frame.pack(fill="x", pady=(0, 10))

            # Shift header
            shift_header = f"❌ {shift['employee']} ({shift['start']} - {shift['end']})"
            tk.Label(shift_frame, text=shift_header, font=("Segoe UI", 11, "bold"),
                    fg="#D32F2F", anchor="w").pack(fill="x")

            # Conflict details
            for conflict in conflicts:
                conflict_text = f"   • {conflict}"
                tk.Label(shift_frame, text=conflict_text, font=("Segoe UI", 10),
                        fg="#666666", anchor="w", wraplength=550).pack(fill="x", padx=(10, 0))

        canvas.pack(side="left", fill="both", expand=True, pady=(0, 20))
        scrollbar.pack(side="right", fill="y", pady=(0, 20))

        # Summary info
        summary_frame = tk.Frame(content_frame)
        summary_frame.pack(fill="x", pady=(10, 20))

        total_shifts = len(conflicting_shifts) + len(non_conflicting_shifts)
        summary_text = (f"{len(conflicting_shifts)} conflicting shifts, ")
        tk.Label(summary_frame, text=summary_text, font=("Segoe UI", 10),
                fg="#666666", wraplength=600).pack()

        # Options frame
        options_frame = tk.Frame(content_frame)
        options_frame.pack(fill="x", pady=(10, 0))

        tk.Label(options_frame, text="Choose an option:",
                font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 10))

        # Radio button options
        options = [
            ("cancel", "❌ Cancel paste", "#FF5722"),
            ("non_conflicting", f"✅ Exclude", "#4CAF50"),
            ("all", f"⚠️ Paste all", "#FF9800")
        ]

        for value, text, color in options:
            if value == "non_conflicting" and len(non_conflicting_shifts) == 0:
                # Disable option if no non-conflicting shifts
                rb = tk.Radiobutton(options_frame, text=text, variable=result, value=value,
                                  font=("Segoe UI", 11), fg="#CCCCCC", state="disabled")
            else:
                rb = tk.Radiobutton(options_frame, text=text, variable=result, value=value,
                                  font=("Segoe UI", 11), fg=color)
            rb.pack(anchor="w", pady=2)

        # Button frame
        button_frame = tk.Frame(content_frame)
        button_frame.pack(fill="x", pady=(20, 0))

        def on_confirm():
            dialog.destroy()

        def on_cancel():
            result.set("cancel")
            dialog.destroy()

        # Buttons
        tk.Button(button_frame, text="Cancel", command=on_cancel,
                 font=("Segoe UI", 10), width=12).pack(side="right", padx=(10, 0))

        tk.Button(button_frame, text="Confirm", command=on_confirm,
                 font=("Segoe UI", 10, "bold"), width=12,
                 bg="#2196F3", fg="white").pack(side="right")

        # Wait for dialog to close
        dialog.wait_window()

        return result.get()

    def delete_day_shifts(self, day_str):
        """Delete all shifts for a specific day"""
        try:
            # Parse date to get month info
            day_dt = datetime.strptime(day_str, DATE_FMT).date()
            month_key = f"{day_dt.year}-{day_dt.month:02d}"

            # Remove shifts from data
            if "schedule" in self.data and month_key in self.data["schedule"]:
                if day_str in self.data["schedule"][month_key]:
                    deleted_count = len(self.data["schedule"][month_key][day_str])
                    del self.data["schedule"][month_key][day_str]

                    # Save data and refresh calendar
                    save_data(self.data)
                    self.draw_calendar()

                    messagebox.showinfo("Shifts Deleted",
                                      f"Successfully deleted {deleted_count} shift(s) from {day_str}.")
                else:
                    messagebox.showinfo("No Shifts", "No shifts found to delete for this day.")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete shifts: {str(e)}")

    def generate_month_pdf(self):
        month_key = f"{self.current_year}-{self.current_month:02d}"
        month_schedule = self.data.get("schedule", {}).get(month_key, {})
        default_name = f"Schedule_{month_key}.pdf"

        # Ask user where to save the file
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            initialfile=default_name,
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
            title="Save Schedule PDF As"
        )

        if not file_path:  # User cancelled
            return

        c = canvas.Canvas(file_path, pagesize=letter)
        width, height = letter

        # Page header
        c.setFont("Helvetica-Bold", 18)
        c.drawCentredString(width/2, height - 36, f"Work Schedule - {datetime(self.current_year, self.current_month, 1).strftime('%B %Y')}")

        # Calendar grid layout
        margin_x = 36
        margin_y = 60
        grid_width = width - 2 * margin_x
        grid_height = height - margin_y - 100
        cols = 7
        rows = 6  # max weeks in month
        cell_w = grid_width / cols
        cell_h = grid_height / rows

        # Weekday header labels
        c.setFont("Helvetica-Bold", 10)
        weekdays = ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"]
        for i, wd in enumerate(weekdays):
            x = margin_x + i * cell_w + 4
            y = height - 72
            c.drawString(x, y, wd)

        # Draw cells and fill days - Set calendar to start on Sunday
        cal_obj = calendar.Calendar(firstweekday=6)
        first_week = cal_obj.monthdayscalendar(self.current_year, self.current_month)
        # ensure 6 rows
        while len(first_week) < rows:
            first_week.append([0]*7)

        c.setFont("Helvetica", 9)
        for r, week in enumerate(first_week):
            for cidx, day in enumerate(week):
                x0 = margin_x + cidx * cell_w
                y0 = height - 90 - r * cell_h

                # Determine cell fill color based on day status
                if day == 0:
                    # Empty cell (no date) - dark grey
                    c.setFillColorRGB(0.827, 0.827, 0.827)  # #D3D3D3
                    c.rect(x0, y0 - cell_h, cell_w, cell_h, stroke=1, fill=1)
                    c.setFillColorRGB(0, 0, 0)  # Reset to black for text
                    continue

                # Check if store is closed on this day and for modifications
                day_dt = date(self.current_year, self.current_month, day)
                day_str = day_dt.strftime(DATE_FMT)
                day_name = day_dt.strftime("%A").lower()
                store_hours = self.data.get("store_hours", {})
                is_closed = store_hours.get(day_name) is None

                # Check for store modifications
                store_modifications = self.data.get("store_modifications", {})
                modification = store_modifications.get(day_str)
                month_key = f"{self.current_year}-{self.current_month:02d}"
                day_shifts = self.data.get("schedule", {}).get(month_key, {}).get(day_str, [])
                has_conflicted_shift = self.has_active_schedule_conflict(day_str)

                if modification:
                    if modification["type"] == "closure":
                        # Store closure - light red
                        c.setFillColorRGB(1.0, 0.9, 0.9)  # #FFE6E6
                        c.rect(x0, y0 - cell_h, cell_w, cell_h, stroke=1, fill=1)
                        c.setFillColorRGB(0, 0, 0)  # Reset to black for text
                        is_closed = True
                    else:  # modified_hours
                        # Modified hours - light orange
                        c.setFillColorRGB(1.0, 0.7176, 0.302)  # #FFB74D
                        c.rect(x0, y0 - cell_h, cell_w, cell_h, stroke=1, fill=1)
                        c.setFillColorRGB(0, 0, 0)  # Reset to black for text
                elif has_conflicted_shift:
                    c.setFillColorRGB(1.0, 0.7176, 0.302)  # #FFB74D
                    c.rect(x0, y0 - cell_h, cell_w, cell_h, stroke=1, fill=1)
                    c.setFillColorRGB(0, 0, 0)
                elif is_closed:
                    # Regular closed day - light grey
                    c.setFillColorRGB(0.941, 0.941, 0.941)  # #F0F0F0
                    c.rect(x0, y0 - cell_h, cell_w, cell_h, stroke=1, fill=1)
                    c.setFillColorRGB(0, 0, 0)  # Reset to black for text
                else:
                    # Open day - white (no fill, just border)
                    c.rect(x0, y0 - cell_h, cell_w, cell_h, stroke=1, fill=0)

                # day number
                c.setFont("Helvetica-Bold", 10)
                c.drawString(x0 + 4, y0 - 14, str(day))

                # Display store modification information if present
                y_offset = 28  # Starting position for modification/shift text
                if modification:
                    if modification["type"] == "closure":
                        # Show closure information
                        c.setFont("Helvetica-Bold", 8)
                        c.setFillColorRGB(0.8, 0, 0)  # Red text
                        c.drawString(x0 + 4, y0 - y_offset, "CLOSED")
                        y_offset += 12

                        # Show closure reason (truncated if needed)
                        c.setFont("Helvetica", 7)
                        c.setFillColorRGB(0.4, 0.4, 0.4)  # Grey text
                        reason = modification.get("reason", "")
                        max_width = cell_w - 8
                        if c.stringWidth(reason, "Helvetica", 7) > max_width:
                            # Simple truncation for PDF
                            char_width = c.stringWidth("A", "Helvetica", 7)
                            max_chars = int(max_width / char_width) - 3
                            reason = reason[:max_chars] + "..."
                        c.drawString(x0 + 4, y0 - y_offset, reason)
                        y_offset += 12
                        c.setFillColorRGB(0, 0, 0)  # Reset to black

                        # Skip shift display for closures
                        continue
                    else:  # modified_hours
                        # Show modified hours
                        c.setFont("Helvetica-Bold", 7)
                        c.setFillColorRGB(1.0, 0.55, 0)  # Orange text
                        hours_text = f"{modification['opening_time']} - {modification['closing_time']}"
                        c.drawString(x0 + 4, y0 - y_offset, hours_text)
                        y_offset += 10

                        # Show reason (truncated if needed)
                        c.setFont("Helvetica", 6)
                        c.setFillColorRGB(0.4, 0.4, 0.4)  # Grey text
                        reason = modification.get("reason", "")
                        max_width = cell_w - 8
                        if c.stringWidth(reason, "Helvetica", 6) > max_width:
                            char_width = c.stringWidth("A", "Helvetica", 6)
                            max_chars = int(max_width / char_width) - 3
                            reason = reason[:max_chars] + "..."
                        c.drawString(x0 + 4, y0 - y_offset, reason)
                        y_offset += 10
                        c.setFillColorRGB(0, 0, 0)  # Reset to black

                # shifts
                shifts = month_schedule.get(day_str, [])
                # Sort shifts by start time (earliest first)
                shifts = self.sort_shifts_by_start_time(shifts)
                if shifts:
                    # list shifts with wrapping and auto-adjust font size per cell
                    # padding inside cell
                    padding_x = 6
                    max_text_w = cell_w - (padding_x + 4)
                    font_name = "Helvetica"

                    # Starting and minimum font sizes
                    max_font = 8.0
                    min_font = 6.0

                    # initial y position below the day number and any modification text
                    y_start = y0 - y_offset if 'y_offset' in locals() else y0 - 28
                    bottom_limit = y0 - cell_h + 6

                    # Helper: wrap text into lines for a given font size
                    def wrap_text_to_width(text, font, size, max_width):
                        words = text.split()
                        lines = []
                        current = ""
                        for w in words:
                            test = (current + " " + w).strip() if current else w
                            width = c.stringWidth(test, font, size)
                            if width <= max_width:
                                current = test
                            else:
                                if current:
                                    lines.append(current)
                                # if single word is too long, break it into chunks
                                if c.stringWidth(w, font, size) > max_width:
                                    chunk = ""
                                    for ch in w:
                                        if c.stringWidth(chunk + ch, font, size) <= max_width:
                                            chunk += ch
                                        else:
                                            if chunk:
                                                lines.append(chunk)
                                            chunk = ch
                                    if chunk:
                                        current = chunk
                                    else:
                                        current = ""
                                else:
                                    current = w
                        if current:
                            lines.append(current)
                        return lines

                    # Build shift entries as (name, times) so we can render name then indented times
                    shift_entries = []
                    for s in shifts:
                        emp_display = s.get('employee', '')
                        # try to find matching employee record
                        matched = self.find_employee_by_display(emp_display)
                        if matched:
                            name_text = matched.get('firstName') or matched.get('name') or emp_display
                        else:
                            # fallback: use the first token (first name) of stored employee string
                            name_text = emp_display.split()[0] if emp_display else ""
                        start_time = format_time_simple(s.get('start', ''))
                        end_time = format_time_simple(s.get('end', ''))
                        times_text = f"{start_time}-{end_time}"
                        shift_entries.append((name_text, times_text))

                    # Try font sizes to fit all lines (combine name and times on one line)
                    chosen_font = None
                    chosen_lines_per_entry = None
                    chosen_line_height = None

                    for candidate in [max_font, max_font - 0.5, min_font]:
                        line_height = candidate * 1.2
                        all_lines_count = 0
                        lines_per_entry = []
                        for name_text, times_text in shift_entries:
                            # Combine name and times on one line
                            full_text = f"{name_text} {times_text}"
                            # Wrap the combined text
                            wrapped_lines = wrap_text_to_width(full_text, font_name, candidate, max_text_w)
                            lines_per_entry.append(wrapped_lines)
                            all_lines_count += len(wrapped_lines)
                        total_height = all_lines_count * line_height
                        available_height = y_start - bottom_limit
                        if total_height <= available_height:
                            chosen_font = candidate
                            chosen_lines_per_entry = lines_per_entry
                            chosen_line_height = line_height
                            break

                    # If none fit exactly, fallback to min font and compute lines (may overflow)
                    if not chosen_lines_per_entry:
                        candidate = min_font
                        chosen_font = candidate
                        chosen_line_height = candidate * 1.2
                        lines_per_entry = []
                        all_lines_count = 0
                        for name_text, times_text in shift_entries:
                            full_text = f"{name_text} {times_text}"
                            wrapped_lines = wrap_text_to_width(full_text, font_name, candidate, max_text_w)
                            lines_per_entry.append(wrapped_lines)
                            all_lines_count += len(wrapped_lines)
                        chosen_lines_per_entry = lines_per_entry

                    # Render lines, truncating with '+N more' if needed
                    c.setFont(font_name, chosen_font)
                    y_text = y_start
                    max_lines_fit = int((y_start - bottom_limit) // chosen_line_height)
                    rendered_lines = 0
                    total_lines = sum(len(lines) for lines in chosen_lines_per_entry)

                    for lines in chosen_lines_per_entry:
                        for line in lines:
                            if rendered_lines >= max_lines_fit:
                                break
                            c.drawString(x0 + padding_x, y_text, line)
                            y_text -= chosen_line_height
                            rendered_lines += 1
                        if rendered_lines >= max_lines_fit:
                            break
                    if total_lines > rendered_lines:
                        remaining = total_lines - rendered_lines
                        more_text = f"+{remaining} more"
                        # place indicator on the next line if space, otherwise replace last
                        if rendered_lines < max_lines_fit:
                            c.drawString(x0 + padding_x, y_text, more_text)
                        else:
                            last_y = y_start - (rendered_lines - 1) * chosen_line_height
                            c.drawString(x0 + padding_x, last_y, more_text)

        c.save()
        messagebox.showinfo("PDF Saved", f"Schedule saved as PDF successfully.")
