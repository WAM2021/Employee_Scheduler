"""Employee notes, monthly notes, and to-do list UI."""
from datetime import date
import tkinter as tk
from tkinter import ttk

from scheduler_data import save_data


class NotesUIMixin:
    def setup_notes_tab(self):
        """Create employee notes, monthly notes, and to-do list sections."""
        notes = self.data.setdefault("notes", {})
        if not isinstance(notes, dict):
            notes = {}
            self.data["notes"] = notes
        for key in ("employees", "months", "todos"):
            expected_type = list if key == "todos" else dict
            if not isinstance(notes.get(key), expected_type):
                notes[key] = expected_type()
        self.notes_data = notes
        self._notes_save_timer = None
        self._active_note_editor = None

        container = ttk.Frame(self.notes_tab, padding=24)
        container.pack(fill="both", expand=True)
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(1, weight=1)

        ttk.Label(
            container,
            text="Notes & To-Do",
            font=("Segoe UI", 20, "bold"),
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            container,
            text="Keep useful reminders alongside your employee and schedule information.",
            foreground=self.colors["text_muted"],
        ).grid(row=1, column=0, sticky="w", pady=(4, 0))

        self.notes_notebook = ttk.Notebook(container)
        self.notes_notebook.grid(row=2, column=0, sticky="nsew", pady=(20, 0))
        self.employee_notes_frame = ttk.Frame(self.notes_notebook, padding=20)
        self.month_notes_frame = ttk.Frame(self.notes_notebook, padding=20)
        self.todo_frame = ttk.Frame(self.notes_notebook, padding=20)
        self.notes_notebook.add(self.todo_frame, text="To-Do List")
        self.notes_notebook.add(self.month_notes_frame, text="Month Notes")
        self.notes_notebook.add(self.employee_notes_frame, text="Employee Notes")

        self._build_employee_notes()
        self._build_month_notes()
        self._build_todo_list()
        save_data(self.data)

    def _build_note_editor(self, parent, heading, description):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(2, weight=1)
        ttk.Label(
            parent,
            text=heading,
            font=("Segoe UI", 15, "bold"),
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            parent,
            text=description,
            foreground=self.colors["text_muted"],
        ).grid(row=1, column=0, sticky="w", pady=(4, 14))

        editor_frame = ttk.Frame(parent)
        editor_frame.grid(row=2, column=0, sticky="nsew")
        editor_frame.grid_columnconfigure(0, weight=1)
        editor_frame.grid_rowconfigure(0, weight=1)

        editor = tk.Text(
            editor_frame,
            wrap="word",
            undo=True,
            padx=14,
            pady=12,
            relief="flat",
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["primary"],
            background=self.colors["surface_alt"],
            foreground=self.colors["text_primary"],
            insertbackground=self.colors["text_primary"],
            selectbackground=self.colors["primary_dark"],
            font=("Segoe UI", 11),
            spacing1=2,
            spacing3=3,
        )
        editor.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            editor_frame,
            orient="vertical",
            command=editor.yview,
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        editor.configure(yscrollcommand=scrollbar.set)
        return editor

    def _build_employee_notes(self):
        frame = self.employee_notes_frame
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(1, weight=1)

        header = ttk.Frame(frame)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        header.grid_columnconfigure(1, weight=1)
        ttk.Label(header, text="Employee").grid(
            row=0, column=0, sticky="w", padx=(0, 12)
        )

        employee_names = []
        for employee in self.data.get("employees", []):
            if not isinstance(employee, dict):
                continue
            first = employee.get("firstName", "")
            last = employee.get("lastName", "")
            name = f"{first} {last}".strip() or employee.get("name", "")
            if name:
                employee_names.append(name)
        employee_names = sorted(set(employee_names), key=str.casefold)

        self.employee_note_var = tk.StringVar()
        self.employee_note_selector = ttk.Combobox(
            header,
            textvariable=self.employee_note_var,
            values=employee_names,
            state="readonly" if employee_names else "disabled",
            width=36,
        )
        self.employee_note_selector.grid(row=0, column=1, sticky="w")
        self.employee_note_selector.bind(
            "<<ComboboxSelected>>", self._on_employee_note_selected
        )

        editor_frame = ttk.Frame(frame)
        editor_frame.grid(row=1, column=0, sticky="nsew")
        self.employee_note_editor = self._build_note_editor(
            editor_frame,
            "Employee Notes",
            "Record reminders or details for the selected employee.",
        )
        self.employee_note_editor.bind(
            "<<Modified>>",
            lambda _event: self._on_note_text_modified(
                "employees",
                self.employee_note_var.get(),
                self.employee_note_editor,
            ),
        )
        self.employee_note_status = ttk.Label(
            frame, text="Select an employee to view their notes."
        )
        self.employee_note_status.grid(row=2, column=0, sticky="w", pady=(10, 0))

        if employee_names:
            self.employee_note_var.set(employee_names[0])
            self._load_note_editor(
                "employees", employee_names[0], self.employee_note_editor
            )
        else:
            self.employee_note_editor.configure(state="disabled")
            self.employee_note_status.configure(text="Add an employee to start taking notes.")

    def _build_month_notes(self):
        frame = self.month_notes_frame
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(1, weight=1)

        header = ttk.Frame(frame)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 14))
        ttk.Label(header, text="Month").pack(side="left", padx=(0, 12))

        today = date.today()
        month_keys = set(self.notes_data["months"])
        for offset in range(-24, 61):
            month_index = today.year * 12 + today.month - 1 + offset
            year, month_zero_based = divmod(month_index, 12)
            month_keys.add(f"{year:04d}-{month_zero_based + 1:02d}")
        month_keys.add(f"{today.year:04d}-{today.month:02d}")
        month_values = sorted(month_keys, reverse=True)

        self.month_note_var = tk.StringVar()
        self.month_note_selector = ttk.Combobox(
            header,
            textvariable=self.month_note_var,
            values=month_values,
            state="readonly",
            width=18,
        )
        self.month_note_selector.pack(side="left")
        self.month_note_selector.bind(
            "<<ComboboxSelected>>", self._on_month_note_selected
        )

        editor_frame = ttk.Frame(frame)
        editor_frame.grid(row=1, column=0, sticky="nsew")
        self.month_note_editor = self._build_note_editor(
            editor_frame,
            "Month Notes",
            "Keep month-specific reminders, planning notes, or follow-ups.",
        )
        self.month_note_editor.bind(
            "<<Modified>>",
            lambda _event: self._on_note_text_modified(
                "months",
                self.month_note_var.get(),
                self.month_note_editor,
            ),
        )
        self.month_note_status = ttk.Label(frame, text="Notes save automatically.")
        self.month_note_status.grid(row=2, column=0, sticky="w", pady=(10, 0))

        current_month = f"{today.year:04d}-{today.month:02d}"
        self.month_note_var.set(current_month)
        self._load_note_editor("months", current_month, self.month_note_editor)

    def _load_note_editor(self, category, key, editor):
        self._flush_note_editor()
        editor.configure(state="normal")
        editor.delete("1.0", "end")
        editor.insert("1.0", self.notes_data[category].get(key, ""))
        editor.edit_modified(False)
        self._active_note_editor = (category, key, editor)

    def _on_employee_note_selected(self, _event=None):
        self._load_note_editor(
            "employees",
            self.employee_note_var.get(),
            self.employee_note_editor,
        )
        self.employee_note_status.configure(text="Notes save automatically.")

    def _on_month_note_selected(self, _event=None):
        self._load_note_editor(
            "months",
            self.month_note_var.get(),
            self.month_note_editor,
        )
        self.month_note_status.configure(text="Notes save automatically.")

    def _on_note_text_modified(self, category, key, editor):
        if not editor.edit_modified():
            return
        editor.edit_modified(False)
        self._active_note_editor = (category, key, editor)
        if self._notes_save_timer is not None:
            self.root.after_cancel(self._notes_save_timer)
        self._notes_save_timer = self.root.after(
            400,
            lambda: self._save_note_editor(category, key, editor),
        )

        status = (
            self.employee_note_status
            if category == "employees"
            else self.month_note_status
        )
        status.configure(text="Saving...")

    def _save_note_editor(self, category, key, editor):
        self._notes_save_timer = None
        content = editor.get("1.0", "end-1c")
        if self.notes_data[category].get(key, "") != content:
            self.notes_data[category][key] = content
            save_data(self.data)

        status = (
            self.employee_note_status
            if category == "employees"
            else self.month_note_status
        )
        status.configure(text="Notes save automatically.")

    def _flush_note_editor(self):
        if self._notes_save_timer is not None:
            self.root.after_cancel(self._notes_save_timer)
            self._notes_save_timer = None
            if self._active_note_editor is not None:
                category, key, editor = self._active_note_editor
                self._save_note_editor(category, key, editor)

    def _build_todo_list(self):
        frame = self.todo_frame
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(3, weight=1)

        ttk.Label(
            frame,
            text="To-Do List",
            font=("Segoe UI", 15, "bold"),
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            frame,
            text="Add a task, then select it to mark it complete or remove it.",
            foreground=self.colors["text_muted"],
        ).grid(row=1, column=0, sticky="w", pady=(4, 14))

        task_entry_frame = ttk.Frame(frame)
        task_entry_frame.grid(row=2, column=0, sticky="new", pady=(0, 12))
        task_entry_frame.grid_columnconfigure(0, weight=1)
        self.todo_entry_var = tk.StringVar()
        self.todo_entry = ttk.Entry(
            task_entry_frame,
            textvariable=self.todo_entry_var,
        )
        self.todo_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.todo_entry.bind("<Return>", self._add_todo_item)
        self.create_modern_button(
            task_entry_frame,
            "Add task",
            command=self._add_todo_item,
            style="primary",
        ).grid(row=0, column=1)

        list_frame = ttk.Frame(frame)
        list_frame.grid(row=3, column=0, sticky="nsew")
        frame.grid_rowconfigure(3, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)
        list_frame.grid_rowconfigure(0, weight=1)

        self.todo_tree = ttk.Treeview(
            list_frame,
            columns=("status", "task", "date_added", "date_completed"),
            show="headings",
            selectmode="browse",
        )
        self.todo_tree.heading("status", text="Status")
        self.todo_tree.heading("task", text="Task")
        self.todo_tree.heading("date_added", text="Date Added")
        self.todo_tree.heading("date_completed", text="Date Completed")
        self.todo_tree.column("status", width=110, minwidth=90, stretch=False)
        self.todo_tree.column("task", width=340, minwidth=180, stretch=True)
        self.todo_tree.column(
            "date_added", width=130, minwidth=110, stretch=False, anchor="center"
        )
        self.todo_tree.column(
            "date_completed", width=150, minwidth=130, stretch=False, anchor="center"
        )
        self.todo_tree.tag_configure(
            "completed", foreground=self.colors["text_muted"]
        )
        self.todo_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            list_frame, orient="vertical", command=self.todo_tree.yview
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.todo_tree.configure(yscrollcommand=scrollbar.set)
        self.todo_tree.bind(
            "<Double-1>", lambda _event: self._toggle_selected_todo()
        )
        self.todo_tree.bind(
            "<<TreeviewSelect>>", self._update_todo_action_buttons
        )

        actions = ttk.Frame(frame)
        actions.grid(row=4, column=0, sticky="w", pady=(12, 0))
        self.todo_toggle_button = self.create_modern_button(
            actions,
            "Mark complete",
            command=self._toggle_selected_todo,
            style="success",
        )
        self.todo_toggle_button.pack(side="left", padx=(0, 8))
        self.todo_delete_button = self.create_modern_button(
            actions,
            "Delete task",
            command=self._delete_selected_todo,
            style="danger",
        )
        self.todo_delete_button.pack(side="left", padx=(0, 8))
        self.todo_clear_completed_button = self.create_modern_button(
            actions,
            "Clear Completed",
            command=self._clear_completed_todos,
            style="secondary",
        )
        self.todo_clear_completed_button.pack(side="left")

        self._refresh_todo_list()
        self._update_todo_action_buttons()

    def _refresh_todo_list(self):
        self.todo_tree.delete(*self.todo_tree.get_children())
        for index, item in enumerate(self.notes_data["todos"]):
            if not isinstance(item, dict):
                continue
            task = str(item.get("task", "")).strip()
            if not task:
                continue
            done = bool(item.get("done", False))
            self.todo_tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    "Done" if done else "To do",
                    task,
                    item.get("date_added") or "-",
                    item.get("date_completed") or "-",
                ),
                tags=("completed",) if done else (),
            )

    def _add_todo_item(self, _event=None):
        task = self.todo_entry_var.get().strip()
        if not task:
            self.todo_entry.focus_set()
            return "break"
        self.notes_data["todos"].append({
            "task": task,
            "done": False,
            "date_added": date.today().isoformat(),
            "date_completed": "",
        })
        save_data(self.data)
        self.todo_entry_var.set("")
        self._refresh_todo_list()
        self.todo_entry.focus_set()
        return "break"

    def _selected_todo_index(self):
        selection = self.todo_tree.selection()
        if not selection:
            return None
        index = int(selection[0])
        if index >= len(self.notes_data["todos"]):
            return None
        return index

    def _toggle_selected_todo(self):
        index = self._selected_todo_index()
        if index is None:
            return
        item = self.notes_data["todos"][index]
        item["done"] = not bool(item.get("done", False))
        item["date_completed"] = date.today().isoformat() if item["done"] else ""
        save_data(self.data)
        self._refresh_todo_list()
        self.todo_tree.selection_set(str(index))
        self._update_todo_action_buttons()

    def _delete_selected_todo(self):
        index = self._selected_todo_index()
        if index is None:
            return
        del self.notes_data["todos"][index]
        save_data(self.data)
        self._refresh_todo_list()
        self._update_todo_action_buttons()

    def _clear_completed_todos(self):
        todos = self.notes_data["todos"]
        remaining_todos = [
            item for item in todos
            if not isinstance(item, dict) or not item.get("done", False)
        ]
        if len(remaining_todos) == len(todos):
            return
        self.notes_data["todos"] = remaining_todos
        save_data(self.data)
        self._refresh_todo_list()
        self._update_todo_action_buttons()

    def _update_todo_action_buttons(self, _event=None):
        index = self._selected_todo_index()
        state = "normal" if index is not None else "disabled"
        self.todo_toggle_button.configure(state=state)
        self.todo_delete_button.configure(state=state)
        has_completed_todos = any(
            isinstance(item, dict) and item.get("done", False)
            for item in self.notes_data["todos"]
        )
        self.todo_clear_completed_button.configure(
            state="normal" if has_completed_todos else "disabled"
        )
        if index is not None:
            done = bool(self.notes_data["todos"][index].get("done", False))
            self.todo_toggle_button.configure(
                text="Reopen task" if done else "Mark complete"
            )
