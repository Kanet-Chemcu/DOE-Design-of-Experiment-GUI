"""
Tutorial Tab for DOE Teaching Lab
Interactive lessons and exercises
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tutorials.lesson_data import MODULES, get_module_titles


class TutorialTab:
    """Tutorial tab with interactive lessons."""

    def __init__(self, parent, shared_data, switch_tab_callback):
        self.parent = parent
        self.shared_data = shared_data
        self.switch_tab = switch_tab_callback
        self.frame = ttk.Frame(parent, padding="10")

        self.current_module = 1
        self.current_lesson = 0
        self.completed_lessons = set()

        self.create_widgets()
        self.load_lesson()

    def create_widgets(self):
        """Create all widgets for the Tutorial tab."""
        # Top navigation
        nav_frame = ttk.Frame(self.frame)
        nav_frame.pack(fill=tk.X, pady=(0, 10))

        # Module selection
        ttk.Label(nav_frame, text="Module:").pack(side=tk.LEFT)
        self.module_var = tk.StringVar()
        self.module_combo = ttk.Combobox(
            nav_frame,
            textvariable=self.module_var,
            values=get_module_titles(),
            state="readonly",
            width=40
        )
        self.module_combo.pack(side=tk.LEFT, padx=5)
        self.module_combo.current(0)
        self.module_combo.bind('<<ComboboxSelected>>', self.on_module_changed)

        # Progress indicator
        self.progress_var = tk.StringVar(value="Progress: 0%")
        ttk.Label(nav_frame, textvariable=self.progress_var).pack(side=tk.RIGHT, padx=10)

        # Level indicator
        self.level_var = tk.StringVar(value="Level: Undergraduate")
        ttk.Label(nav_frame, textvariable=self.level_var,
                 foreground='blue').pack(side=tk.RIGHT, padx=10)

        # Main content area
        content_frame = ttk.Frame(self.frame)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Left panel - Lesson list
        left_frame = ttk.LabelFrame(content_frame, text="Lessons", padding="10")
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        self.lesson_listbox = tk.Listbox(left_frame, width=30, height=15,
                                         font=('Helvetica', 10))
        self.lesson_listbox.pack(fill=tk.BOTH, expand=True)
        self.lesson_listbox.bind('<<ListboxSelect>>', self.on_lesson_selected)

        # Right panel - Lesson content
        right_frame = ttk.LabelFrame(content_frame, text="Content", padding="10")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Lesson title
        self.title_var = tk.StringVar(value="Welcome to DOE Teaching Lab")
        ttk.Label(right_frame, textvariable=self.title_var,
                 font=('Helvetica', 14, 'bold')).pack(anchor=tk.W, pady=(0, 10))

        # Lesson content (scrollable text)
        text_frame = ttk.Frame(right_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)

        self.content_text = tk.Text(text_frame, wrap=tk.WORD, font=('Courier', 11),
                                    padx=10, pady=10, spacing1=2, spacing2=2)
        self.content_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL,
                                  command=self.content_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.content_text.configure(yscrollcommand=scrollbar.set)

        # Configure text tags for formatting
        self.content_text.tag_configure('title', font=('Helvetica', 12, 'bold'))
        self.content_text.tag_configure('code', font=('Courier', 10), background='#f0f0f0')

        # Bottom navigation
        bottom_frame = ttk.Frame(self.frame)
        bottom_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(bottom_frame, text="< Previous",
                  command=self.prev_lesson).pack(side=tk.LEFT, padx=5)
        ttk.Button(bottom_frame, text="Next >",
                  command=self.next_lesson).pack(side=tk.LEFT, padx=5)

        ttk.Separator(bottom_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=20)

        ttk.Button(bottom_frame, text="Try in Design Tab",
                  command=lambda: self.switch_tab(1)).pack(side=tk.LEFT, padx=5)
        ttk.Button(bottom_frame, text="Load Sample Data",
                  command=lambda: self.switch_tab(2)).pack(side=tk.LEFT, padx=5)

        ttk.Button(bottom_frame, text="Mark Complete",
                  command=self.mark_complete).pack(side=tk.RIGHT, padx=5)

    def on_module_changed(self, event=None):
        """Handle module selection change."""
        selection = self.module_combo.current()
        self.current_module = selection + 1
        self.current_lesson = 0
        self.update_lesson_list()
        self.load_lesson()

    def update_lesson_list(self):
        """Update the lesson listbox for current module."""
        self.lesson_listbox.delete(0, tk.END)

        module_data = MODULES.get(self.current_module, {})
        lessons = module_data.get('lessons', [])

        for i, lesson in enumerate(lessons):
            prefix = "✓ " if (self.current_module, i) in self.completed_lessons else "  "
            self.lesson_listbox.insert(tk.END, f"{prefix}{i+1}. {lesson['title']}")

        if lessons:
            self.lesson_listbox.selection_set(0)

        # Update level
        level = module_data.get('level', 'Undergraduate')
        self.level_var.set(f"Level: {level}")

    def on_lesson_selected(self, event=None):
        """Handle lesson selection from listbox."""
        selection = self.lesson_listbox.curselection()
        if selection:
            self.current_lesson = selection[0]
            self.load_lesson()

    def load_lesson(self):
        """Load the current lesson content."""
        module_data = MODULES.get(self.current_module, {})
        lessons = module_data.get('lessons', [])

        if self.current_lesson < len(lessons):
            lesson = lessons[self.current_lesson]
            self.title_var.set(lesson['title'])

            # Update content
            self.content_text.configure(state='normal')
            self.content_text.delete('1.0', tk.END)
            self.content_text.insert('1.0', lesson['content'].strip())
            self.content_text.configure(state='disabled')
        else:
            self.title_var.set("No lesson selected")
            self.content_text.configure(state='normal')
            self.content_text.delete('1.0', tk.END)
            self.content_text.configure(state='disabled')

        self.update_progress()
        self.update_lesson_list()

    def prev_lesson(self):
        """Go to previous lesson."""
        if self.current_lesson > 0:
            self.current_lesson -= 1
            self.load_lesson()
            self.lesson_listbox.selection_clear(0, tk.END)
            self.lesson_listbox.selection_set(self.current_lesson)
            self.lesson_listbox.see(self.current_lesson)

    def next_lesson(self):
        """Go to next lesson."""
        module_data = MODULES.get(self.current_module, {})
        lessons = module_data.get('lessons', [])

        if self.current_lesson < len(lessons) - 1:
            self.current_lesson += 1
            self.load_lesson()
            self.lesson_listbox.selection_clear(0, tk.END)
            self.lesson_listbox.selection_set(self.current_lesson)
            self.lesson_listbox.see(self.current_lesson)
        else:
            # Move to next module
            if self.current_module < 10:
                if messagebox.askyesno("Module Complete",
                    "You've completed this module! Move to the next one?"):
                    self.module_combo.current(self.current_module)  # Next module (0-indexed)
                    self.on_module_changed()

    def mark_complete(self):
        """Mark current lesson as complete."""
        self.completed_lessons.add((self.current_module, self.current_lesson))
        self.update_lesson_list()
        self.update_progress()
        messagebox.showinfo("Complete", "Lesson marked as complete!")

    def update_progress(self):
        """Update progress indicator."""
        module_data = MODULES.get(self.current_module, {})
        total_lessons = len(module_data.get('lessons', []))

        if total_lessons == 0:
            self.progress_var.set("Progress: 0%")
            return

        completed_in_module = sum(
            1 for m, l in self.completed_lessons
            if m == self.current_module
        )

        percentage = int((completed_in_module / total_lessons) * 100)
        self.progress_var.set(f"Progress: {percentage}%")
