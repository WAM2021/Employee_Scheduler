"""Schedule and appearance preference UI helpers."""
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

from scheduler_data import TIME_FMT, generate_times, save_data

class PreferencesUIMixin:
    def update_ui_sizes_optimized(self):
        """Optimized UI size updates that don't recreate widgets"""
        try:
            # Only clear cache if window size changed significantly (optimization)
            current_size = (self.root.winfo_width(), self.root.winfo_height())
            cache_key = (current_size[0] // 25, current_size[1] // 25)

            # Check if we need to recalculate fonts (significant size change)
            need_font_update = (not hasattr(self, '_last_cache_key') or
                               self._last_cache_key != cache_key)

            if need_font_update:
                self._last_cache_key = cache_key

                base_font_size = self.calculate_font_size()
                header_font_size = min(base_font_size + 2, self.max_font_size)
                shift_font_size = max(int(base_font_size * 0.8), self.min_font_size)
                icon_font_size = int(min(base_font_size * 1.2, 18))

                # Cache font configurations
                normal_font = ("Arial", base_font_size)
                bold_font = ("Arial", base_font_size, "bold")
                header_font = ("Arial", header_font_size, "bold")
                shift_font = ("Arial", shift_font_size)
                icon_font = ("Arial", icon_font_size)

                # Update calendar elements without full redraw (intelligent update)
                if hasattr(self, 'calendar_frame') and self.calendar_frame.winfo_exists():
                    self._skip_calendar_rebuild = True
                    try:
                        self.update_calendar_fonts(header_font, normal_font, shift_font, icon_font)
                    finally:
                        self._skip_calendar_rebuild = False
                else:
                    # Calendar doesn't exist yet, this is normal during startup
                    pass

                # Update other UI elements
                self.update_other_ui_fonts(normal_font, header_font)

        except Exception as e:
            # DEBUG: UI size update error
            pass  # Silently handle UI sizing errors

    def update_calendar_fonts(self, header_font, normal_font, shift_font, icon_font):
        """Update calendar fonts without recreating the calendar"""
        if not hasattr(self, 'calendar_frame') or not self.calendar_frame.winfo_exists():
            return

        try:
            # Update month label
            if hasattr(self, 'month_label'):
                self.month_label.configure(font=header_font)

            # Update navigation buttons
            for btn in [getattr(self, 'prev_btn', None), getattr(self, 'next_btn', None)]:
                if btn and hasattr(btn, 'configure'):
                    btn.configure(font=normal_font)

            # Update day number labels directly
            self.update_day_number_fonts(normal_font)

            # Update calendar cells efficiently
            for cell in self.calendar_frame.winfo_children():
                self.update_cell_fonts_recursive(cell, header_font, normal_font, shift_font, icon_font)
                # Also update any hover managers in the cell
                self.update_hover_manager_fonts(cell)

        except Exception as e:
            print(f"Error updating calendar fonts: {e}")

    def update_day_number_fonts(self, normal_font):
        """Update day number fonts directly"""
        try:
            if hasattr(self, 'day_labels'):
                base_size = normal_font[1] if isinstance(normal_font, tuple) else 12
                day_font = ("Arial", max(base_size - 3, 6), "bold")  # Much smaller day numbers

                for day_label in self.day_labels:
                    if day_label and hasattr(day_label, 'configure') and day_label.winfo_exists():
                        day_label.configure(font=day_font)
        except Exception as e:
            pass  # Skip any errors

    def update_hover_manager_fonts(self, cell):
        """Update fonts for hover manager icons in a calendar cell"""
        try:
            # Look for stored hover manager reference
            if hasattr(cell, '_hover_mgr'):
                hover_mgr = cell._hover_mgr
                if hover_mgr and hasattr(hover_mgr, 'update_icon_sizes'):
                    hover_mgr.update_icon_sizes(self)
        except:
            pass  # Skip any errors

    def update_cell_fonts_recursive(self, widget, header_font, normal_font, shift_font, icon_font):
        """Recursively update fonts in calendar cells"""
        try:
            if isinstance(widget, tk.Label):
                text = widget.cget("text")
                current_font = widget.cget("font")

                # Determine appropriate font based on label content and current font
                if text and text.strip().isdigit():  # Day numbers (pure digits)
                    # Day numbers should be bold and much smaller
                    base_size = normal_font[1] if isinstance(normal_font, tuple) else normal_font
                    day_font = ("Arial", max(base_size - 3, 6), "bold")  # Much smaller day numbers
                    widget.configure(font=day_font)
                elif text in ["✏️", "📋", "🗑️"]:  # Action icons
                    widget.configure(font=icon_font)
                elif text and "(" in text and "-" in text:  # Shift labels (contain time)
                    # Check if this label has custom dynamic font sizing
                    if hasattr(widget, '_custom_font_size') and widget._custom_font_size:
                        # This label uses custom dynamic sizing - don't override it
                        if hasattr(widget, '_dynamic_font'):
                            widget.configure(font=widget._dynamic_font)
                    else:
                        # Use standard shift font for labels without custom sizing
                        widget.configure(font=shift_font)
                elif text and len(text.strip()) <= 2 and text.strip():  # Very short labels (might be day numbers)
                    # Check if it's in a header-like position (likely a day number)
                    parent = widget.master
                    if parent and hasattr(parent, 'grid_info'):
                        grid_info = widget.grid_info() or widget.pack_info()
                        # If it's packed to the left or has grid row 0, it's likely a day number
                        if (grid_info and
                            ((hasattr(widget, 'pack_info') and widget.pack_info().get('side') == 'left') or
                             (hasattr(widget, 'grid_info') and widget.grid_info().get('row') == 0))):
                            base_size = normal_font[1] if isinstance(normal_font, tuple) else normal_font
                            day_font = ("Arial", max(base_size - 3, 6), "bold")  # Much smaller day numbers
                            widget.configure(font=day_font)
                        else:
                            widget.configure(font=normal_font)
                    else:
                        # Check if current font is bold (likely a day number)
                        if isinstance(current_font, tuple) and len(current_font) > 2 and "bold" in str(current_font):
                            base_size = normal_font[1] if isinstance(normal_font, tuple) else normal_font
                            day_font = ("Arial", max(base_size - 3, 6), "bold")  # Much smaller day numbers
                            widget.configure(font=day_font)
                        else:
                            widget.configure(font=normal_font)
                else:  # Other labels
                    widget.configure(font=normal_font)

            # Recursively update children
            if hasattr(widget, 'winfo_children'):
                for child in widget.winfo_children():
                    self.update_cell_fonts_recursive(child, header_font, normal_font, shift_font, icon_font)

        except Exception as e:
            pass  # Skip any problematic widgets

    def update_other_ui_fonts(self, normal_font, header_font):
        """Update fonts for non-calendar UI elements"""
        try:
            # Update employee tab elements
            self.update_employee_tab_fonts(normal_font, header_font)

            # Update store hours tab elements
            self.update_store_hours_tab_fonts(normal_font, header_font)

            # Update other buttons throughout the app
            for attr_name in dir(self):
                attr = getattr(self, attr_name)
                if (isinstance(attr, tk.Button) and
                    hasattr(attr, 'winfo_exists') and
                    attr.winfo_exists()):
                    try:
                        attr.configure(font=normal_font)
                    except:
                        pass

        except Exception as e:
            pass

    def update_employee_tab_fonts(self, normal_font, header_font):
        """Update all fonts in the employee tab"""
        try:
            if not hasattr(self, 'employee_tab_widgets'):
                return

            # Update headers
            for widget in self.employee_tab_widgets['headers']:
                if widget and hasattr(widget, 'configure') and widget.winfo_exists():
                    widget.configure(font=header_font)

            # Update labels
            for widget in self.employee_tab_widgets['labels']:
                if widget and hasattr(widget, 'configure') and widget.winfo_exists():
                    widget.configure(font=normal_font)

            # Update buttons
            for widget in self.employee_tab_widgets['buttons']:
                if widget and hasattr(widget, 'configure') and widget.winfo_exists():
                    widget.configure(font=normal_font)

            # Update listboxes
            if (self.employee_tab_widgets['listbox'] and
                hasattr(self.employee_tab_widgets['listbox'], 'configure') and
                self.employee_tab_widgets['listbox'].winfo_exists()):
                self.employee_tab_widgets['listbox'].configure(font=normal_font)

            # Update the days off listbox
            if hasattr(self, 'days_off_list') and self.days_off_list.winfo_exists():
                self.days_off_list.configure(font=normal_font)

            # Update availability widgets (checkboxes and labels)
            if hasattr(self, 'avail_widgets'):
                base_font_size = self.calculate_font_size()
                checkbox_font = ("Segoe UI", base_font_size + 1)
                label_font = ("Segoe UI", base_font_size + 1)

                for day, widgets in self.avail_widgets.items():
                    try:
                        # Update checkbox
                        if widgets.get('checkbutton') and widgets['checkbutton'].winfo_exists():
                            widgets['checkbutton'].configure(font=checkbox_font)

                        # Update start and end labels
                        if widgets.get('start_label') and widgets['start_label'].winfo_exists():
                            widgets['start_label'].configure(font=label_font)
                        if widgets.get('end_label') and widgets['end_label'].winfo_exists():
                            widgets['end_label'].configure(font=label_font)

                        # Update comboboxes
                        if widgets.get('start_cb') and widgets['start_cb'].winfo_exists():
                            widgets['start_cb'].configure(font=normal_font)
                        if widgets.get('end_cb') and widgets['end_cb'].winfo_exists():
                            widgets['end_cb'].configure(font=normal_font)
                    except Exception:
                        continue

        except Exception as e:
            pass

    def update_store_hours_tab_fonts(self, normal_font, header_font):
        """Update all fonts in the store hours tab with responsive sizing"""
        try:
            if not hasattr(self, 'store_hours_tab_widgets'):
                return

            # Calculate responsive font sizes based on window size
            base_font_size = self.calculate_font_size()

            # Create responsive font sizes (similar to availability section)
            normal_responsive = ("Segoe UI", base_font_size + 1)  # Slightly larger for readability
            header_responsive = ("Segoe UI", min(base_font_size + 3, self.max_font_size), "bold")
            small_responsive = ("Segoe UI", max(base_font_size - 1, self.min_font_size))

            # Update column widths based on font size before updating fonts
            self._update_store_hours_column_widths(base_font_size)

            # Update headers (titles, day headers, etc.)
            for widget in self.store_hours_tab_widgets['headers']:
                if widget and hasattr(widget, 'configure') and widget.winfo_exists():
                    widget.configure(font=header_responsive)

            # Update labels (instructions, day labels, etc.)
            for widget in self.store_hours_tab_widgets['labels']:
                if widget and hasattr(widget, 'configure') and widget.winfo_exists():
                    widget.configure(font=normal_responsive)

            # Update store hours widgets with responsive fonts
            if hasattr(self, 'store_hours_widgets'):
                for day, widgets in self.store_hours_widgets.items():
                    # Update comboboxes
                    if 'start_cb' in widgets and widgets['start_cb'].winfo_exists():
                        widgets['start_cb'].configure(font=normal_responsive)
                    if 'end_cb' in widgets and widgets['end_cb'].winfo_exists():
                        widgets['end_cb'].configure(font=normal_responsive)

            # Update any checkboxes and additional labels in the hours tile
            if hasattr(self, 'hours_container'):
                for child in self.hours_container.winfo_children():
                    self._update_widget_fonts_recursive(child, normal_responsive, small_responsive)

        except Exception as e:
            pass  # Silently handle any font update errors

    def _update_widget_fonts_recursive(self, widget, normal_font, small_font):
        """Recursively update fonts for widgets in the store hours tab"""
        try:
            widget_class = widget.winfo_class()

            if widget_class == 'Checkbutton':
                widget.configure(font=normal_font)
            elif widget_class == 'Label' and widget not in self.store_hours_tab_widgets.get('headers', []):
                # Use small font for auto-save indicator and similar small text
                current_text = widget.cget('text')
                if 'save' in current_text.lower() or 'changes' in current_text.lower():
                    widget.configure(font=small_font)
                else:
                    widget.configure(font=normal_font)

            # Recursively update children
            for child in widget.winfo_children():
                self._update_widget_fonts_recursive(child, normal_font, small_font)

        except Exception:
            pass  # Skip widgets that can't be updated

        except Exception as e:
            pass

    def _update_store_hours_column_widths(self, base_font_size):
        """Update column minimum widths based on current font size"""
        try:
            if not hasattr(self, 'hours_frame') or not self.hours_frame.winfo_exists():
                return

            # Calculate dynamic column widths based on font size
            # Base widths are scaled by font size factor
            font_factor = base_font_size / 12.0  # 12 is our base font size reference

            day_width = int(120 * font_factor)      # Day column - scales with font
            open_width = int(80 * font_factor)      # Open checkbox - scales moderately
            start_label_width = int(60 * font_factor)   # "Start:" label
            combobox_width = int(120 * font_factor)     # Combobox columns
            end_label_width = int(60 * font_factor)     # "End:" label

            # Update the main hours frame column configuration
            self.hours_frame.grid_columnconfigure(0, weight=1, minsize=day_width)
            self.hours_frame.grid_columnconfigure(1, weight=0, minsize=open_width)
            self.hours_frame.grid_columnconfigure(2, weight=0, minsize=start_label_width)
            self.hours_frame.grid_columnconfigure(3, weight=0, minsize=combobox_width)
            self.hours_frame.grid_columnconfigure(4, weight=0, minsize=end_label_width)
            self.hours_frame.grid_columnconfigure(5, weight=0, minsize=combobox_width)

            # Update all day row frames to match
            if hasattr(self, 'store_hours_widgets'):
                for day in self.store_hours_widgets.keys():
                    # Find the day row frame
                    for child in self.hours_frame.winfo_children():
                        if hasattr(child, 'winfo_class') and child.winfo_class() == 'Frame':
                            # Update day row frame columns
                            try:
                                child.grid_columnconfigure(0, weight=1, minsize=day_width)
                                child.grid_columnconfigure(1, weight=0, minsize=open_width)
                                child.grid_columnconfigure(2, weight=0, minsize=start_label_width)
                                child.grid_columnconfigure(3, weight=0, minsize=combobox_width)
                                child.grid_columnconfigure(4, weight=0, minsize=end_label_width)
                                child.grid_columnconfigure(5, weight=0, minsize=combobox_width)
                            except:
                                pass

        except Exception:
            pass  # Silently handle column width update errors

    def setup_store_hours_tab(self):
        """Setup the Store Hours tab for managing store hours"""
        # Set tab background
        self.store_hours_tab.configure(bg=self.colors['background'])

        # Calculate font sizes for store hours tab
        base_font_size = self.calculate_font_size()
        header_font_size = min(base_font_size + 4, self.max_font_size)  # Larger header

        # Main container with modern styling
        main_container = tk.Frame(self.store_hours_tab, bg=self.colors['background'], padx=20, pady=20)
        main_container.pack(fill="both", expand=True)

        # Card-style container
        main_frame = self.create_modern_frame(main_container)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        content_frame = tk.Frame(main_frame, bg=self.colors['surface'], padx=30, pady=30)
        content_frame.pack(fill="both", expand=True)

        # Configure grid for centered layout (1 row x 3 columns)
        content_frame.grid_rowconfigure(0, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)  # Left spacer
        content_frame.grid_columnconfigure(1, weight=2)  # Center content (wider)
        content_frame.grid_columnconfigure(2, weight=1)  # Right spacer

        # Left spacer
        left_spacer = tk.Frame(content_frame, bg=self.colors['surface'])
        left_spacer.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        # Center tile: Store Hours Configuration
        hours_tile = tk.Frame(content_frame, bg=self.colors['surface_alt'],
                             relief='solid', bd=1, padx=20, pady=20)
        hours_tile.grid(row=0, column=1, sticky="nsew", padx=10, pady=5)

        # Right spacer
        right_spacer = tk.Frame(content_frame, bg=self.colors['surface'])
        right_spacer.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)
        # Store references for resizing
        self.hours_container = hours_tile
        self.content_frame = content_frame

        # Title with icon (inside the hours tile)
        title_frame = tk.Frame(hours_tile, bg=self.colors['surface_alt'])
        title_frame.pack(fill="x", pady=(0, 20))

        title_icon = tk.Label(title_frame, text="🏪",
                            font=("Segoe UI", header_font_size + 2),
                            bg=self.colors['surface_alt'])
        title_icon.pack(side="left", padx=(0, 10))

        title = tk.Label(title_frame, text="Store Hours Configuration",
                        font=("Segoe UI", header_font_size, "bold"),
                        bg=self.colors['surface_alt'],
                        fg=self.colors['text_primary'])
        title.pack(side="left")
        self.store_hours_tab_widgets['headers'].append(title)

        # Instructions (inside the hours tile)
        instructions = tk.Label(hours_tile,
                               text="Configure the days and hours your store is open. "
                               "Unchecked days are considered closed.",
                               font=("Segoe UI", base_font_size),
                               fg=self.colors['text_secondary'],
                               bg=self.colors['surface_alt'],
                               wraplength=800)
        instructions.pack(pady=(0, 20))
        self.store_hours_tab_widgets['labels'].append(instructions)

        # Store Modifications Section
        modifications_frame = tk.Frame(hours_tile, bg=self.colors['surface_alt'])
        modifications_frame.pack(fill="x", pady=(0, 20))

        # Modifications title

        #REVIEW - Commented out icon and title for cleaner look
        """
        mod_title_frame = tk.Frame(modifications_frame, bg=self.colors['surface_alt'])
        mod_title_frame.pack(fill="x", pady=(0, 10))

        mod_icon = tk.Label(mod_title_frame, text="📅",
                           font=("Segoe UI", base_font_size + 1),
                           bg=self.colors['surface_alt'])
        mod_icon.pack(side="left", padx=(0, 8))
        """
        """
        mod_title = tk.Label(mod_title_frame, text="Store Hour Modifications",
                            font=("Segoe UI", base_font_size + 1, "bold"),
                            bg=self.colors['surface_alt'],
                            fg=self.colors['text_primary'])
        mod_title.pack(side="left")
        self.store_hours_tab_widgets['headers'].append(mod_title)
        """
        # Add modification button
        mod_btn_frame = tk.Frame(modifications_frame, bg=self.colors['surface_alt'])
        mod_btn_frame.pack(fill="x")

        add_mod_btn = self.create_modern_button(mod_btn_frame, "➕ Add Holiday/Modified Hours",
                                               self.add_store_modification, 'primary')
        add_mod_btn.pack(side="top")

        hours_frame = tk.Frame(hours_tile, bg=self.colors['surface_alt'])
        hours_frame.pack(fill="both", expand=True)

        # Store reference for dynamic column width updates
        self.hours_frame = hours_frame

        # Headers with better styling
        header_font = ("Segoe UI", base_font_size, "bold")

        # Configure column weights for proper alignment
        hours_frame.grid_columnconfigure(0, weight=1, minsize=120)  # Day column
        hours_frame.grid_columnconfigure(1, weight=0, minsize=80)   # Open checkbox column
        hours_frame.grid_columnconfigure(2, weight=0, minsize=60)   # Start label column
        hours_frame.grid_columnconfigure(3, weight=0, minsize=120)  # Start time column
        hours_frame.grid_columnconfigure(4, weight=0, minsize=60)   # End label column
        hours_frame.grid_columnconfigure(5, weight=0, minsize=120)  # End time column

        # Create header row that matches the day row structure
        day_header = tk.Label(hours_frame, text="Day", font=header_font,
                            bg=self.colors['surface_alt'], fg=self.colors['text_primary'],
                            anchor="w")
        day_header.grid(row=0, column=0, padx=15, sticky="w", pady=(0, 10))
        self.store_hours_tab_widgets['headers'].append(day_header)

        open_header = tk.Label(hours_frame, text="Open", font=header_font,
                             bg=self.colors['surface_alt'], fg=self.colors['text_primary'])
        open_header.grid(row=0, column=1, padx=15, pady=(0, 10))
        self.store_hours_tab_widgets['headers'].append(open_header)

        start_header = tk.Label(hours_frame, text="Start Time", font=header_font,
                              bg=self.colors['surface_alt'], fg=self.colors['text_primary'])
        start_header.grid(row=0, column=2, columnspan=2, padx=15, pady=(0, 10))
        self.store_hours_tab_widgets['headers'].append(start_header)

        end_header = tk.Label(hours_frame, text="End Time", font=header_font,
                            bg=self.colors['surface_alt'], fg=self.colors['text_primary'])
        end_header.grid(row=0, column=4, columnspan=2, padx=15, pady=(0, 10))
        self.store_hours_tab_widgets['headers'].append(end_header)

        # Store widgets for each day
        self.store_hours_widgets = {}
        days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

        # Generate time options (all possible times)
        all_times = generate_times("12:00 AM", "11:30 PM", 30)

        for i, day in enumerate(days):
            row = i + 1

            # Day row container
            day_row_frame = tk.Frame(hours_frame, bg=self.colors['surface_alt'])
            day_row_frame.grid(row=row, column=0, columnspan=6, sticky="ew", pady=5)

            # Configure the day row frame columns to match parent
            day_row_frame.grid_columnconfigure(0, weight=1, minsize=120)
            day_row_frame.grid_columnconfigure(1, weight=0, minsize=80)
            day_row_frame.grid_columnconfigure(2, weight=0, minsize=60)
            day_row_frame.grid_columnconfigure(3, weight=0, minsize=120)
            day_row_frame.grid_columnconfigure(4, weight=0, minsize=60)
            day_row_frame.grid_columnconfigure(5, weight=0, minsize=120)

            # Day label with emoji
            day_label = tk.Label(day_row_frame,
                               text=f"{day.capitalize()}",
                               font=("Segoe UI", base_font_size, "normal"),
                               bg=self.colors['surface_alt'],
                               fg=self.colors['text_primary'],
                               width=12,
                               anchor="w")
            day_label.grid(row=0, column=0, padx=15, sticky="w")
            self.store_hours_tab_widgets['labels'].append(day_label)

            # Open checkbox
            is_open_var = tk.IntVar()
            store_hours = self.data.get("store_hours", {})
            day_hours = store_hours.get(day)

            if day_hours is not None:
                is_open_var.set(1)

            open_cb = tk.Checkbutton(day_row_frame,
                                   variable=is_open_var,
                                   bg=self.colors['surface_alt'],
                                   fg=self.colors['text_primary'],
                                   activebackground=self.colors['surface_alt'],
                                   selectcolor=self.colors['surface_alt'],
                                   font=("Segoe UI", base_font_size + 1),
                                   text="Open")
            open_cb.grid(row=0, column=1, padx=15)

            # Start time combobox
            start_label = tk.Label(day_row_frame,
                                 text="Start:",
                                 font=("Segoe UI", base_font_size + 1),
                                 bg=self.colors['surface_alt'],
                                 fg=self.colors['text_primary'])
            start_label.grid(row=0, column=2, sticky="w", padx=(0, 8))
            self.store_hours_tab_widgets['labels'].append(start_label)

            start_var = tk.StringVar()
            start_cb = ttk.Combobox(day_row_frame, textvariable=start_var, values=all_times,
                                   state="readonly", width=10, font=("Segoe UI", base_font_size))
            start_cb.grid(row=0, column=3, padx=(0, 15))

            # End time combobox
            end_label = tk.Label(day_row_frame,
                               text="End:",
                               font=("Segoe UI", base_font_size + 1),
                               bg=self.colors['surface_alt'],
                               fg=self.colors['text_primary'])
            end_label.grid(row=0, column=4, sticky="w", padx=(0, 8))
            self.store_hours_tab_widgets['labels'].append(end_label)

            end_var = tk.StringVar()
            end_cb = ttk.Combobox(day_row_frame, textvariable=end_var, values=all_times,
                                 state="readonly", width=10, font=("Segoe UI", base_font_size))
            end_cb.grid(row=0, column=5, padx=(0, 15))

            # Set initial values
            if day_hours is not None:
                start_cb.set(day_hours[0])
                end_cb.set(day_hours[1])
                start_cb.configure(state="readonly")
                end_cb.configure(state="readonly")
                start_label.configure(fg=self.colors['text_primary'])
                end_label.configure(fg=self.colors['text_primary'])
            else:
                start_cb.set("")
                end_cb.set("")
                start_cb.configure(state="disabled")
                end_cb.configure(state="disabled")
                start_label.configure(fg=self.colors['text_muted'])
                end_label.configure(fg=self.colors['text_muted'])

            # Toggle function for enabling/disabling time selectors
            def make_toggle(s_cb=start_cb, e_cb=end_cb, v=is_open_var, d=day,
                          s_lbl=start_label, e_lbl=end_label):
                def toggle(*args):
                    if v.get():
                        # Enable and set default times
                        s_cb.set("8:30 AM")
                        e_cb.set("7:00 PM")
                        s_cb.configure(state="readonly")
                        e_cb.configure(state="readonly")
                        s_lbl.configure(fg=self.colors['text_primary'])
                        e_lbl.configure(fg=self.colors['text_primary'])
                    else:
                        # Disable and clear
                        s_cb.set("")
                        e_cb.set("")
                        s_cb.configure(state="disabled")
                        e_cb.configure(state="disabled")
                        s_lbl.configure(fg=self.colors['text_muted'])
                        e_lbl.configure(fg=self.colors['text_muted'])
                    # Trigger auto-save
                    self.mark_store_hours_dirty()
                return toggle

            is_open_var.trace_add('write', make_toggle())

            # Add auto-save triggers for time changes
            start_var.trace_add('write', lambda *args: self.mark_store_hours_dirty())
            end_var.trace_add('write', lambda *args: self.mark_store_hours_dirty())

            # Store widgets
            self.store_hours_widgets[day] = {
                'is_open_var': is_open_var,
                'start_var': start_var,
                'end_var': end_var,
                'start_cb': start_cb,
                'end_cb': end_cb
            }

        # Auto-save indicator (inside hours tile)
        save_container = tk.Frame(hours_tile, bg=self.colors['surface_alt'])
        save_container.pack(pady=(15, 0))

        save_frame = tk.Frame(save_container, bg=self.colors['surface_alt'],
                            relief='flat', padx=10, pady=5)
        save_frame.pack()

        save_icon = tk.Label(save_frame, text="💾",
                           font=("Segoe UI", base_font_size - 1),
                           bg=self.colors['surface_alt'])
        save_icon.pack(side="left", padx=(0, 5))

        tk.Label(save_frame, text="Changes save automatically",
                font=("Segoe UI", base_font_size - 1, "normal"),
                bg=self.colors['surface_alt'],
                fg=self.colors['text_secondary']).pack(side="left")

        self.store_hours_indicator = tk.Label(save_frame, text="",
                                            fg=self.colors['success'],
                                            font=("Segoe UI", base_font_size - 1, "bold"),
                                            bg=self.colors['surface_alt'])
        self.store_hours_indicator.pack(side="left", padx=(5, 0))

        # Initialize auto-save timer
        self._store_hours_timer = None

        # Initial sizing of tile layout
        self.root.after(100, self.update_hours_container_size)

    def add_store_hours_settings_section(self, title, description, settings_widgets):
        """
        Helper method to add new settings sections below the store hours.

        Args:
            title (str): Section title
            description (str): Section description
            settings_widgets (list): List of widget creation functions

        Example usage:
            def create_notification_settings(parent):
                # Create notification-related widgets in parent
                pass

            self.add_store_hours_settings_section(
                "Notification Settings",
                "Configure email and SMS notifications",
                [create_notification_settings]
            )
        """
        if not hasattr(self, 'hours_container'):
            return

        # Add separator
        separator = tk.Frame(self.hours_container, height=2, bg=self.colors['border'])
        separator.pack(fill="x", pady=20)

        base_font_size = self.calculate_font_size()
        header_font_size = min(base_font_size + 4, self.max_font_size)

        # Section title
        title_label = tk.Label(self.hours_container, text=title,
                              font=("Segoe UI", header_font_size, "bold"),
                              bg=self.colors['surface_alt'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(15, 10))
        self.store_hours_tab_widgets['headers'].append(title_label)

        # Section description
        if description:
            desc_label = tk.Label(self.hours_container, text=description,
                                 font=("Segoe UI", base_font_size),
                                 fg=self.colors['text_secondary'],
                                 bg=self.colors['surface_alt'],
                                 wraplength=600)
            desc_label.pack(pady=(0, 15))
            self.store_hours_tab_widgets['labels'].append(desc_label)

        # Add widgets
        for widget_func in settings_widgets:
            widget_func(self.hours_container)

    def mark_store_hours_dirty(self):
        """Mark store hours as dirty and schedule auto-save"""
        try:
            self.store_hours_indicator.config(text='● Saving…')
        except Exception:
            pass

        # Debounce: cancel any pending auto-save and schedule a new one
        try:
            if self._store_hours_timer is not None:
                self.root.after_cancel(self._store_hours_timer)
        except Exception:
            pass

        # Save soon after user stops changing
        self._store_hours_timer = self.root.after(600, self.auto_save_store_hours)

    def auto_save_store_hours(self):
        """Auto-save store hours with validation"""
        # Validate and save store hours
        new_store_hours = {}
        errors = []

        for day, widgets in self.store_hours_widgets.items():
            if widgets['is_open_var'].get():
                start = widgets['start_var'].get()
                end = widgets['end_var'].get()

                if not start or not end:
                    errors.append(f"{day.capitalize()}: Please select both start and end times")
                    continue

                # Validate start is before end
                try:
                    start_dt = datetime.strptime(start, TIME_FMT)
                    end_dt = datetime.strptime(end, TIME_FMT)

                    if start_dt >= end_dt:
                        errors.append(f"{day.capitalize()}: Start time must be before end time")
                        continue
                except Exception:
                    errors.append(f"{day.capitalize()}: Invalid time format")
                    continue

                new_store_hours[day] = (start, end)
            else:
                new_store_hours[day] = None

        if errors:
            # Show errors but don't save
            try:
                self.store_hours_indicator.config(text='✗ Error')
            except Exception:
                pass
            messagebox.showerror("Validation Error", "\n".join(errors))
            return

        # Save to data
        self.data["store_hours"] = new_store_hours
        save_data(self.data)

        # Refresh Employee Manager availability section
        self.refresh_employee_availability_times()

        # Redraw the calendar to update closed day colors
        self.draw_calendar()

        # Update indicator
        try:
            self.store_hours_indicator.config(text='✓ Saved')
            # Clear the saved indicator after 2 seconds
            self.root.after(2000, lambda: self.store_hours_indicator.config(text=''))
        except Exception:
            pass

    def refresh_employee_availability_times(self):
        """Refresh the time options in employee availability section based on new store hours"""
        if not hasattr(self, 'avail_widgets'):
            return

        for day, widgets in self.avail_widgets.items():
            store_hours = self.data.get("store_hours", {})
            store_range = store_hours.get(day)

            if store_range:
                times = generate_times(store_range[0], store_range[1])
            else:
                times = []

            # Update combobox values
            widgets['start_cb']['values'] = times
            widgets['end_cb']['values'] = times

            # Update state based on store hours
            if not store_range:
                # Store is now closed this day
                widgets['var'].set(0)
                widgets['checkbutton'].config(state="disabled")
                widgets['start_cb'].configure(state="disabled")
                widgets['end_cb'].configure(state="disabled")
            else:
                # Store is open, enable checkbox
                widgets['checkbutton'].config(state="normal")
