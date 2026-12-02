"""Employee, shift, availability, and store-change workflows."""
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import messagebox, ttk
from tkcalendar import DateEntry

from scheduler_data import (
    DATE_FMT,
    TIME_FMT,
    generate_times,
    get_store_hours_for_date,
    save_data,
)

class EmployeeManagementMixin:
    def open_day_editor_dialog(self, day_str, shifts):
        """Open a day-specific shift editor dialog"""
        from datetime import datetime

        # Parse the day for display
        try:
            day_dt = datetime.strptime(day_str, DATE_FMT)
            day_name = day_dt.strftime("%A")
            formatted_date = day_dt.strftime("%B %d, %Y")
        except Exception:
            # Handle invalid date format gracefully
            day_name = "Unknown"
            formatted_date = day_str

        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Edit Schedule - {formatted_date}")
        dialog.resizable(True, True)
        dialog.transient(self.root)
        dialog.grab_set()

        self.center_dialog(dialog, 700, 1000)  # Made larger to ensure everything fits

        # Header with day info
        header_frame = tk.Frame(dialog, bg="#4A90E2", height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        header_content = tk.Frame(header_frame, bg="#4A90E2")
        header_content.pack(expand=True, fill="both", padx=20, pady=10)

        tk.Label(header_content, text=f"{day_name}",
                font=("Segoe UI", 18, "bold"),
                bg="#4A90E2", fg="white").pack(anchor="w")
        tk.Label(header_content, text=formatted_date,
                font=("Segoe UI", 11),
                bg="#4A90E2", fg="white").pack(anchor="w")

        # Main content frame
        content_frame = tk.Frame(dialog)
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Current shifts section
        shifts_frame = tk.LabelFrame(content_frame, text="Current Shifts", font=("Segoe UI", 10, "bold"))
        shifts_frame.pack(fill="both", expand=True, pady=(0, 15))

        # Scrollable frame for shifts
        canvas = tk.Canvas(shifts_frame, height=200)
        scrollbar = ttk.Scrollbar(shifts_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Add mouse wheel scrolling functionality
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")

        # Linux mouse wheel function
        def on_mousewheel_linux(event, direction):
            canvas.yview_scroll(direction, "units")

        # Bind mouse wheel events to canvas and scrollable frame
        canvas.bind("<MouseWheel>", on_mousewheel)
        scrollable_frame.bind("<MouseWheel>", on_mousewheel)

        # For Linux systems (wheel events)
        canvas.bind("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
        canvas.bind("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))
        scrollable_frame.bind("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
        scrollable_frame.bind("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")

        # Refresh shifts list function
        def refresh_shifts_list():
            # Clear existing widgets
            for widget in scrollable_frame.winfo_children():
                widget.destroy()

            # Get current shifts for this day
            month_key = f"{day_dt.year}-{day_dt.month:02d}"
            current_shifts = self.data.get("schedule", {}).get(month_key, {}).get(day_str, [])

            # Keep each shift's original list index so edit/delete actions
            # still target the correct stored entry even if the UI display is
            # sorted by start time for readability.
            display_rows = [
                (original_index, shift)
                for original_index, shift in enumerate(current_shifts)
            ]

            # Rebuild a clean sort key using the same logic as the shared helper.
            def get_display_order_key(shift):
                try:
                    dt = datetime.strptime(shift['start'], TIME_FMT)
                    return dt.hour * 60 + dt.minute
                except ValueError:
                    return 999999

            display_rows = sorted(
                display_rows,
                key=lambda row: get_display_order_key(row[1])
            )

            if not display_rows:
                no_shifts_label = tk.Label(scrollable_frame,
                                         text="No shifts scheduled for this day",
                                         font=("Segoe UI", 10),
                                         fg="gray")
                no_shifts_label.pack(pady=20)
                # Bind mouse wheel to no shifts label
                no_shifts_label.bind("<MouseWheel>", on_mousewheel)
                no_shifts_label.bind("<Button-4>", lambda e: on_mousewheel_linux(e, -1))
                no_shifts_label.bind("<Button-5>", lambda e: on_mousewheel_linux(e, 1))
                return

            # Create header row
            header_frame = tk.Frame(scrollable_frame, bg="#f0f0f0", padx=10, pady=5)
            header_frame.pack(fill="x", padx=5, pady=(5, 2))

            # Bind mouse wheel to header frame
            header_frame.bind("<MouseWheel>", on_mousewheel)
            header_frame.bind("<Button-4>", lambda e: on_mousewheel_linux(e, -1))
            header_frame.bind("<Button-5>", lambda e: on_mousewheel_linux(e, 1))

            # Configure grid columns for header
            header_frame.grid_columnconfigure(0, weight=2, minsize=150)  # Employee name column
            header_frame.grid_columnconfigure(1, weight=2, minsize=120)  # Time column
            header_frame.grid_columnconfigure(2, weight=1, minsize=120)  # Actions column

            tk.Label(header_frame, text="Employee", font=("Segoe UI", 10, "bold"),
                    bg="#f0f0f0").grid(row=0, column=0, sticky="w", padx=(5, 0))
            tk.Label(header_frame, text="Shift Hours", font=("Segoe UI", 10, "bold"),
                    bg="#f0f0f0").grid(row=0, column=1, sticky="w", padx=(5, 0))
            tk.Label(header_frame, text="Actions", font=("Segoe UI", 10, "bold"),
                    bg="#f0f0f0").grid(row=0, column=2, sticky="w", padx=(5, 0))

            # Bind mouse wheel to header labels
            for child in header_frame.winfo_children():
                child.bind("<MouseWheel>", on_mousewheel)
                child.bind("<Button-4>", lambda e: on_mousewheel_linux(e, -1))
                child.bind("<Button-5>", lambda e: on_mousewheel_linux(e, 1))

            # Display each shift in columns, but preserve the original list index
            # for the edit/delete callbacks.
            for original_index, shift in display_rows:
                shift_frame = tk.Frame(scrollable_frame, relief="solid", bd=1, padx=10, pady=6)
                shift_frame.pack(fill="x", padx=5, pady=1)

                # Bind mouse wheel to shift frame
                shift_frame.bind("<MouseWheel>", on_mousewheel)
                shift_frame.bind("<Button-4>", lambda e: on_mousewheel_linux(e, -1))
                shift_frame.bind("<Button-5>", lambda e: on_mousewheel_linux(e, 1))

                # Configure grid columns for shift row
                shift_frame.grid_columnconfigure(0, weight=2, minsize=150)  # Employee name column
                shift_frame.grid_columnconfigure(1, weight=2, minsize=120)  # Time column
                shift_frame.grid_columnconfigure(2, weight=1, minsize=120)  # Actions column

                # Employee name (column 0)
                emp_label = tk.Label(shift_frame,
                                   text=shift['employee'],
                                   font=("Segoe UI", 11, "bold"),
                                   anchor="w")
                emp_label.grid(row=0, column=0, sticky="w", padx=(5, 0))

                # Bind mouse wheel to employee label
                emp_label.bind("<MouseWheel>", on_mousewheel)
                emp_label.bind("<Button-4>", lambda e: on_mousewheel_linux(e, -1))
                emp_label.bind("<Button-5>", lambda e: on_mousewheel_linux(e, 1))

                # Time info (column 1)
                time_label = tk.Label(shift_frame,
                                    text=f"{shift['start']} - {shift['end']}",
                                    font=("Segoe UI", 10, "bold"),
                                    fg="#666",
                                    anchor="w")
                time_label.grid(row=0, column=1, sticky="w", padx=(5, 0))

                # Bind mouse wheel to time label
                time_label.bind("<MouseWheel>", on_mousewheel)
                time_label.bind("<Button-4>", lambda e: on_mousewheel_linux(e, -1))
                time_label.bind("<Button-5>", lambda e: on_mousewheel_linux(e, 1))

                # Action buttons frame (column 2)
                btn_frame = tk.Frame(shift_frame)
                btn_frame.grid(row=0, column=2, sticky="w", padx=(5, 0))

                # Bind mouse wheel to button frame
                btn_frame.bind("<MouseWheel>", on_mousewheel)
                btn_frame.bind("<Button-4>", lambda e: on_mousewheel_linux(e, -1))
                btn_frame.bind("<Button-5>", lambda e: on_mousewheel_linux(e, 1))

                # Edit button
                def edit_shift(shift_index=original_index):
                    self.edit_shift_dialog(dialog, day_str, shift_index, refresh_shifts_list)

                edit_btn = tk.Button(btn_frame, text="✎",
                                   command=edit_shift,
                                   bg="#FFA726", fg="white",
                                   font=("Segoe UI", 9),
                                   relief="flat", width=3, height=1)
                edit_btn.pack(side="left", padx=(0, 3))

                # Bind mouse wheel to edit button
                edit_btn.bind("<MouseWheel>", on_mousewheel)
                edit_btn.bind("<Button-4>", lambda e: on_mousewheel_linux(e, -1))
                edit_btn.bind("<Button-5>", lambda e: on_mousewheel_linux(e, 1))

                # Delete button
                def delete_shift(shift_index=original_index, employee_name=shift['employee']):
                    if messagebox.askyesno("Confirm Delete",
                                         f"Delete shift for {employee_name}?"):
                        month_key = f"{day_dt.year}-{day_dt.month:02d}"
                        self.data["schedule"][month_key][day_str].pop(shift_index)
                        if not self.data["schedule"][month_key][day_str]:
                            del self.data["schedule"][month_key][day_str]
                        save_data(self.data)
                        refresh_shifts_list()
                        self.draw_calendar()

                delete_btn = tk.Button(btn_frame, text="🗑",
                                     command=delete_shift,
                                     bg="#F44336", fg="white",
                                     font=("Segoe UI", 9),
                                     relief="flat", width=3, height=1)
                delete_btn.pack(side="left")

                # Bind mouse wheel to delete button
                delete_btn.bind("<MouseWheel>", on_mousewheel)
                delete_btn.bind("<Button-4>", lambda e: on_mousewheel_linux(e, -1))
                delete_btn.bind("<Button-5>", lambda e: on_mousewheel_linux(e, 1))

        # Add new shift section
        add_frame = tk.LabelFrame(content_frame, text="Add New Shift", font=("Segoe UI", 10, "bold"))
        add_frame.pack(fill="x", pady=(0, 15))

        add_content = tk.Frame(add_frame)
        add_content.pack(fill="x", padx=15, pady=15)  # Increased padding

        # Employee selection
        tk.Label(add_content, text="Employee:", font=("Segoe UI", 10, "bold")).grid(row=0, column=0, sticky="w", pady=8)
        emp_var = tk.StringVar()
        employee_names = [emp.get("name", emp.get("display_name", "Unknown")) for emp in self.data.get("employees", [])]
        # Sort employees alphabetically (case-insensitive)
        employee_names.sort(key=str.lower)
        emp_combo = ttk.Combobox(add_content, textvariable=emp_var, values=employee_names,
                               state="readonly", width=25, font=("Segoe UI", 10))
        emp_combo.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=8)

        # Load preset selection directly below employee
        tk.Label(add_content, text="Load Preset:", font=("Segoe UI", 10, "bold")).grid(row=1, column=0, sticky="w", pady=8)
        preset_var = tk.StringVar()
        shift_presets = self.data.get("settings", {}).get("shift_presets", [])
        preset_names = [preset.get("name", "") for preset in shift_presets if preset.get("name")]
        preset_load_combo = ttk.Combobox(add_content, textvariable=preset_var, values=preset_names,
                                         state="readonly", width=25, font=("Segoe UI", 10))
        preset_load_combo.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=8)

        # Time selection with better spacing
        tk.Label(add_content, text="Start Time:", font=("Segoe UI", 10, "bold")).grid(row=2, column=0, sticky="w", pady=8)
        start_var = tk.StringVar()

        # Get store hours for this specific date
        store_hours = get_store_hours_for_date(day_str, self.data.get("store_hours", {}),
                                              self.data.get("store_modifications", {}))
        if store_hours:
            start_times = generate_times(store_hours[0], store_hours[1])
            end_times = generate_times(store_hours[0], store_hours[1])
        else:
            # Store is closed, use minimal times or show message
            start_times = generate_times("6:00 AM", "11:00 PM")
            end_times = generate_times("6:00 AM", "11:59 PM")

        start_combo = ttk.Combobox(add_content, textvariable=start_var,
                                 values=start_times, width=15, font=("Segoe UI", 10))
        start_combo.grid(row=2, column=1, sticky="w", padx=(10, 0), pady=8)

        tk.Label(add_content, text="End Time:", font=("Segoe UI", 10, "bold")).grid(row=3, column=0, sticky="w", pady=8)
        end_var = tk.StringVar()
        end_combo = ttk.Combobox(add_content, textvariable=end_var,
                               values=end_times, width=15, font=("Segoe UI", 10))
        end_combo.grid(row=3, column=1, sticky="w", padx=(10, 0), pady=8)

        # Preset shift manager
        preset_frame = tk.Frame(add_content, bg=self.colors['surface'], relief='flat', bd=1, highlightbackground=self.colors['border'], highlightthickness=1)
        preset_frame.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        preset_frame.grid_columnconfigure(0, weight=1)

        preset_header = tk.Frame(preset_frame, bg=self.colors['surface'], padx=10, pady=8)
        preset_header.grid(row=0, column=0, sticky="ew")
        preset_header.grid_columnconfigure(0, weight=1)

        preset_content = tk.Frame(preset_frame, bg=self.colors['surface'])
        preset_content.grid(row=1, column=0, sticky="ew", padx=(0, 0), pady=(0, 10))
        preset_content.grid_columnconfigure(1, weight=1)

        preset_expanded = True

        def toggle_preset_content():
            nonlocal preset_expanded
            preset_expanded = not preset_expanded
            if preset_expanded:
                preset_title_btn.config(text="▾ Shift Presets")
                preset_content.grid()
            else:
                preset_title_btn.config(text="▸ Shift Presets")
                preset_content.grid_remove()

        preset_title_btn = tk.Button(
            preset_header,
            text="▸ Shift Presets",
            command=toggle_preset_content,
            bg=self.colors['surface'],
            fg=self.colors['text_primary'],
            font=("Segoe UI", 9, "bold"),
            relief='flat',
            anchor='w',
            padx=0,
            pady=0,
            justify='left'
        )
        preset_title_btn.grid(row=0, column=0, sticky="w")

        tk.Label(
            preset_content,
            text="How to use: choose your Start and End times, give the preset a name, then click Save Preset.",
            justify="left",
            wraplength=420,
            font=("Segoe UI", 9),
            fg="#D1D5DB",
            bg=self.colors['surface']
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=(10, 10), pady=(10, 8))

        tk.Label(preset_content, text="Preset Name:", font=("Segoe UI", 9, "bold")).grid(row=1, column=0, sticky="w", padx=(10, 8), pady=(0, 6))
        preset_name_var = tk.StringVar()
        preset_name_entry = ttk.Entry(preset_content, textvariable=preset_name_var, width=24)
        preset_name_entry.grid(row=1, column=1, sticky="ew", padx=(0, 10), pady=(0, 6))

        tk.Label(preset_content, text="Saved Presets:", font=("Segoe UI", 9, "bold")).grid(row=2, column=0, sticky="w", padx=(10, 8), pady=6)
        preset_combo = ttk.Combobox(preset_content, textvariable=preset_var, values=preset_names, width=24, state="readonly")
        preset_combo.grid(row=2, column=1, sticky="ew", padx=(0, 10), pady=6)

        def refresh_preset_combo():
            preset_list = self.data.get("settings", {}).get("shift_presets", [])
            names = [preset.get("name", "") for preset in preset_list if preset.get("name")]
            preset_combo.configure(values=names)
            preset_load_combo.configure(values=names)
            if names:
                preset_combo.set(names[0])
                preset_load_combo.set(names[0])
            else:
                preset_combo.set("")
                preset_load_combo.set("")

        def apply_selected_preset(event=None):
            preset_name = preset_var.get().strip()
            if not preset_name:
                return
            preset_list = self.data.get("settings", {}).get("shift_presets", [])
            for preset in preset_list:
                if preset.get("name", "").strip().lower() == preset_name.lower():
                    preset_name_var.set(preset.get("name", ""))
                    start_var.set(preset.get("start", ""))
                    end_var.set(preset.get("end", ""))
                    return

        preset_combo.bind("<<ComboboxSelected>>", apply_selected_preset)
        preset_load_combo.bind("<<ComboboxSelected>>", apply_selected_preset)

        def save_preset():
            preset_name = preset_name_var.get().strip()
            if not preset_name:
                messagebox.showwarning("Missing Preset Name", "Please enter a name for the preset shift.")
                return

            start_time = start_var.get().strip()
            end_time = end_var.get().strip()
            if not start_time or not end_time:
                messagebox.showwarning("Missing Time Values", "Please choose both a start time and end time before saving the preset.")
                return

            try:
                start_dt = datetime.strptime(start_time, TIME_FMT)
                end_dt = datetime.strptime(end_time, TIME_FMT)
            except ValueError:
                messagebox.showwarning("Invalid Time Values", "Please select valid start and end times before saving the preset.")
                return

            if start_dt > end_dt:
                messagebox.showwarning(
                    "Invalid Time Range",
                    "The start time cannot be later than the end time. Please choose a valid time range before saving the preset."
                )
                return

            preset_list = self.data.get("settings", {}).get("shift_presets", [])
            found = False
            for preset in preset_list:
                if preset.get("name", "").strip().lower() == preset_name.lower():
                    found = True
                    existing_start = preset.get("start", "")
                    existing_end = preset.get("end", "")
                    if existing_start != start_time or existing_end != end_time:
                        overwrite_confirm = messagebox.askyesno(
                            "Overwrite Preset",
                            f"A preset named '{preset_name}' already exists.\n\n"
                            f"Overwrite it with:\n"
                            f"Start: {start_time}\n"
                            f"End: {end_time}?"
                        )
                        if not overwrite_confirm:
                            return
                    preset["start"] = start_time
                    preset["end"] = end_time
                    preset["name"] = preset_name
                    break

            if not found:
                preset_list.append({
                    "name": preset_name,
                    "start": start_time,
                    "end": end_time
                })

            self.data["settings"]["shift_presets"] = preset_list
            save_data(self.data)
            refresh_preset_combo()
            preset_var.set(preset_name)
            preset_name_var.set(preset_name)

        def delete_preset():
            preset_name = preset_name_var.get().strip()
            if not preset_name:
                messagebox.showwarning("Missing Preset Name", "Please select or enter a preset name to delete.")
                return

            delete_confirm = messagebox.askyesno(
                "Delete Preset",
                f"Are you sure you want to delete the preset '{preset_name}'?"
            )
            if not delete_confirm:
                return

            preset_list = self.data.get("settings", {}).get("shift_presets", [])
            filtered = [preset for preset in preset_list if preset.get("name", "").strip().lower() != preset_name.lower()]
            self.data["settings"]["shift_presets"] = filtered
            save_data(self.data)
            refresh_preset_combo()
            preset_name_var.set("")
            preset_var.set("")
            start_var.set("")
            end_var.set("")

        save_preset_btn = tk.Button(preset_content, text="Save This Shift as Preset", command=save_preset, bg="#4A90E2", fg="white", font=("Segoe UI", 9, "bold"))
        save_preset_btn.grid(row=3, column=0, padx=(10, 8), pady=(8, 10), sticky="w")

        delete_preset_btn = tk.Button(preset_content, text="Delete Selected Preset", command=delete_preset, bg="#D9534F", fg="white", font=("Segoe UI", 9, "bold"))
        delete_preset_btn.grid(row=3, column=1, sticky="e", padx=(0, 10), pady=(8, 10))

        toggle_preset_content()

        # Configure grid weights for better expansion
        add_content.grid_columnconfigure(1, weight=1)

        # Add some helpful placeholder text
        emp_combo.set("Select Employee...")
        start_combo.set("Select Start Time...")
        end_combo.set("Select End Time...")

        # Add shift function
        def add_new_shift():
            emp_name = emp_var.get()
            start_time = start_var.get()
            end_time = end_var.get()

            if not emp_name or not start_time or not end_time:
                messagebox.showwarning("Missing Information",
                                     "Please select employee, start time, and end time.")
                return

            # Use comprehensive validation
            is_valid, conflicts = self.validate_shift_scheduling(
                emp_name, day_str, start_time, end_time, show_dialog=True)

            if not is_valid:
                return  # User chose not to proceed or validation failed

            # Add the shift
            month_key = f"{day_dt.year}-{day_dt.month:02d}"
            if "schedule" not in self.data:
                self.data["schedule"] = {}
            if month_key not in self.data["schedule"]:
                self.data["schedule"][month_key] = {}
            if day_str not in self.data["schedule"][month_key]:
                self.data["schedule"][month_key][day_str] = []

            new_shift = {
                "employee": emp_name,
                "start": start_time,
                "end": end_time
            }
            if conflicts:
                new_shift["schedule_conflict"] = True
            self.data["schedule"][month_key][day_str].append(new_shift)

            save_data(self.data)
            refresh_shifts_list()
            self.draw_calendar()

            # Clear form
            emp_var.set("")
            start_var.set("")
            end_var.set("")
        #!SECTION
        # Add button with better spacing
        add_btn = tk.Button(add_content, text="➕ Add Shift",
                          command=add_new_shift,
                          bg="#4CAF50", fg="white",
                          font=("Segoe UI", 11, "bold"),
                          relief="flat", padx=25, pady=8)
        add_btn.grid(row=3, column=0, columnspan=2, pady=20)

        # Bottom buttons
        btn_frame = tk.Frame(content_frame)
        btn_frame.pack(fill="x")

        tk.Button(btn_frame, text="Close",
                 command=dialog.destroy,
                 font=("Segoe UI", 10),
                 padx=20, pady=5).pack(side="right")

        # Initial load
        refresh_shifts_list()

    def edit_shift_dialog(self, parent_dialog, day_str, shift_index, refresh_callback):
        """Open edit dialog for a specific shift"""
        from datetime import datetime

        day_dt = datetime.strptime(day_str, DATE_FMT)
        month_key = f"{day_dt.year}-{day_dt.month:02d}"
        shift = self.data["schedule"][month_key][day_str][shift_index]

        # Create edit dialog
        edit_dialog = tk.Toplevel(parent_dialog)
        edit_dialog.title("Edit Shift")
        edit_dialog.resizable(False, False)
        edit_dialog.transient(parent_dialog)
        edit_dialog.grab_set()

        self.center_dialog(edit_dialog, 350, 200)

        content = tk.Frame(edit_dialog, padx=20, pady=20)
        content.pack(fill="both", expand=True)

        # Employee
        tk.Label(content, text="Employee:", font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", pady=5)
        emp_var = tk.StringVar(value=shift['employee'])
        employee_names = [emp.get("name", emp.get("display_name", "Unknown")) for emp in self.data.get("employees", [])]
        # Sort employees alphabetically (case-insensitive)
        employee_names.sort(key=str.lower)
        emp_combo = ttk.Combobox(content, textvariable=emp_var, values=employee_names,
                               state="readonly", width=20)
        emp_combo.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=5)

        # Times
        tk.Label(content, text="Start Time:", font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w", pady=5)
        start_var = tk.StringVar(value=shift['start'])

        # Get store hours for this specific date
        store_hours = get_store_hours_for_date(day_str, self.data.get("store_hours", {}),
                                              self.data.get("store_modifications", {}))
        if store_hours:
            start_time_values = generate_times(store_hours[0], store_hours[1])
            end_time_values = generate_times(store_hours[0], store_hours[1])
        else:
            # Store is closed, use minimal times or show message
            start_time_values = generate_times("6:00 AM", "11:00 PM")
            end_time_values = generate_times("6:00 AM", "11:59 PM")

        start_combo = ttk.Combobox(content, textvariable=start_var,
                                 values=start_time_values, width=12)
        start_combo.grid(row=1, column=1, sticky="w", padx=(10, 0), pady=5)

        tk.Label(content, text="End Time:", font=("Segoe UI", 10)).grid(row=2, column=0, sticky="w", pady=5)
        end_var = tk.StringVar(value=shift['end'])
        end_combo = ttk.Combobox(content, textvariable=end_var,
                               values=end_time_values, width=12)
        end_combo.grid(row=2, column=1, sticky="w", padx=(10, 0), pady=5)

        content.grid_columnconfigure(1, weight=1)

        # Buttons
        btn_frame = tk.Frame(content)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)

        def save_changes():
            emp_name = emp_var.get()
            start_time = start_var.get()
            end_time = end_var.get()

            if not emp_name or not start_time or not end_time:
                messagebox.showwarning("Missing Information",
                                     "Please fill all fields.")
                return

            # Use comprehensive validation (exclude current shift from overlap check)
            is_valid, conflicts = self.validate_shift_scheduling(
                emp_name, day_str, start_time, end_time,
                exclude_shift_index=shift_index, show_dialog=True)

            if not is_valid:
                return  # User chose not to proceed or validation failed

            # Update shift
            updated_shift = {
                "employee": emp_name,
                "start": start_time,
                "end": end_time
            }
            if conflicts:
                updated_shift["schedule_conflict"] = True
            self.data["schedule"][month_key][day_str][shift_index] = updated_shift

            save_data(self.data)
            refresh_callback()
            self.draw_calendar()
            edit_dialog.destroy()

        tk.Button(btn_frame, text="Save Changes",
                 command=save_changes,
                 bg="#4CAF50", fg="white",
                 font=("Segoe UI", 10, "bold"),
                 relief="flat", padx=15).pack(side="right", padx=(5, 0))

        tk.Button(btn_frame, text="Cancel",
                 command=edit_dialog.destroy,
                 font=("Segoe UI", 10),
                 padx=15).pack(side="right")

    def setup_employee_tab(self):
        # Set tab background
        self.employee_tab.configure(bg=self.colors['background'])

        # Create modern frames with better spacing
        left = self.create_modern_frame(self.employee_tab)
        center = self.create_modern_frame(self.employee_tab)
        right = self.create_modern_frame(self.employee_tab)
        bottom = tk.Frame(self.employee_tab, bg=self.colors['background'])

        # Improved grid layout with better spacing
        left.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        center.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        right.grid(row=0, column=2, sticky="nsew", padx=10, pady=10)
        bottom.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(0, 10))

        # Configure column weights for proper resizing
        self.employee_tab.grid_columnconfigure(1, weight=3)  # Center gets more space
        self.employee_tab.grid_columnconfigure(0, weight=1)  # Left gets less space
        self.employee_tab.grid_columnconfigure(2, weight=1)  # Right gets less space

        # Configure row weight for vertical expansion
        self.employee_tab.grid_rowconfigure(0, weight=1)

        # Left: employee list with modern styling
        left_content = tk.Frame(left, bg=self.colors['surface'], padx=20, pady=20)
        left_content.pack(fill="both", expand=True)

        base_font_size = self.calculate_font_size()
        header_font_size = min(base_font_size + 3, self.max_font_size)

        emp_header = tk.Label(left_content, text="Employees",
                             font=("Segoe UI", header_font_size, "bold"),
                             bg=self.colors['surface'],
                             fg=self.colors['text_primary'])
        emp_header.pack(pady=(0, 15))
        self.employee_tab_widgets['headers'].append(emp_header)

        # Listbox styling
        listbox_frame = tk.Frame(left_content, bg=self.colors['surface'])
        listbox_frame.pack(fill="both", expand=True, pady=(0, 15))

        self.emp_listbox = tk.Listbox(listbox_frame,
                                    width=30, height=18,
                                    exportselection=False,
                                    font=("Segoe UI", base_font_size),
                                    bg=self.colors['surface'],
                                    fg=self.colors['text_primary'],
                                    selectbackground=self.colors['primary'],
                                    selectforeground='white',
                                    relief='flat',
                                    borderwidth=1,
                                    highlightbackground=self.colors['border'],
                                    highlightthickness=1,
                                    activestyle='none')
        self.emp_listbox.pack(fill="both", expand=True)
        self.emp_listbox.bind("<<ListboxSelect>>", self.on_employee_select)
        self.employee_tab_widgets['listbox'] = self.emp_listbox

        # Buttons with improved styling
        btn_frame = tk.Frame(left_content, bg=self.colors['surface'])
        btn_frame.pack(fill="x")

        add_btn = self.create_modern_button(btn_frame, "➕ Add Employee", self.add_employee, 'primary')
        add_btn.pack(fill="x", pady=2)
        self.employee_tab_widgets['buttons'].append(add_btn)

        edit_btn = self.create_modern_button(btn_frame, "✏️ Edit Name", self.edit_employee_name, 'secondary')
        edit_btn.pack(fill="x", pady=2)
        self.employee_tab_widgets['buttons'].append(edit_btn)

        remove_btn = self.create_modern_button(btn_frame, "🗑️ Remove Employee", self.remove_employee, 'danger')
        remove_btn.pack(fill="x", pady=2)
        self.employee_tab_widgets['buttons'].append(remove_btn)

        # Populate listbox
        self.refresh_employee_list()

        # Center: availability editor with modern styling
        center_content = tk.Frame(center, bg=self.colors['surface'], padx=20, pady=20)
        center_content.pack(fill="both", expand=True)

        avail_header = tk.Label(center_content,
                               text="📅 Availability Schedule",
                               font=("Segoe UI", header_font_size, "bold"),
                               bg=self.colors['surface'],
                               fg=self.colors['text_primary'])
        avail_header.grid(row=0, column=0, columnspan=4, pady=(0, 20), sticky="w")
        self.employee_tab_widgets['headers'].append(avail_header)

        sub_header = tk.Label(center_content,
                             text="Check days available and set working hours",
                             font=("Segoe UI", base_font_size - 1),
                             bg=self.colors['surface'],
                             fg=self.colors['text_secondary'])
        sub_header.grid(row=1, column=0, columnspan=4, pady=(0, 15), sticky="w")
        self.employee_tab_widgets['labels'].append(sub_header)

        self.days = ["monday","tuesday","wednesday","thursday","friday","saturday","sunday"]

        # For each day we'll store widgets: { day: { 'var': IntVar, 'start_var': StringVar, 'end_var': StringVar, 'start_cb': Combobox, 'end_cb': Combobox } }
        self.avail_widgets = {}

        for i, day in enumerate(self.days):
            row = i + 2  # Start after headers

            # Day row container
            day_frame = tk.Frame(center_content, bg=self.colors['surface'])
            day_frame.grid(row=row, column=0, columnspan=4, sticky="ew", pady=3)
            center_content.grid_columnconfigure(0, weight=1)

            # Day label modern styling
            day_label = tk.Label(day_frame,
                               text=f"{day.capitalize()}",
                               font=("Segoe UI", base_font_size, "normal"),
                               bg=self.colors['surface'],
                               fg=self.colors['text_primary'],
                               width=12,
                               anchor="w")
            day_label.grid(row=0, column=0, sticky="w", padx=(10, 20))
            self.employee_tab_widgets['labels'].append(day_label)

            # Availability checkbox
            var = tk.IntVar(value=0)
            cb = tk.Checkbutton(day_frame,
                              variable=var,
                              bg=self.colors['surface'],
                              fg=self.colors['text_primary'],
                              activebackground=self.colors['surface'],
                              selectcolor=self.colors['surface'],
                              font=("Segoe UI", base_font_size + 1),
                              text="Available")
            cb.grid(row=0, column=1, sticky="w", padx=(0, 15))

            # time options based on store hours for that day
            store_range = self.data.get("store_hours", {}).get(day)
            if store_range:
                times = generate_times(store_range[0], store_range[1])
            else:
                times = []

            # Start time combobox
            start_label = tk.Label(day_frame,
                                 text="Start:",
                                 font=("Segoe UI", base_font_size + 1),
                                 bg=self.colors['surface'],
                                 fg=self.colors['text_primary'])
            start_label.grid(row=0, column=2, sticky="w", padx=(0, 8))

            start_var = tk.StringVar()
            start_cb = ttk.Combobox(day_frame, textvariable=start_var, values=times,
                                  state="readonly", width=10, font=("Segoe UI", base_font_size))
            start_cb.grid(row=0, column=3, padx=(0, 15))

            # End time combobox
            end_label = tk.Label(day_frame,
                               text="End:",
                               font=("Segoe UI", base_font_size + 1),
                               bg=self.colors['surface'],
                               fg=self.colors['text_primary'])
            end_label.grid(row=0, column=4, sticky="w", padx=(0, 8))

            end_var = tk.StringVar()
            end_cb = ttk.Combobox(day_frame, textvariable=end_var, values=times,
                                state="readonly", width=10, font=("Segoe UI", base_font_size))
            end_cb.grid(row=0, column=5, padx=(0, 10))

            # Initial state setup
            if not store_range:
                # Store is closed this day
                cb.config(state="disabled")
                start_cb.configure(state="disabled")
                end_cb.configure(state="disabled")
                day_label.configure(fg=self.colors['text_muted'])
            else:
                # Store is open but availability not checked
                start_cb.configure(state="disabled")
                end_cb.configure(state="disabled")

            # when checkbox toggled, enable/disable comboboxes
            def make_toggle(s_cb=start_cb, e_cb=end_cb, v=var, labels=[start_label, end_label]):
                def toggle(*args):
                    if v.get():
                        # Enable comboboxes if they have values and set sensible defaults
                        vals_s = s_cb['values'] if 'values' in s_cb.keys() else s_cb.cget('values')
                        vals_e = e_cb['values'] if 'values' in e_cb.keys() else e_cb.cget('values')

                        # Start time handling
                        if vals_s:
                            try:
                                # Set to first available time by default
                                first = vals_s[0]
                                s_cb.set(first)
                                s_cb.configure(state='readonly')  # White background
                            except Exception:
                                s_cb.configure(state='disabled')  # Gray background
                        else:
                            s_cb.configure(state='disabled')  # Gray background

                        # End time handling
                        if vals_e:
                            try:
                                # Set to last available time by default
                                last = vals_e[-1]
                                e_cb.set(last)
                                e_cb.configure(state='readonly')  # White background
                            except Exception:
                                e_cb.configure(state='disabled')  # Gray background
                        else:
                            e_cb.configure(state='disabled')  # Gray background

                        # Update label colors when enabled
                        for label in labels:
                            label.configure(fg=self.colors['text_primary'])
                    else:
                        # Clear and disable both comboboxes
                        s_cb.set("")
                        e_cb.set("")
                        s_cb.configure(state='disabled')  # Gray background
                        e_cb.configure(state='disabled')  # Gray background

                        # Update label colors when disabled
                        for label in labels:
                            label.configure(fg=self.colors['text_muted'])
                return toggle

            # Validation function to check start time is not after end time
            def validate_availability_times(s_cb=start_cb, e_cb=end_cb, s_var=start_var, e_var=end_var, day_name=day):
                def validate(*args):
                    start_time = s_var.get()
                    end_time = e_var.get()

                    # Only validate if both times are selected
                    if start_time and end_time:
                        try:
                            start_dt = datetime.strptime(start_time, TIME_FMT)
                            end_dt = datetime.strptime(end_time, TIME_FMT)

                            if start_dt >= end_dt:
                                # Invalid: start is after or equal to end
                                messagebox.showerror(
                                    "Invalid Time Range",
                                    f"Start time must be before end time for {day_name.capitalize()}.\n\n"
                                    f"Start: {start_time}\n"
                                    f"End: {end_time}"
                                )
                                # Reset to default values
                                vals_s = s_cb['values'] if 'values' in s_cb.keys() else s_cb.cget('values')
                                vals_e = e_cb['values'] if 'values' in e_cb.keys() else e_cb.cget('values')
                                if vals_s:
                                    s_cb.set(vals_s[0])
                                if vals_e:
                                    e_cb.set(vals_e[-1])
                                return
                        except Exception:
                            pass
                return validate

            var.trace_add('write', make_toggle())
            # also mark dirty when availability checkbox changes
            var.trace_add('write', lambda *a, d=day: self.mark_employee_dirty())
            # mark dirty when start/end selection changes
            start_var.trace_add('write', lambda *a, d=day: self.mark_employee_dirty())
            end_var.trace_add('write', lambda *a, d=day: self.mark_employee_dirty())
            # Add validation for time selections
            start_var.trace_add('write', validate_availability_times())
            end_var.trace_add('write', validate_availability_times())

            self.avail_widgets[day] = {
                'var': var,
                'checkbutton': cb,
                'start_var': start_var,
                'end_var': end_var,
                'start_cb': start_cb,
                'end_cb': end_cb,
                'start_label': start_label,
                'end_label': end_label,
            }

        # Right: requested days off with modern styling
        right_content = tk.Frame(right, bg=self.colors['surface'], padx=20, pady=20)
        right_content.pack(fill="both", expand=True)

        days_off_header = tk.Label(right_content,
                                  text="🗓️ Requested Time Off",
                                  font=("Segoe UI", header_font_size, "bold"),
                                  bg=self.colors['surface'],
                                  fg=self.colors['text_primary'])
        days_off_header.pack(pady=(0, 15))
        self.employee_tab_widgets['headers'].append(days_off_header)

        # Listbox for days off
        listbox_frame = tk.Frame(right_content, bg=self.colors['surface'])
        listbox_frame.pack(fill="both", expand=True, pady=(0, 15))

        self.days_off_list = tk.Listbox(listbox_frame,
                                       width=30, height=12,
                                       font=("Segoe UI", base_font_size),
                                       bg=self.colors['surface'],
                                       fg=self.colors['text_primary'],
                                       selectbackground=self.colors['primary'],
                                       selectforeground='white',
                                       relief='flat',
                                       borderwidth=1,
                                       highlightbackground=self.colors['border'],
                                       highlightthickness=1,
                                       activestyle='none')
        self.days_off_list.pack(fill="both", expand=True)

        # Buttons for days off management
        btn_frame = tk.Frame(right_content, bg=self.colors['surface'])
        btn_frame.pack(fill="x")

        add_day_btn = self.create_modern_button(btn_frame, "➕ Add Time Off", self.add_requested_day, 'success')
        add_day_btn.pack(fill="x", pady=2)
        self.employee_tab_widgets['buttons'].append(add_day_btn)

        remove_day_btn = self.create_modern_button(btn_frame, "🗑️ Remove Selected", self.remove_requested_day, 'danger')
        remove_day_btn.pack(fill="x", pady=2)
        self.employee_tab_widgets['buttons'].append(remove_day_btn)

        # Bottom: auto-save status indicator
        bottom.configure(bg=self.colors['background'])
        save_row = tk.Frame(bottom, bg=self.colors['background'])
        save_row.pack(pady=15)

        # Status indicator with styling
        status_frame = tk.Frame(save_row, bg=self.colors['surface_alt'],
                               relief='flat', padx=15, pady=8)
        status_frame.pack()

        save_icon = tk.Label(status_frame, text="💾",
                           font=("Segoe UI", base_font_size),
                           bg=self.colors['surface_alt'])
        save_icon.pack(side="left", padx=(0, 8))

        self.save_emp_lbl = tk.Label(status_frame, text="Changes save automatically",
                                   font=("Segoe UI", base_font_size, "normal"),
                                   bg=self.colors['surface_alt'],
                                   fg=self.colors['text_secondary'])
        self.save_emp_lbl.pack(side="left")
        self.employee_tab_widgets['labels'].append(self.save_emp_lbl)

        self.save_indicator = tk.Label(status_frame, text="",
                                     fg=self.colors['success'],
                                     font=("Segoe UI", base_font_size, "bold"),
                                     bg=self.colors['surface_alt'])
        self.save_indicator.pack(side="left", padx=(8,0))
        self.employee_tab_widgets['labels'].append(self.save_indicator)
        # internal flag
        self._employee_dirty = False

    def refresh_employee_list(self):
        self.emp_listbox.delete(0, tk.END)
        # Sort employees alphabetically by name
        employees = self.data.get("employees", [])

        # Add backward compatibility for color field
        needs_save = False
        for emp in employees:
            if "color" not in emp:
                emp["color"] = "#000000"  # Default black color
                needs_save = True

        if needs_save:
            save_data(self.data)

        sorted_employees = sorted(employees, key=lambda emp: emp.get("name", "").lower())
        for emp in sorted_employees:
            self.emp_listbox.insert(tk.END, emp["name"])

    def mark_employee_dirty(self):
        # Skip auto-save triggers while we're programmatically populating UI
        if getattr(self, '_suspend_auto_save', False):
            return
        # Mark dirty and debounce an auto-save
        self._employee_dirty = True
        try:
            self.save_indicator.config(text='● Saving…')
        except Exception:
            pass
        # Debounce: cancel any pending auto-save and schedule a new one
        try:
            if self._auto_save_timer is not None:
                self.root.after_cancel(self._auto_save_timer)
        except Exception:
            pass
        # Save soon after user stops typing/changing
        self._auto_save_timer = self.root.after(600, lambda: self.save_employee_changes(silent=True))

    def clear_employee_dirty(self):
        if getattr(self, '_employee_dirty', False):
            self._employee_dirty = False
        # Clear any pending auto-save timer
        try:
            if self._auto_save_timer is not None:
                self.root.after_cancel(self._auto_save_timer)
                self._auto_save_timer = None
        except Exception:
            pass
        try:
            self.save_indicator.config(text='')
        except Exception:
            pass

    def find_employee_by_display(self, display_name):
        """Return the employee dict matching a display name."""
        for e in self.data.get("employees", []):
            if e.get("name") == display_name:
                return e
        return None

    def validate_shift_scheduling(self, emp_name, day_str, start_time, end_time,
                                 exclude_shift_index=None, show_dialog=True):
        """
        Comprehensive validation for shift scheduling.

        Args:
            emp_name: Employee name
            day_str: Date string in YYYY-MM-DD format
            start_time: Start time in HH:MM format
            end_time: End time in HH:MM format
            exclude_shift_index: Index of shift to exclude from same-day conflict check (for editing)
            show_dialog: Whether to show conflict dialog

        Returns:
            tuple: (is_valid, conflicts_list)
        """
        from datetime import datetime

        conflicts = []

        # Basic time validation
        try:
            start_dt = datetime.strptime(start_time, TIME_FMT)
            end_dt = datetime.strptime(end_time, TIME_FMT)
            if end_dt <= start_dt:
                conflicts.append("End time must be after start time")
                return False, conflicts
        except Exception:
            conflicts.append("Invalid time format")
            return False, conflicts

        # Check store modifications (closures and modified hours)
        store_modifications = self.data.get("store_modifications", {})
        if day_str in store_modifications:
            modification = store_modifications[day_str]
            if modification["type"] == "closure":
                reason = modification.get("reason", "Special closure")
                conflicts.append(f"Store is closed on this date. Reason: {reason}")
                return False, conflicts
            elif modification["type"] == "modified_hours":
                try:
                    store_open = datetime.strptime(modification["opening_time"], TIME_FMT)
                    store_close = datetime.strptime(modification["closing_time"], TIME_FMT)
                    reason = modification.get("reason", "Modified hours")

                    if start_dt < store_open:
                        conflicts.append(f"Shift starts at {start_time} but store opens at {modification['opening_time']} due to: {reason}")
                    if end_dt > store_close:
                        conflicts.append(f"Shift ends at {end_time} but store closes at {modification['closing_time']} due to: {reason}")
                except Exception:
                    conflicts.append("Error validating modified store hours")

        # Find employee data
        emp_data = self.find_employee_by_display(emp_name)
        if not emp_data:
            conflicts.append("Employee not found")
            return False, conflicts

        # Get day of week for availability check
        day_dt = datetime.strptime(day_str, DATE_FMT)
        day_name = day_dt.strftime("%A").lower()

        # Check requested days off (support both structured and legacy formats)
        rd_list = emp_data.get("requested_days_off", [])
        for req in rd_list:
            if isinstance(req, dict):
                rtype = req.get("type")
                rdate = req.get("date")
                if rdate != day_str:
                    continue
                if rtype == "full":
                    conflicts.append(f"{emp_name} requested this entire day off")
                elif rtype == "partial":
                    times = req.get("times", "")
                    parts = [p.strip() for p in times.split("-")]
                    if len(parts) == 2:
                        try:
                            r_start = datetime.strptime(parts[0], TIME_FMT)
                            r_end = datetime.strptime(parts[1], TIME_FMT)
                            # Check if shift overlaps with requested time off
                            if not (end_dt <= r_start or start_dt >= r_end):
                                conflicts.append(f"{emp_name} requested time off from {parts[0]} to {parts[1]}")
                        except Exception:
                            # if malformed, treat as full day off
                            conflicts.append(f"{emp_name} has a time off request for this day")
            else:
                # legacy string format - treat as full day
                if req == day_str:
                    conflicts.append(f"{emp_name} requested this day off")

        # Check day availability
        availability = emp_data.get("availability", {}).get(day_name, ["off"])
        if availability == ["off"]:
            conflicts.append(f"{emp_name} is not available on {day_name.capitalize()}s")
        else:
            # availability should be [start, end]
            try:
                avail_start = datetime.strptime(availability[0], TIME_FMT)
                avail_end = datetime.strptime(availability[1], TIME_FMT)
                if start_dt < avail_start:
                    conflicts.append(f"Shift starts at {start_time} but {emp_name} is only available from {availability[0]}")
                if end_dt > avail_end:
                    conflicts.append(f"Shift ends at {end_time} but {emp_name} is only available until {availability[1]}")
            except Exception:
                conflicts.append(f"{emp_name}'s availability data is invalid for {day_name}")

        # Check for existing shifts on this day
        month_key = f"{day_dt.year}-{day_dt.month:02d}"
        shifts = self.data.get("schedule", {}).get(month_key, {}).get(day_str, [])
        for i, shift in enumerate(shifts):
            if exclude_shift_index is not None and i == exclude_shift_index:
                continue

            if shift.get("employee") == emp_name:
                conflicts.append(
                    f"{emp_name} is already scheduled on this day "
                    f"({shift.get('start', 'unknown time')} - {shift.get('end', 'unknown time')})"
                )

        # If there are conflicts and we should show dialog
        if conflicts and show_dialog:
            message = "⚠️ The following scheduling conflicts were found:\n\n"
            message += "\n".join(f"• {conflict}" for conflict in conflicts)
            message += "\n\n❓ Do you want to schedule this shift anyway?"

            import tkinter.messagebox as messagebox
            return messagebox.askyesno("Scheduling Conflicts", message), conflicts

        return len(conflicts) == 0, conflicts

    def has_active_schedule_conflict(self, day_str):
        """Return whether a confirmed conflict on this date still exists."""
        day_dt = datetime.strptime(day_str, DATE_FMT)
        month_key = f"{day_dt.year}-{day_dt.month:02d}"
        shifts = self.data.get("schedule", {}).get(month_key, {}).get(day_str, [])
        resolved_conflict = False

        for index, shift in enumerate(shifts):
            if not shift.get("schedule_conflict", False):
                continue

            is_valid, _ = self.validate_shift_scheduling(
                shift.get("employee", ""),
                day_str,
                shift.get("start", ""),
                shift.get("end", ""),
                exclude_shift_index=index,
                show_dialog=False
            )
            if is_valid:
                del shift["schedule_conflict"]
                resolved_conflict = True

        if resolved_conflict:
            save_data(self.data)

        return any(shift.get("schedule_conflict", False) for shift in shifts)

    def add_employee(self):
        # Create dialog window
        dialog = tk.Toplevel(self.root)
        dialog.title("New Employee")
        dialog.transient(self.root)
        dialog.grab_set()  # Make dialog modal

        # Set size and center the dialog
        self.center_dialog(dialog, width=300, height=150)

        # Main frame with padding
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill="both", expand=True)

        # First Name
        ttk.Label(main_frame, text="First Name:").pack(anchor="w", pady=(0, 2))
        first_name_var = tk.StringVar()
        first_name_entry = ttk.Entry(main_frame, textvariable=first_name_var)
        first_name_entry.pack(fill="x", pady=(0, 8))

        # Last Name
        ttk.Label(main_frame, text="Last Name:").pack(anchor="w", pady=(0, 2))
        last_name_var = tk.StringVar()
        last_name_entry = ttk.Entry(main_frame, textvariable=last_name_var)
        last_name_entry.pack(fill="x", pady=(0, 8))

        def save_employee():
            first = first_name_var.get().strip()
            last = last_name_var.get().strip()

            if not first and not last:
                self._show_name_required_error()
                return

            # Create the employee
            full_name = (first + " " + last).strip()
            new_emp = {
                "id": max([e.get("id",0) for e in self.data.get("employees", [])] + [0]) + 1,
                "name": full_name,
                "firstName": first,
                "lastName": last,
                "position": "",
                "color": "#000000",  # Default black color for employee names
                "availability": {d: ["off"] for d in self.days},
                "requested_days_off": []
            }
            self.data["employees"].append(new_emp)
            save_data(self.data)
            self.refresh_employee_list()
            dialog.destroy()

        # Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill="x", pady=(8, 0))
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side="right", padx=5)
        ttk.Button(btn_frame, text="Save", command=save_employee).pack(side="right", padx=5)

        # Set focus to first name entry
        first_name_entry.focus()

    def remove_employee(self):
        sel = self.emp_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        # Get the employee name from the listbox
        emp_name = self.emp_listbox.get(idx)
        # Find the employee in the data by name
        emp = None
        emp_index = None
        for i, e in enumerate(self.data["employees"]):
            if e.get("name") == emp_name:
                emp = e
                emp_index = i
                break

        if not emp:
            return

        # Show confirmation dialog. Removing the employee record should not
        # remove their already-scheduled shifts from the calendar data.
        if not messagebox.askyesno("Confirm Remove",
            f"Are you sure you want to remove {emp['name']} from the employee list?\n\n"
            f"Their existing scheduled shifts will be kept in the calendar."):
            return

        # Remove the employee from the employee registry only.
        self.data["employees"].pop(emp_index)

        save_data(self.data)
        self.refresh_employee_list()
        self.clear_employee_editor()
        self.draw_calendar()

    def on_employee_select(self, event):
        # Prevent auto-save from firing while we populate fields
        self._suspend_auto_save = True
        try:
            sel = self.emp_listbox.curselection()
            if not sel:
                return
            idx = sel[0]
            # Get the employee name from the listbox
            emp_name = self.emp_listbox.get(idx)
            # Find the employee in the data by name
            emp = None
            for e in self.data["employees"]:
                if e.get("name") == emp_name:
                    emp = e
                    break

            if not emp:
                return

            # Fill availability into widgets
            for day, w in self.avail_widgets.items():
                avail = emp.get("availability", {}).get(day, ["off"])
                var = w['var']
                if avail == ["off"]:
                    var.set(0)
                    # ensure comboboxes disabled
                    w['start_cb'].set("")
                    w['end_cb'].set("")
                    w['start_cb'].config(state='disabled')
                    w['end_cb'].config(state='disabled')
                else:
                    var.set(1)
                    # set values if valid
                    w['start_var'].set(avail[0])
                    w['end_var'].set(avail[1])
                    # enable comboboxes if they have values
                    if w['start_cb']['values']:
                        w['start_cb'].config(state='readonly')
                    if w['end_cb']['values']:
                        w['end_cb'].config(state='readonly')

            # Fill days off
            self.days_off_list.delete(0, tk.END)
            for time_off in emp.get("requested_days_off", []):
                if isinstance(time_off, dict):  # New format
                    if time_off["type"] == "partial":
                        display_text = f"{time_off['date']} ({time_off['times']})"
                    else:  # full day
                        display_text = time_off["date"]
                else:  # Old format - just a date string
                    display_text = time_off
                self.days_off_list.insert(tk.END, display_text)
        finally:
            # Clear dirty indicator and re-enable auto-save
            self._suspend_auto_save = False
            try:
                self.save_indicator.config(text='')
            except Exception:
                pass

    def edit_employee_name(self):
        sel = self.emp_listbox.curselection()
        if not sel:
            self._show_employee_selection_warning()
            return

        idx = sel[0]
        # Get the employee name from the listbox
        emp_name = self.emp_listbox.get(idx)
        # Find the employee in the data by name
        emp = None
        for e in self.data["employees"]:
            if e.get("name") == emp_name:
                emp = e
                break

        if not emp:
            return

        # Create dialog window
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Employee Name")
        dialog.transient(self.root)
        dialog.grab_set()  # Make dialog modal

        # Set size and center the dialog
        self.center_dialog(dialog, width=300, height=150)

        # Main frame with padding
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill="both", expand=True)

        # First Name
        ttk.Label(main_frame, text="First Name:").pack(anchor="w", pady=(0, 2))
        first_name_var = tk.StringVar(value=emp.get("firstName", ""))
        first_name_entry = ttk.Entry(main_frame, textvariable=first_name_var)
        first_name_entry.pack(fill="x", pady=(0, 8))

        # Last Name
        ttk.Label(main_frame, text="Last Name:").pack(anchor="w", pady=(0, 2))
        last_name_var = tk.StringVar(value=emp.get("lastName", ""))
        last_name_entry = ttk.Entry(main_frame, textvariable=last_name_var)
        last_name_entry.pack(fill="x", pady=(0, 8))

        def save_changes():
            first = first_name_var.get().strip()
            last = last_name_var.get().strip()

            if not first and not last:
                self._show_name_required_error()
                return

            # Update employee data
            emp["firstName"] = first
            emp["lastName"] = last
            emp["name"] = (first + " " + last).strip()  # Update legacy name field

            # Save changes
            save_data(self.data)
            self.refresh_employee_list()

            # Select the edited employee in the list
            for i in range(self.emp_listbox.size()):
                if self.emp_listbox.get(i) == emp["name"]:
                    self.emp_listbox.selection_clear(0, tk.END)
                    self.emp_listbox.selection_set(i)
                    break

            dialog.destroy()

        # Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill="x", pady=(8, 0))
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side="right", padx=5)
        ttk.Button(btn_frame, text="Save", command=save_changes).pack(side="right", padx=5)

    def edit_employee_color(self):
        """Edit the display color for an employee name on the Schedule tab"""
        sel = self.emp_listbox.curselection()
        if not sel:
            self._show_employee_selection_warning()
            return

        idx = sel[0]
        # Get the employee name from the listbox
        emp_name = self.emp_listbox.get(idx)
        # Find the employee in the data by name
        emp = None
        for e in self.data["employees"]:
            if e.get("name") == emp_name:
                emp = e
                break

        if not emp:
            return

        # Get current color or use default
        current_color = emp.get("color", "#000000")

        # Create color picker dialog
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Edit Color for {emp_name}")
        dialog.transient(self.root)
        dialog.grab_set()

        # Set size and center the dialog
        self.center_dialog(dialog, width=600, height=600)

        # Main frame with padding
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill="both", expand=True)

        # Header
        ttk.Label(main_frame, text=f"Choose display color for {emp_name}",
                 font=("Segoe UI", 12, "bold")).pack(pady=(0, 20))

        # Current color display
        current_frame = tk.Frame(main_frame)
        current_frame.pack(fill="x", pady=(0, 20))

        ttk.Label(current_frame, text="Current Color:").pack(side="left")
        current_color_var = tk.StringVar(value=current_color)

        # Color preview
        color_preview = tk.Frame(current_frame, bg=current_color, width=50, height=30, relief="solid", bd=1)
        color_preview.pack(side="left", padx=(10, 0))
        color_preview.pack_propagate(False)

        # Color picker frame
        picker_frame = tk.Frame(main_frame)
        picker_frame.pack(fill="both", expand=True, pady=(0, 20))

        # Predefined colors
        ttk.Label(picker_frame, text="Choose a color:").pack(anchor="w", pady=(0, 10))

        # Color palette
        colors = [
            ["#ff4444", "#ff8800", "#ffdd00", "#88ff00", "#00ff44"],
            ["#00ffff", "#0088ff", "#4400ff", "#8800ff", "#ff00aa"],
            ["#ffffff", "#dddddd", "#999999", "#555555", "#000000"],
            ["#ffaaaa", "#ffccaa", "#ffffaa", "#ccffaa", "#aaffaa"],
            ["#aaffff", "#aaccff", "#ccaaff", "#ffaaff", "#ffaacc"]
        ]

        selected_color = tk.StringVar(value=current_color)

        def update_preview():
            color = selected_color.get()
            color_preview.configure(bg=color)
            current_color_var.set(color)

        # Create color grid
        for row, color_row in enumerate(colors):
            color_row_frame = tk.Frame(picker_frame)
            color_row_frame.pack(pady=2)

            for col, color in enumerate(color_row):
                def make_color_callback(c=color):
                    def callback():
                        selected_color.set(c)
                        update_preview()
                    return callback

                color_btn = tk.Button(color_row_frame, bg=color, width=4, height=2,
                                    relief="solid", bd=2, command=make_color_callback(color))
                color_btn.pack(side="left", padx=2)

        # Custom color entry
        custom_frame = tk.Frame(main_frame)
        custom_frame.pack(fill="x", pady=(10, 20))

        ttk.Label(custom_frame, text="Or enter hex color:").pack(side="left")
        custom_color_var = tk.StringVar()
        custom_entry = ttk.Entry(custom_frame, textvariable=custom_color_var, width=10)
        custom_entry.pack(side="left", padx=(10, 5))

        def apply_custom_color():
            custom_color = custom_color_var.get().strip()
            if custom_color.startswith('#') and len(custom_color) == 7:
                try:
                    # Validate hex color
                    int(custom_color[1:], 16)
                    selected_color.set(custom_color)
                    update_preview()
                    custom_color_var.set("")
                except ValueError:
                    messagebox.showerror("Invalid Color", "Please enter a valid hex color (e.g., #ff0000)")
            else:
                messagebox.showerror("Invalid Format", "Please enter color in hex format (e.g., #ff0000)")

        ttk.Button(custom_frame, text="Apply", command=apply_custom_color).pack(side="left")

        def save_color():
            new_color = selected_color.get()
            # Ensure employee has color field (for backward compatibility)
            if "color" not in emp:
                emp["color"] = "#000000"
            emp["color"] = new_color
            save_data(self.data)
            dialog.destroy()
            # Refresh the calendar to show new colors
            if hasattr(self, 'draw_calendar'):
                self.draw_calendar()

        def reset_to_black():
            selected_color.set("#000000")
            update_preview()

        # Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill="x")

        ttk.Button(btn_frame, text="Reset to Black", command=reset_to_black).pack(side="left")
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side="right", padx=(5, 0))
        ttk.Button(btn_frame, text="Save Color", command=save_color).pack(side="right", padx=(5, 0))

    def clear_employee_editor(self):
        for day, w in self.avail_widgets.items():
            w['var'].set(0)
            w['start_cb'].set("")
            w['end_cb'].set("")
            w['start_cb'].config(state='disabled')
            w['end_cb'].config(state='disabled')
        self.days_off_list.delete(0, tk.END)

    def get_employee_color(self, employee_name):
        """Get the custom color for an employee name, returns white if not found or colors are disabled"""
        # If colors are disabled, always return black
        if not getattr(self, 'show_employee_colors', True):
            return "#000000"

        for emp in self.data.get("employees", []):
            if emp.get("name") == employee_name:
                return emp.get("color", "#000000")
        return "#000000"  # Default black if employee not found

    def sort_shifts_by_start_time(self, shifts):
        """Sort shifts by their start time, earliest first"""
        def get_sort_time(shift):
            try:
                # Parse the time string and convert to minutes for proper sorting
                dt = datetime.strptime(shift['start'], TIME_FMT)
                return dt.hour * 60 + dt.minute  # Convert to minutes for easy comparison
            except ValueError:
                return 999999  # Put invalid times at the end

        return sorted(shifts, key=get_sort_time)

    def add_requested_day(self):
        sel = self.emp_listbox.curselection()
        if not sel:
            self._show_employee_selection_warning()
            return

        # Create dialog window
        dialog = tk.Toplevel(self.root)
        dialog.title("Request Time Off")
        dialog.transient(self.root)
        dialog.grab_set()  # Make dialog modal

        # Set size and center the dialog
        self.center_dialog(dialog, width=400, height=400)

        # Main frame with padding
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill="both", expand=True)

        # Request type selection
        ttk.Label(main_frame, text="Type of Request:", font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
        request_type = tk.StringVar(value="Single Full Day")
        type_frame = ttk.Frame(main_frame)
        type_frame.pack(fill="x", pady=(0, 10))
        type_cb = ttk.Combobox(type_frame, textvariable=request_type, state="readonly", width=30)
        type_cb['values'] = ["Single Full Day", "Partial Day", "Multiple Days"]
        type_cb.current(0)
        type_cb.pack(side="left")

        # Frames for different request types
        full_day_frame = ttk.LabelFrame(main_frame, text="Single Full Day", padding="5")
        partial_day_frame = ttk.LabelFrame(main_frame, text="Partial Day", padding="5")
        multi_day_frame = ttk.LabelFrame(main_frame, text="Multiple Days", padding="5")

        # Calendar style configuration
        style = ttk.Style()
        style.configure('Calendar.TFrame', background='white')

        # Full day widgets
        ttk.Label(full_day_frame, text="Date:").pack(anchor="w")
        full_day_cal = DateEntry(full_day_frame, width=15, background='white',
                               foreground='black', borderwidth=2, date_pattern='yyyy-mm-dd',
                               firstweekday='monday', showweeknumbers=False)
        full_day_cal.pack(anchor="w", pady=(0, 5))

        # Partial day widgets
        ttk.Label(partial_day_frame, text="Date:").pack(anchor="w")
        partial_day_cal = DateEntry(partial_day_frame, width=15, background='white',
                                  foreground='black', borderwidth=2, date_pattern='yyyy-mm-dd',
                                  firstweekday='monday', showweeknumbers=False)
        partial_day_cal.pack(anchor="w", pady=(0, 5))

        time_frame = ttk.Frame(partial_day_frame)
        time_frame.pack(fill="x", pady=5)

        # Generate initial time options (will be updated when date changes)
        def update_time_options():
            selected_date = partial_day_cal.get_date().strftime(DATE_FMT)
            store_hours = get_store_hours_for_date(selected_date, self.data.get("store_hours", {}),
                                                  self.data.get("store_modifications", {}))
            if store_hours:
                times = generate_times(store_hours[0], store_hours[1])
            else:
                times = generate_times("8:30 AM", "7:00 PM")  # Default fallback
            start_cb['values'] = times
            end_cb['values'] = times

        # Initial time generation using current date
        current_date = partial_day_cal.get_date().strftime(DATE_FMT)
        store_hours = get_store_hours_for_date(current_date, self.data.get("store_hours", {}),
                                              self.data.get("store_modifications", {}))
        if store_hours:
            times = generate_times(store_hours[0], store_hours[1])
        else:
            times = generate_times("8:30 AM", "7:00 PM")

        start_frame = ttk.Frame(time_frame)
        start_frame.pack(anchor="w", pady=2)
        ttk.Label(start_frame, text="Start Time:").pack(side="left")
        start_var = tk.StringVar()
        start_cb = ttk.Combobox(start_frame, textvariable=start_var, values=times, state="readonly", width=10)
        start_cb.pack(side="left", padx=(5, 0))

        end_frame = ttk.Frame(time_frame)
        end_frame.pack(anchor="w", pady=2)
        ttk.Label(end_frame, text="End Time:  ").pack(side="left")
        end_var = tk.StringVar()
        end_cb = ttk.Combobox(end_frame, textvariable=end_var, values=times, state="readonly", width=10)
        end_cb.pack(side="left", padx=(5, 0))

        # Bind date change event to update time options
        partial_day_cal.bind("<<DateEntrySelected>>", lambda e: update_time_options())

        # Multiple days widgets
        date_range_frame = ttk.Frame(multi_day_frame)
        date_range_frame.pack(fill="x", pady=5)

        # Start date
        start_date_frame = ttk.Frame(date_range_frame)
        start_date_frame.pack(anchor="w", pady=2)
        ttk.Label(start_date_frame, text="Start Date:").pack(side="left")
        start_date_cal = DateEntry(start_date_frame, width=15, background='white',
                                 foreground='black', borderwidth=2, date_pattern='yyyy-mm-dd',
                                 firstweekday='monday', showweeknumbers=False)
        start_date_cal.pack(side="left", padx=(5, 0))

        # End date
        end_date_frame = ttk.Frame(date_range_frame)
        end_date_frame.pack(anchor="w", pady=2)
        ttk.Label(end_date_frame, text="End Date:  ").pack(side="left")
        end_date_cal = DateEntry(end_date_frame, width=15, background='white',
                               foreground='black', borderwidth=2, date_pattern='yyyy-mm-dd',
                               firstweekday='monday', showweeknumbers=False)
        end_date_cal.pack(side="left", padx=(5, 0))

        def show_frame():
            # Hide all frames first
            full_day_frame.pack_forget()
            partial_day_frame.pack_forget()
            multi_day_frame.pack_forget()

            # Show the selected frame
            selection = request_type.get()
            if selection == "Single Full Day":
                full_day_frame.pack(fill="x", pady=10)
            elif selection == "Partial Day":
                partial_day_frame.pack(fill="x", pady=10)
            elif selection == "Multiple Days":
                multi_day_frame.pack(fill="x", pady=10)

        type_cb.bind('<<ComboboxSelected>>', lambda e: show_frame())

        # Show initial frame
        show_frame()

        def validate_and_save():
            try:
                # Get the current employee
                sel = self.emp_listbox.curselection()
                if not sel:
                    raise ValueError("No employee selected")
                emp_name = self.emp_listbox.get(sel[0])

                # Collect dates to add
                dates_to_add = []

                selection = request_type.get()
                if selection == "Single Full Day":
                    try:
                        date_obj = full_day_cal.get_date()
                    except Exception:
                        raise ValueError("Please select a valid date")
                    date_str = date_obj.strftime(DATE_FMT)
                    dates_to_add.append((date_str, "full"))

                elif selection == "Partial Day":
                    try:
                        date_obj = partial_day_cal.get_date()
                    except Exception:
                        raise ValueError("Please select a valid date")
                    date_str = date_obj.strftime(DATE_FMT)
                    start_time = start_var.get()
                    end_time = end_var.get()

                    if not all([start_time, end_time]):
                        raise ValueError("Please fill in all time fields")

                    try:
                        start_dt = datetime.strptime(start_time, TIME_FMT)
                        end_dt = datetime.strptime(end_time, TIME_FMT)
                    except Exception:
                        raise ValueError("Please select valid start and end times")

                    if end_dt <= start_dt:
                        raise ValueError("End time must be after start time")

                    dates_to_add.append((date_str, "partial", start_time, end_time))

                elif selection == "Multiple Days":
                    try:
                        start_date = start_date_cal.get_date()
                        end_date = end_date_cal.get_date()
                    except Exception:
                        raise ValueError("Please select valid start and end dates")

                    if end_date < start_date:
                        raise ValueError("End date must be after start date")

                    current = start_date
                    while current <= end_date:
                        dates_to_add.append((current.strftime(DATE_FMT), "full"))
                        current += timedelta(days=1)

                # Check for scheduling conflicts
                conflicts = self.check_time_off_conflicts(emp_name, dates_to_add)

                if conflicts:
                    if self.show_conflict_resolution_dialog(emp_name, conflicts):
                        add_time_off_to_list(dates_to_add)
                        self.mark_employee_dirty()
                        dialog.destroy()
                else:
                    add_time_off_to_list(dates_to_add)
                    self.mark_employee_dirty()
                    dialog.destroy()

            except ValueError as e:
                messagebox.showerror("Invalid Input", str(e))
            except Exception as e:
                messagebox.showerror("Error", f"An unexpected error occurred: {str(e)}")

        def add_time_off_to_list(dates_to_add):
            """Helper function to add time off requests to the list"""
            for date_info in dates_to_add:
                if len(date_info) == 2:  # Full day
                    date_str, _ = date_info
                    self.days_off_list.insert(tk.END, date_str)
                elif len(date_info) == 4:  # Partial day
                    date_str, _, start_time, end_time = date_info
                    formatted = f"{date_str} ({start_time} - {end_time})"
                    self.days_off_list.insert(tk.END, formatted)

        # Buttons frame
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill="x", pady=15)
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side="right", padx=5)
        ttk.Button(btn_frame, text="Save", command=validate_and_save).pack(side="right", padx=5)

    def remove_requested_day(self):
        sel = self.days_off_list.curselection()
        if not sel:
            return
        self.days_off_list.delete(sel[0])
        # Mark dirty after removing a requested day
        self.mark_employee_dirty()

    def check_time_off_conflicts(self, emp_name, dates_to_add):
        """Check if requested time off conflicts with existing shifts"""
        conflicts = []

        for date_info in dates_to_add:
            date_str = date_info[0]
            request_type = date_info[1]  # "full" or "partial"

            # Parse date to get month key
            try:
                date_obj = datetime.strptime(date_str, DATE_FMT)
                month_key = f"{date_obj.year}-{date_obj.month:02d}"

                # Check if there are shifts for this employee on this date
                schedule_data = self.data.get("schedule", {}).get(month_key, {})
                day_shifts = schedule_data.get(date_str, [])

                employee_shifts = [shift for shift in day_shifts if shift.get("employee") == emp_name]

                if employee_shifts:
                    for i, shift in enumerate(employee_shifts):
                        if request_type == "full":
                            # Full day off conflicts with any shift
                            conflicts.append({
                                "date": date_str,
                                "type": "full_day",
                                "shift": shift,
                                "shift_index": i,
                                "month_key": month_key
                            })
                        elif request_type == "partial" and len(date_info) == 4:
                            # Partial day - check time overlap
                            _, _, req_start, req_end = date_info
                            try:
                                req_start_dt = datetime.strptime(req_start, TIME_FMT)
                                req_end_dt = datetime.strptime(req_end, TIME_FMT)
                                shift_start_dt = datetime.strptime(shift.get("start", ""), TIME_FMT)
                                shift_end_dt = datetime.strptime(shift.get("end", ""), TIME_FMT)

                                # Check for time overlap
                                if (req_start_dt < shift_end_dt and req_end_dt > shift_start_dt):
                                    conflicts.append({
                                        "date": date_str,
                                        "type": "partial_day",
                                        "shift": shift,
                                        "shift_index": i,
                                        "month_key": month_key,
                                        "request_start": req_start,
                                        "request_end": req_end
                                    })
                            except (ValueError, TypeError):
                                # If time parsing fails, treat as potential conflict
                                conflicts.append({
                                    "date": date_str,
                                    "type": "partial_day",
                                    "shift": shift,
                                    "shift_index": i,
                                    "month_key": month_key,
                                    "request_start": req_start,
                                    "request_end": req_end
                                })

            except (ValueError, TypeError):
                continue

        return conflicts

    def show_conflict_resolution_dialog(self, emp_name, conflicts):
        """Show dialog to resolve scheduling conflicts"""
        # Create dialog window
        dialog = tk.Toplevel(self.root)
        dialog.title("Schedule Conflict Detected")
        dialog.transient(self.root)
        dialog.grab_set()

        # Set size and center the dialog
        self.center_dialog(dialog, width=1000, height=400)

        # Main frame with padding
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill="both", expand=True)

        # Header
        header = tk.Label(main_frame,
                         text=f"Schedule Conflict for {emp_name}",
                         font=("Segoe UI", 14, "bold"),
                         bg=self.colors['background'],
                         fg=self.colors['danger'])
        header.pack(pady=(0, 15))

        # Description
        conflict_count = len(conflicts)
        desc_text = f"Found {conflict_count} scheduling conflict(s). {emp_name} is scheduled to work on the requested day(s) off:"

        desc = tk.Label(main_frame,
                       text=desc_text,
                       font=("Segoe UI", 10),
                       bg=self.colors['background'],
                       fg=self.colors['text_primary'],
                       wraplength=550)
        desc.pack(pady=(0, 15))

        # Conflict details frame
        details_frame = tk.Frame(main_frame, bg=self.colors['surface'], relief='solid', bd=1)
        details_frame.pack(fill="both", expand=True, pady=(0, 20))

        # Scrollable text widget for conflicts
        text_frame = tk.Frame(details_frame)
        text_frame.pack(fill="both", expand=True, padx=10, pady=10)

        conflict_text = tk.Text(text_frame, height=6, width=70,
                               bg=self.colors['surface_alt'],
                               fg=self.colors['text_primary'],
                               font=("Segoe UI", 9),
                               wrap=tk.WORD,
                               relief='flat')

        scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=conflict_text.yview)
        conflict_text.configure(yscrollcommand=scrollbar.set)

        conflict_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Populate conflict details
        for i, conflict in enumerate(conflicts, 1):
            date_str = conflict["date"]
            shift = conflict["shift"]
            start_time = shift.get("start", "")
            end_time = shift.get("end", "")

            if conflict["type"] == "full_day":
                detail_text = f"{i}. {date_str}: Scheduled {start_time} - {end_time}\n"
            else:
                req_start = conflict.get("request_start", "")
                req_end = conflict.get("request_end", "")
                detail_text = f"{i}. {date_str}: Scheduled {start_time} - {end_time}, Requesting {req_start} - {req_end} off\n"

            conflict_text.insert(tk.END, detail_text)

        conflict_text.config(state=tk.DISABLED)

        # Options frame
        options_frame = tk.Frame(main_frame, bg=self.colors['background'])
        options_frame.pack(fill="x", pady=(0, 15))

        tk.Label(options_frame, text="What would you like to do?",
                font=("Segoe UI", 11, "bold"),
                bg=self.colors['background'],
                fg=self.colors['text_primary']).pack(anchor="w")

        # Buttons frame
        btn_frame = tk.Frame(main_frame, bg=self.colors['background'])
        btn_frame.pack(fill="x")

        result = {"proceed": False}

        def remove_shifts():
            """Remove conflicting shifts and proceed with time off request"""
            for conflict in conflicts:
                month_key = conflict["month_key"]
                date_str = conflict["date"]
                shift_index = conflict["shift_index"]

                # Remove the shift from schedule
                schedule_data = self.data.get("schedule", {}).get(month_key, {})
                day_shifts = schedule_data.get(date_str, [])

                if shift_index < len(day_shifts):
                    day_shifts.pop(shift_index)

                    # Clean up empty entries
                    if not day_shifts:
                        del schedule_data[date_str]
                    if not schedule_data:
                        del self.data["schedule"][month_key]

            # Save data and refresh calendar
            save_data(self.data)
            if hasattr(self, 'draw_calendar'):
                self.draw_calendar()

            result["proceed"] = True
            dialog.destroy()

        def reassign_shifts():
            """Open shift editor for reassignment"""
            dialog.destroy()

            # Navigate to the schedule tab
            self.notebook.select(1)  # Assuming schedule tab is index 1

            # Open day editor for the first conflict (user can handle others manually)
            first_conflict = conflicts[0]
            date_str = first_conflict["date"]
            month_key = first_conflict["month_key"]

            # Get all shifts for that day
            schedule_data = self.data.get("schedule", {}).get(month_key, {})
            day_shifts = schedule_data.get(date_str, [])

            # Open the day editor dialog
            self.open_day_editor_dialog(date_str, day_shifts)

            result["proceed"] = True

        def cancel_request():
            """Cancel the time off request"""
            result["proceed"] = False
            dialog.destroy()

        # Button styling
        remove_btn = self.create_modern_button(btn_frame, "Remove Conflicting Shifts",
                                             remove_shifts, 'danger')
        remove_btn.pack(side="left", padx=(0, 10))

        reassign_btn = self.create_modern_button(btn_frame, "Reassign Shifts to Others",
                                               reassign_shifts, 'primary')
        reassign_btn.pack(side="left", padx=(0, 10))

        cancel_btn = self.create_modern_button(btn_frame, "Cancel Request",
                                             cancel_request, 'secondary')
        cancel_btn.pack(side="right")

        # Wait for dialog to close
        dialog.wait_window()

        return result["proceed"]

    def add_store_modification(self):
        """Add a store hour modification (closure or modified hours) for a specific date"""
        # Create dialog window
        dialog = tk.Toplevel(self.root)
        dialog.title("Store Hour Modification")
        dialog.transient(self.root)
        dialog.grab_set()  # Make dialog modal

        # Set size and center the dialog
        self.center_dialog(dialog, width=450, height=500)

        # Main frame with padding
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill="both", expand=True)

        # Modification type selection
        ttk.Label(main_frame, text="Type of Modification:", font=("Arial", 10, "bold")).pack(anchor="w", pady=(0, 5))
        modification_type = tk.StringVar(value="full_closure")
        type_frame = ttk.Frame(main_frame)
        type_frame.pack(fill="x", pady=(0, 10))
        type_cb = ttk.Combobox(type_frame, textvariable=modification_type, state="readonly", width=30)
        type_cb['values'] = ["Store Closed (Full Day)", "Modified Hours"]
        type_cb.current(0)
        type_cb.pack(side="left")

        # Frames for different modification types
        closure_frame = ttk.LabelFrame(main_frame, text="Store Closure", padding="5")
        modified_hours_frame = ttk.LabelFrame(main_frame, text="Modified Hours", padding="5")

        # Calendar style configuration
        style = ttk.Style()
        style.configure('Calendar.TFrame', background='white')

        # Store closure widgets
        ttk.Label(closure_frame, text="Date:").pack(anchor="w")
        closure_cal = DateEntry(closure_frame, width=15, background='white',
                               foreground='black', borderwidth=2, date_pattern='yyyy-mm-dd',
                               firstweekday='monday', showweeknumbers=False)
        closure_cal.pack(anchor="w", pady=(0, 10))

        ttk.Label(closure_frame, text="Reason for Closure:").pack(anchor="w")
        closure_reason = tk.Text(closure_frame, height=4, width=40)
        closure_reason.pack(fill="x", pady=(0, 5))

        # Modified hours widgets
        ttk.Label(modified_hours_frame, text="Date:").pack(anchor="w")
        modified_cal = DateEntry(modified_hours_frame, width=15, background='white',
                                foreground='black', borderwidth=2, date_pattern='yyyy-mm-dd',
                                firstweekday='monday', showweeknumbers=False)
        modified_cal.pack(anchor="w", pady=(0, 10))

        # Time selection for modified hours
        time_frame = ttk.Frame(modified_hours_frame)
        time_frame.pack(fill="x", pady=5)

        # Generate time options
        times = generate_times("6:00 AM", "11:00 PM", 30)

        start_frame = ttk.Frame(time_frame)
        start_frame.pack(anchor="w", pady=2)
        ttk.Label(start_frame, text="Opening Time:").pack(side="left")
        start_var = tk.StringVar()
        start_cb = ttk.Combobox(start_frame, textvariable=start_var, values=times, state="readonly", width=10)
        start_cb.pack(side="left", padx=(5, 0))
        start_cb.set("8:30 AM")  # Default value

        end_frame = ttk.Frame(time_frame)
        end_frame.pack(anchor="w", pady=2)
        ttk.Label(end_frame, text="Closing Time:").pack(side="left")
        end_var = tk.StringVar()
        end_cb = ttk.Combobox(end_frame, textvariable=end_var, values=times, state="readonly", width=10)
        end_cb.pack(side="left", padx=(5, 0))
        end_cb.set("7:00 PM")  # Default value

        ttk.Label(modified_hours_frame, text="Reason for Modified Hours:").pack(anchor="w", pady=(10, 0))
        modified_reason = tk.Text(modified_hours_frame, height=3, width=40)
        modified_reason.pack(fill="x", pady=(0, 5))

        def show_frame():
            # Hide all frames first
            closure_frame.pack_forget()
            modified_hours_frame.pack_forget()

            # Show the selected frame
            selection = modification_type.get()
            if selection == "Store Closed (Full Day)":
                closure_frame.pack(fill="x", pady=10)
            elif selection == "Modified Hours":
                modified_hours_frame.pack(fill="x", pady=10)

        type_cb.bind('<<ComboboxSelected>>', lambda e: show_frame())

        # Show initial frame
        show_frame()

        def validate_and_save():
            try:
                selection = modification_type.get()

                if selection == "Store Closed (Full Day)":
                    date_str = closure_cal.get()
                    reason = closure_reason.get("1.0", tk.END).strip()

                    if not date_str:
                        raise ValueError("Please select a date")
                    if not reason:
                        raise ValueError("Please provide a reason for the closure")

                    # Validate date format
                    date_obj = datetime.strptime(date_str, DATE_FMT)

                    # Add store modification to data
                    if "store_modifications" not in self.data:
                        self.data["store_modifications"] = {}

                    self.data["store_modifications"][date_str] = {
                        "type": "closure",
                        "reason": reason,
                        "added_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }

                elif selection == "Modified Hours":
                    date_str = modified_cal.get()
                    start_time = start_var.get()
                    end_time = end_var.get()
                    reason = modified_reason.get("1.0", tk.END).strip()

                    if not all([date_str, start_time, end_time]):
                        raise ValueError("Please fill in all fields")
                    if not reason:
                        raise ValueError("Please provide a reason for the modified hours")

                    # Validate date and times
                    date_obj = datetime.strptime(date_str, DATE_FMT)
                    start_dt = datetime.strptime(start_time, TIME_FMT)
                    end_dt = datetime.strptime(end_time, TIME_FMT)

                    if end_dt <= start_dt:
                        raise ValueError("Closing time must be after opening time")

                    # Add store modification to data
                    if "store_modifications" not in self.data:
                        self.data["store_modifications"] = {}

                    self.data["store_modifications"][date_str] = {
                        "type": "modified_hours",
                        "opening_time": start_time,
                        "closing_time": end_time,
                        "reason": reason,
                        "added_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }

                # Save data
                save_data(self.data)

                # Refresh calendar if it exists
                if hasattr(self, 'draw_calendar'):
                    self.draw_calendar()

                # Show success message
                date_formatted = date_obj.strftime("%B %d, %Y")
                if selection == "Store Closed (Full Day)":
                    messagebox.showinfo("Success", f"Store closure added for {date_formatted}")
                else:
                    messagebox.showinfo("Success", f"Modified hours added for {date_formatted}")

                dialog.destroy()

            except ValueError as e:
                messagebox.showerror("Invalid Input", str(e))
            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {str(e)}")

        # Buttons frame
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill="x", pady=15)
        ttk.Button(btn_frame, text="Cancel", command=dialog.destroy).pack(side="right", padx=5)
        ttk.Button(btn_frame, text="Save", command=validate_and_save).pack(side="right", padx=5)

    def undo_store_modification(self, date_str):
        """Remove store hour modification for a specific date and revert to normal store hours"""
        try:
            # Check if there's a modification for this date
            store_modifications = self.data.get("store_modifications", {})
            if date_str not in store_modifications:
                messagebox.showinfo("No Modification", "No store hour modification found for this date.")
                return

            # Get modification info for confirmation
            modification = store_modifications[date_str]
            mod_type = modification["type"]
            reason = modification.get("reason", "")

            # Parse date for display
            try:
                date_obj = datetime.strptime(date_str, DATE_FMT)
                date_formatted = date_obj.strftime("%B %d, %Y")  # e.g., "October 28, 2025"
                day_name = date_obj.strftime("%A")  # e.g., "Tuesday"
            except Exception:
                date_formatted = date_str
                day_name = "Unknown"

            # Create confirmation message based on modification type
            if mod_type == "closure":
                message = f"Remove store closure for {date_formatted} ({day_name})?\n\nReason: {reason}\n\nThe store will revert to normal {day_name} hours."
                title = "Remove Store Closure"
            else:  # modified_hours
                opening_time = modification.get("opening_time", "Unknown")
                closing_time = modification.get("closing_time", "Unknown")
                message = f"Remove modified hours for {date_formatted} ({day_name})?\n\nCurrent: {opening_time} - {closing_time}\nReason: {reason}\n\nThe store will revert to normal {day_name} hours."
                title = "Remove Modified Hours"

            # Ask for confirmation
            if not messagebox.askyesno(title, message):
                return

            # Remove the modification
            del self.data["store_modifications"][date_str]

            # Clean up empty store_modifications dict if needed
            if not self.data["store_modifications"]:
                del self.data["store_modifications"]

            # Save data
            save_data(self.data)

            # Refresh calendar to update colors
            if hasattr(self, 'draw_calendar'):
                self.draw_calendar()

            # Show success message
            success_msg = f"Store modification removed for {date_formatted}.\nThe day now uses normal {day_name} hours."
            messagebox.showinfo("Modification Removed", success_msg)

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while removing the modification: {str(e)}")

    def save_employee_changes(self, silent=False):
        sel = self.emp_listbox.curselection()
        if not sel:
            if not silent:
                self._show_employee_selection_warning()
            return False
        idx = sel[0]
        # Get the employee name from the listbox
        emp_name = self.emp_listbox.get(idx)
        # Find the employee in the data by name
        emp = None
        for e in self.data["employees"]:
            if e.get("name") == emp_name:
                emp = e
                break

        if not emp:
            if not silent:
                messagebox.showerror("Error", "Employee not found.")
            return False

        # Availability parsing
        for day, w in self.avail_widgets.items():
            if w['var'].get():
                start = w['start_var'].get().strip()
                end = w['end_var'].get().strip()
                if not start or not end:
                    if not silent:
                        messagebox.showerror("Invalid", f"Please select start and end times for {day.capitalize()} or uncheck availability.")
                    return False
                # validate times and order
                try:
                    s_dt = datetime.strptime(start, TIME_FMT)
                    e_dt = datetime.strptime(end, TIME_FMT)
                    if e_dt <= s_dt:
                        if not silent:
                            messagebox.showerror("Invalid", f"End time must be after start time for {day.capitalize()}.")
                        return False
                    emp["availability"][day] = [s_dt.strftime(TIME_FMT), e_dt.strftime(TIME_FMT)]
                except Exception:
                    if not silent:
                        messagebox.showerror("Invalid", f"Invalid time selection for {day.capitalize()}.")
                    return False
            else:
                emp["availability"][day] = ["off"]
        # requested days off - handle both full days and partial days
        requested_off = []
        for i in range(self.days_off_list.size()):
            time_off = self.days_off_list.get(i)
            # Check if it's a partial day entry
            if "(" in time_off:  # Format: YYYY-MM-DD (HH:MM AM - HH:MM PM)
                date_part = time_off.split(" (")[0]
                time_part = time_off.split(" (")[1].rstrip(")")
                requested_off.append({
                    "date": date_part,
                    "type": "partial",
                    "times": time_part
                })
            else:  # Full day entry
                requested_off.append({
                    "date": time_off,
                    "type": "full"
                })

        emp["requested_days_off"] = requested_off
        save_data(self.data)
        # Update status indicator
        if silent:
            # Mark clean and briefly show Saved status
            self._employee_dirty = False
            try:
                self.save_indicator.config(text='✓ Saved')
                # Clear message after a short delay
                self.root.after(1200, lambda: self.save_indicator.config(text=''))
            except Exception:
                pass
        else:
            messagebox.showinfo("Saved", f"Saved changes for {emp['name']}")
            # Clear dirty flag after successful save
            self.clear_employee_dirty()
        if hasattr(self, 'draw_calendar'):
            self.draw_calendar()
        # Clear any pending timer
        self._auto_save_timer = None
        return True

    def open_day_editor(self, day_str):
        day_dt = datetime.strptime(day_str, DATE_FMT).date()
        day_name = day_dt.strftime("%A").lower()
        store_hours = self.data.get("store_hours", {})
        if store_hours.get(day_name) is None:
            messagebox.showinfo("Closed", f"Store is closed on {day_dt.strftime('%A')}. Cannot schedule.")
            return

        # Store current tab index before opening dialog
        current_tab = self.notebook.select()
        # Mark that a modal dialog is open to help guard resize flows if needed
        self._dialog_open = True

        win = tk.Toplevel(self.root)
        win.title(f"Edit Shifts for {day_str}")
        win.transient(self.root)
        win.grab_set()  # Make dialog modal - must be closed properly

        # Set size and center the dialog
        self.center_dialog(win, width=420, height=400)

        # Bind window close event to restore tab selection
        def _restore_tab_later():
            try:
                if current_tab:
                    self.notebook.select(current_tab)
                    self.root.focus_force()
            except Exception:
                pass

        def on_close():
            # Close the dialog and restore tab after a short delay so any pending
            # resize/redraw cycles complete first
            try:
                win.grab_release()
            except Exception:
                pass
            try:
                win.destroy()
            except Exception:
                pass
            self._dialog_open = False
            self.root.after(120, _restore_tab_later)

        win.protocol("WM_DELETE_WINDOW", on_close)

        # Existing shifts listbox
        tk.Label(win, text=f"Shifts on {day_str}", font=("Arial", 12, "bold")).pack(pady=6)
        shifts_frame = tk.Frame(win)
        shifts_frame.pack(fill="both", padx=8)
        shifts_listbox = tk.Listbox(shifts_frame, width=60, height=8)
        shifts_listbox.pack(side="left", fill="both", expand=True)
        scrollbar = tk.Scrollbar(shifts_frame, orient="vertical", command=shifts_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        shifts_listbox.config(yscrollcommand=scrollbar.set)

        month_key = f"{day_dt.year}-{day_dt.month:02d}"
        month_schedule = self.data.get("schedule", {}).get(month_key, {})
        day_shifts = month_schedule.get(day_str, [])

        for s in day_shifts:
            shifts_listbox.insert(tk.END, f"{s['employee']} | {s['start']} - {s['end']}")

        # Add/Edit area with status indicators
        form = tk.Frame(win, pady=8)
        form.pack(fill="x", padx=8)

        # Status indicator style
        def create_status_label():
            return tk.Label(form, text="", fg="red", width=30, anchor="w")

        # Employee row with status
        tk.Label(form, text="Employee:").grid(row=0, column=0, sticky="e", padx=4, pady=4)
        employees = []
        for e in self.data.get("employees", []):
            disp = ((e.get("firstName", "") + " " + e.get("lastName", "")).strip())
            if disp:
                employees.append(disp)
            else:
                employees.append(e.get("name", ""))
        # Sort employees alphabetically (case-insensitive)
        employees.sort(key=str.lower)
        emp_var = tk.StringVar()
        emp_cb = ttk.Combobox(form, textvariable=emp_var, values=employees, state="readonly")
        emp_cb.grid(row=0, column=1, padx=4, pady=4)
        emp_status = create_status_label()
        emp_status.grid(row=0, column=2, padx=4, pady=4)

        # Generate time options based on store hours for that day
        store_hours = self.data.get("store_hours", {})
        store_range = store_hours[day_name]  # tuple or None handled above
        times = generate_times(store_range[0], store_range[1])

        # Start time row with status
        tk.Label(form, text="Start:").grid(row=1, column=0, sticky="e", padx=4, pady=4)
        start_var = tk.StringVar()
        start_cb = ttk.Combobox(form, textvariable=start_var, values=times, state="readonly")
        start_cb.grid(row=1, column=1, padx=4, pady=4)
        start_status = create_status_label()
        start_status.grid(row=1, column=2, padx=4, pady=4)

        # End time row with status
        tk.Label(form, text="End:").grid(row=2, column=0, sticky="e", padx=4, pady=4)
        end_var = tk.StringVar()
        end_cb = ttk.Combobox(form, textvariable=end_var, values=times, state="readonly")
        end_cb.grid(row=2, column=1, padx=4, pady=4)
        end_status = create_status_label()
        end_status.grid(row=2, column=2, padx=4, pady=4)

        def check_conflicts(*args):
            emp_name = emp_var.get()
            start = start_var.get()
            end = end_var.get()

            # Create custom styles for valid/invalid states
            style = ttk.Style()
            style.configure("Valid.TCombobox", fieldbackground="white")
            style.configure("Invalid.TCombobox", fieldbackground="#ffe6e6")

            # Reset all to valid state
            emp_cb.configure(style="Valid.TCombobox")
            start_cb.configure(style="Valid.TCombobox")
            end_cb.configure(style="Valid.TCombobox")
            emp_status.config(text="")
            start_status.config(text="")
            end_status.config(text="")

            if not emp_name:
                return

            # Get employee data
            emp_data = self.find_employee_by_display(emp_name)
            if not emp_data:
                return

            has_conflicts = False

            # Check if employee already has ANY shift on this day
            month_key = f"{day_dt.year}-{day_dt.month:02d}"
            day_shifts_list = self.data.get("schedule", {}).get(month_key, {}).get(day_str, [])
            employee_already_scheduled = any(shift["employee"] == emp_name for shift in day_shifts_list)

            if employee_already_scheduled:
                emp_status.config(text="⚠ Already assigned to this day")
                emp_cb.configure(style="Invalid.TCombobox")
                has_conflicts = True

            # Check requested days off (supports new dict-format and legacy strings)
            def _time_overlap(a_start, a_end, b_start, b_end):
                return not (a_end <= b_start or a_start >= b_end)

            rd_list = emp_data.get("requested_days_off", [])
            for req in rd_list:
                # New structured format
                if isinstance(req, dict):
                    rtype = req.get("type")
                    rdate = req.get("date")
                    if rtype == "full" and rdate == day_str:
                        emp_status.config(text="⚠ Requested this day off")
                        emp_cb.configure(style="Invalid.TCombobox")
                        has_conflicts = True
                        break
                    if rtype == "partial" and rdate == day_str:
                        # times stored like "HH:MM AM - HH:MM PM"
                        times = req.get("times", "")
                        parts = [p.strip() for p in times.split("-")]
                        if len(parts) == 2:
                            try:
                                r_start = datetime.strptime(parts[0], TIME_FMT)
                                r_end = datetime.strptime(parts[1], TIME_FMT)
                                # if no start/end selected yet, indicate partial-day request
                                if not start and not end:
                                    emp_status.config(text="⚠ Requested partial day off")
                                    emp_cb.configure(style="Invalid.TCombobox")
                                    has_conflicts = True
                                    break
                                # if both selected, check overlap
                                if start and end:
                                    s_dt = datetime.strptime(start, TIME_FMT)
                                    e_dt = datetime.strptime(end, TIME_FMT)
                                    if _time_overlap(s_dt, e_dt, r_start, r_end):
                                        emp_status.config(text="⚠ Requested partial day off (overlaps)")
                                        start_cb.configure(style="Invalid.TCombobox")
                                        end_cb.configure(style="Invalid.TCombobox")
                                        has_conflicts = True
                                        break
                            except Exception:
                                pass
                else:
                    # legacy string format
                    if req == day_str:
                        emp_status.config(text="⚠ Requested this day off")
                        emp_cb.configure(style="Invalid.TCombobox")
                        has_conflicts = True
                        break

            # Check availability
            availability = emp_data.get("availability", {}).get(day_name, ["off"])
            if availability == ["off"]:
                emp_status.config(text="⚠ Not available this day")
                emp_cb.configure(style="Invalid.TCombobox")
                has_conflicts = True
            elif start or end:  # Only check times if they're selected
                try:
                    avail_start = datetime.strptime(availability[0], TIME_FMT)
                    avail_end = datetime.strptime(availability[1], TIME_FMT)

                    if start:
                        s_dt = datetime.strptime(start, TIME_FMT)
                        if s_dt < avail_start:
                            start_status.config(text="⚠ Before availability start")
                            start_cb.configure(style="Invalid.TCombobox")
                            has_conflicts = True

                    if end:
                        e_dt = datetime.strptime(end, TIME_FMT)
                        if e_dt > avail_end:
                            end_status.config(text="⚠ After availability end")
                            end_cb.configure(style="Invalid.TCombobox")
                            has_conflicts = True

                        # Check if start and end are both selected and if end is before or equal to start
                        if start and e_dt <= datetime.strptime(start, TIME_FMT):
                            end_status.config(text="⚠ Must be after start time")
                            end_cb.configure(style="Invalid.TCombobox")
                            has_conflicts = True

                except Exception:
                    pass

            # Check for overlapping shifts if we have both start and end times
            if start and end and emp_name:
                try:
                    s_dt = datetime.strptime(start, TIME_FMT)
                    e_dt = datetime.strptime(end, TIME_FMT)
                    month_key = f"{day_dt.year}-{day_dt.month:02d}"
                    shifts = self.data.get("schedule", {}).get(month_key, {}).get(day_str, [])

                    for shift in shifts:
                        if shift["employee"] == emp_name:
                            shift_start = datetime.strptime(shift["start"], TIME_FMT)
                            shift_end = datetime.strptime(shift["end"], TIME_FMT)
                            if not (e_dt <= shift_start or s_dt >= shift_end):
                                emp_status.config(text="⚠ Overlaps with existing shift")
                                start_cb.configure(style="Invalid.TCombobox")
                                end_cb.configure(style="Invalid.TCombobox")
                                has_conflicts = True
                except Exception:
                    pass

        # Bind change events
        emp_var.trace_add("write", check_conflicts)
        start_var.trace_add("write", check_conflicts)
        end_var.trace_add("write", check_conflicts)

        def add_shift():
            emp_name = emp_var.get()
            start = start_var.get()
            end = end_var.get()

            if not emp_name or not start or not end:
                messagebox.showwarning("Missing", "Select employee, start, and end times.")
                return

            # Use comprehensive validation
            is_valid, conflicts = self.validate_shift_scheduling(
                emp_name, day_str, start, end, show_dialog=True)

            if not is_valid:
                return  # User chose not to proceed or validation failed

            # All checks passed -> add shift
            month_key = f"{day_dt.year}-{day_dt.month:02d}"
            if "schedule" not in self.data:
                self.data["schedule"] = {}
            if month_key not in self.data["schedule"]:
                self.data["schedule"][month_key] = {}
            new_shift = {
                "employee": emp_name,
                "start": start,
                "end": end
            }
            if conflicts:
                new_shift["schedule_conflict"] = True
            self.data["schedule"][month_key].setdefault(day_str, []).append(new_shift)
            save_data(self.data)
            # refresh UI
            shifts_listbox.insert(tk.END, f"{emp_name} | {start} - {end}")
            self.draw_calendar()
            messagebox.showinfo("Added", "Shift added.")
            # optionally clear selections
            emp_cb.set("")
            start_cb.set("")
            end_cb.set("")

        def remove_selected_shift():
            sel = shifts_listbox.curselection()
            if not sel:
                return
            idx = sel[0]
            # remove from data
            month_key = f"{day_dt.year}-{day_dt.month:02d}"
            if month_key in self.data.get("schedule", {}) and day_str in self.data["schedule"][month_key]:
                try:
                    removed = self.data["schedule"][month_key][day_str].pop(idx)
                except IndexError:
                    return
                if not self.data["schedule"][month_key][day_str]:
                    # remove empty day entry
                    del self.data["schedule"][month_key][day_str]
                save_data(self.data)
                shifts_listbox.delete(idx)
                self.draw_calendar()
                messagebox.showinfo("Removed", f"Removed shift for {removed['employee']}")

        # Buttons
        btn_frame = tk.Frame(win, pady=8)
        btn_frame.pack()
        tk.Button(btn_frame, text="Add Shift", command=add_shift).grid(row=0, column=0, padx=6)
        tk.Button(btn_frame, text="Remove Selected Shift", command=remove_selected_shift).grid(row=0, column=1, padx=6)
        tk.Button(btn_frame, text="Close", command=on_close).grid(row=0, column=2, padx=6)
