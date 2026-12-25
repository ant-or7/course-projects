# Student Expense Tracker

import io
import os
import contextlib
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import datetime

import insights
from tracker import Expense, ExpenseManager, CATEGORIES

# TUPLE: column names of the table (fixed)
COLUMNS = ("ID", "Title", "Amount", "Category", "Date")

# Colours used in the window
BG = "#f5f6fa"
ACCENT = "#3867d6"
DANGER = "#eb3b5a"
TEXT = "#2f3542"


# ------------------------------------------
# CLASS: ExpenseApp  (the main window)
# ------------------------------------------
class ExpenseApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Student Expense Tracker")
        self.root.geometry("920x680")
        self.root.minsize(820, 600)
        self.root.configure(bg=BG)

        self.manager = ExpenseManager()   # loads data from expenses.json

        # Variables linked to the input boxes
        self.id_var = tk.StringVar()
        self.title_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.category_var = tk.StringVar(value=CATEGORIES[0])
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.search_var = tk.StringVar()
        self.status_var = tk.StringVar()

        self.setup_style()
        self.build_header()
        self.build_form()
        self.build_search_bar()
        self.build_table()
        self.build_ds_panel()
        self.build_bottom_bar()
        self.show_expenses(self.manager.expenses)

        # Tell the user if some records in the file were damaged
        if len(self.manager.skipped) > 0:
            self.root.after(200, self.warn_skipped)

    def warn_skipped(self):
        text = "\n".join(self.manager.skipped[:10])
        if len(self.manager.skipped) > 10:
            text = text + f"\n...and {len(self.manager.skipped) - 10} more"
        messagebox.showwarning("Some records were skipped",
                               "These records in expenses.json are damaged and were not loaded:\n\n" + text)

    # ---------- LOOK AND FEEL ----------
    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), background=BG, foreground=TEXT)
        style.configure("TLabelframe", background=BG)
        style.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"), foreground=ACCENT)
        style.configure("TButton", padding=(10, 5))
        style.configure("Accent.TButton", background=ACCENT, foreground="white")
        style.map("Accent.TButton", background=[("active", "#2d55b8")])
        style.configure("Danger.TButton", background=DANGER, foreground="white")
        style.map("Danger.TButton", background=[("active", "#c92a46")])
        style.configure("Treeview", rowheight=26, fieldbackground="white")
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                        background="#dfe4ea", foreground=TEXT)
        style.configure("Bar.Horizontal.TProgressbar", background=ACCENT, troughcolor="#dfe4ea")

    def build_header(self):
        header = tk.Frame(self.root, bg=ACCENT)
        header.pack(fill="x")
        tk.Label(header, text="Student Expense Tracker", bg=ACCENT, fg="white",
                 font=("Segoe UI", 16, "bold"), pady=10).pack()

    # ---------- INPUT FORM ----------
    def build_form(self):
        form = ttk.LabelFrame(self.root, text="Expense Details", padding=10)
        form.pack(fill="x", padx=15, pady=(12, 6))

        ttk.Label(form, text="ID").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        self.id_entry = ttk.Entry(form, textvariable=self.id_var, width=12)
        self.id_entry.grid(row=0, column=1, sticky="w", padx=5)

        ttk.Label(form, text="Title").grid(row=0, column=2, sticky="w", padx=5)
        ttk.Entry(form, textvariable=self.title_var, width=30).grid(row=0, column=3, sticky="w", padx=5)

        ttk.Label(form, text="Amount").grid(row=0, column=4, sticky="w", padx=5)
        ttk.Entry(form, textvariable=self.amount_var, width=12).grid(row=0, column=5, sticky="w", padx=5)

        ttk.Label(form, text="Category").grid(row=1, column=0, sticky="w", padx=5, pady=4)
        ttk.Combobox(form, textvariable=self.category_var, values=CATEGORIES,
                     state="readonly", width=10).grid(row=1, column=1, sticky="w", padx=5)

        ttk.Label(form, text="Date (YYYY-MM-DD)").grid(row=1, column=2, sticky="w", padx=5)
        ttk.Entry(form, textvariable=self.date_var, width=14).grid(row=1, column=3, sticky="w", padx=5)

        # Buttons
        buttons = ttk.Frame(form)
        buttons.grid(row=2, column=0, columnspan=6, sticky="w", pady=(10, 0))
        ttk.Button(buttons, text="Add", style="Accent.TButton", command=self.add_expense).pack(side="left", padx=5)
        ttk.Button(buttons, text="Update", command=self.update_expense).pack(side="left", padx=5)
        ttk.Button(buttons, text="Delete", style="Danger.TButton", command=self.delete_expense).pack(side="left", padx=5)
        ttk.Button(buttons, text="Clear", command=self.clear_form).pack(side="left", padx=5)

    # ---------- SEARCH BAR ----------
    def build_search_bar(self):
        bar = ttk.Frame(self.root)
        bar.pack(fill="x", padx=15, pady=4)
        ttk.Label(bar, text="Search title:").pack(side="left")
        search_entry = ttk.Entry(bar, textvariable=self.search_var, width=30)
        search_entry.pack(side="left", padx=6)
        search_entry.bind("<Return>", lambda event: self.search_expense())
        ttk.Button(bar, text="Search", command=self.search_expense).pack(side="left", padx=3)
        ttk.Button(bar, text="Show All", command=self.show_all).pack(side="left", padx=3)

    # ---------- TABLE ----------
    def build_table(self):
        frame = ttk.Frame(self.root)
        frame.pack(fill="both", expand=True, padx=15, pady=6)

        self.table = ttk.Treeview(frame, columns=COLUMNS, show="headings", selectmode="browse")
        widths = {"ID": 70, "Title": 280, "Amount": 100, "Category": 120, "Date": 110}
        for col in COLUMNS:
            self.table.heading(col, text=col)
            if col == "Amount":
                self.table.column(col, width=widths[col], anchor="e")
            else:
                self.table.column(col, width=widths[col], anchor="w")
        self.table.tag_configure("odd", background="#f1f2f6")

        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        self.table.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # When a row is clicked, copy it into the form
        self.table.bind("<<TreeviewSelect>>", self.on_row_select)

    # Analytics & Insights Panel
    def build_ds_panel(self):
        panel = ttk.LabelFrame(self.root, text="", padding=8)
        panel.pack(fill="x", padx=15, pady=(4, 4))

        row1 = ttk.Frame(panel)
        row1.pack(fill="x", pady=2)
        ttk.Button(row1, text="Monthly Report", command=self.show_monthly_report).pack(side="left", padx=4)
        ttk.Button(row1, text="Spending Charts", command=self.show_spending_charts).pack(side="left", padx=4)
        ttk.Button(row1, text="Budget Forecast", command=self.show_budget_forecast).pack(side="left", padx=4)
        ttk.Button(row1, text="Compare with Students",
                   command=self.show_compare_students).pack(side="left", padx=4)

        row2 = ttk.Frame(panel)
        row2.pack(fill="x", pady=(4, 0))
        ttk.Button(row2, text="Overspending Risk Check", style="Accent.TButton",
                   command=self.open_risk_check).pack(side="left", padx=4)
        ttk.Button(row2, text="Import CSV (Clean)", command=self.import_csv_gui).pack(side="left", padx=4)
        ttk.Button(row2, text="Export CSV", command=self.export_csv_gui).pack(side="left", padx=4)

    # ---------- BOTTOM BAR ----------
    def build_bottom_bar(self):
        bar = ttk.Frame(self.root)
        bar.pack(fill="x", padx=15, pady=(4, 12))
        ttk.Button(bar, text="Category Summary", command=self.show_category_summary).pack(side="left", padx=(0, 5))
        ttk.Button(bar, text="Statistics", command=self.show_statistics).pack(side="left", padx=5)
        ttk.Label(bar, textvariable=self.status_var, font=("Segoe UI", 10, "bold")).pack(side="right")

    # ==========================================
    # HELPER FUNCTIONS
    # ==========================================

    def show_expenses(self, expense_list):
        for row in self.table.get_children():
            self.table.delete(row)
        index = 0
        for e in expense_list:
            tag = "odd" if index % 2 == 1 else ""
            self.table.insert("", "end", values=(e.exp_id, e.title, f"{e.amount:.2f}", e.category, e.date),
                              tags=(tag,))
            index = index + 1
        self.update_status(len(expense_list))

    def update_status(self, shown_count):
        total = 0
        for e in self.manager.expenses:
            total = total + e.amount
        self.status_var.set(f"Showing {shown_count} of {len(self.manager.expenses)} records   |   "
                            f"Total spent: {total:.2f}")

    def read_form(self):
        exp_id = self.id_var.get().strip()
        title = self.title_var.get().strip()
        amount_text = self.amount_var.get().strip()
        category = self.category_var.get()
        date = self.date_var.get().strip()

        if exp_id == "" or title == "" or amount_text == "" or date == "":
            raise ValueError("All fields are required.")

        try:
            amount = float(amount_text)
        except ValueError:
            raise ValueError("Amount must be a number, e.g. 150 or 99.50")
        if amount <= 0:
            raise ValueError("Amount must be more than 0.")

        if category not in CATEGORIES:
            raise ValueError("Please choose a category.")

        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Invalid date. Use YYYY-MM-DD, e.g. 2026-11-16")

        return exp_id, title, amount, category, date

    def clear_form(self):
        self.id_entry.configure(state="normal")
        self.id_var.set("")
        self.title_var.set("")
        self.amount_var.set("")
        self.category_var.set(CATEGORIES[0])
        self.date_var.set(datetime.now().strftime("%Y-%m-%d"))
        selected = self.table.selection()
        if selected:
            self.table.selection_remove(selected)

    def on_row_select(self, event):
        selected = self.table.selection()
        if not selected:
            return
        values = self.table.item(selected[0], "values")
        self.id_entry.configure(state="normal")
        self.id_var.set(values[0])
        self.title_var.set(values[1])
        self.amount_var.set(values[2])
        self.category_var.set(values[3])
        self.date_var.set(values[4])
        self.id_entry.configure(state="readonly")

    # Capture printed output for popup display
    def capture_output(self, func, *args):
        text_box = io.StringIO()
        with contextlib.redirect_stdout(text_box):
            result = func(*args)
        return result, text_box.getvalue().strip()

    def show_text_popup(self, title, text, width=74, height=18):
        win, body = self.make_popup(title, resizable=True)
        box = tk.Text(body, width=width, height=height, font=("Consolas", 10),
                      bg="white", fg=TEXT, wrap="word", padx=10, pady=10)
        box.insert("1.0", text)
        box.configure(state="disabled")
        scroll = ttk.Scrollbar(body, orient="vertical", command=box.yview)
        box.configure(yscrollcommand=scroll.set)
        box.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        ttk.Button(win, text="Close", command=win.destroy).pack(pady=(0, 10))

    # Button Actions

    def add_expense(self):
        try:
            exp_id, title, amount, category, date = self.read_form()
        except ValueError as error:
            messagebox.showerror("Invalid input", str(error))
            return
        if exp_id in self.manager.ids:
            messagebox.showerror("Duplicate ID", f"ID '{exp_id}' already exists.")
            return
        self.manager.add(Expense(exp_id, title, amount, category, date))
        self.show_expenses(self.manager.expenses)
        self.clear_form()
        messagebox.showinfo("Added", "Expense added successfully.")

    def update_expense(self):
        try:
            exp_id, title, amount, category, date = self.read_form()
        except ValueError as error:
            messagebox.showerror("Invalid input", str(error))
            return
        e = self.manager.find(exp_id)
        if e is None:
            messagebox.showerror("Not found", f"No expense with ID '{exp_id}'.\n"
                                              "Select a row in the table first.")
            return
        e.title = title
        e.amount = amount
        e.category = category
        e.date = date
        self.manager.save()
        self.show_expenses(self.manager.expenses)
        self.clear_form()
        messagebox.showinfo("Updated", "Expense updated successfully.")

    def delete_expense(self):
        exp_id = self.id_var.get().strip()
        if exp_id == "":
            messagebox.showerror("No ID", "Select a row or type an ID to delete.")
            return
        e = self.manager.find(exp_id)
        if e is None:
            messagebox.showerror("Not found", f"No expense with ID '{exp_id}'.")
            return
        if messagebox.askyesno("Confirm delete", f"Delete '{e.title}' ({e.amount:.2f})?"):
            self.manager.delete(exp_id)
            self.show_expenses(self.manager.expenses)
            self.clear_form()

    def search_expense(self):
        word = self.search_var.get().strip().lower()
        if word == "":
            messagebox.showwarning("Search", "Type a word to search.")
            return
        results = []
        for e in self.manager.expenses:
            if word in e.title.lower():
                results.append(e)
        self.show_expenses(results)
        if len(results) == 0:
            messagebox.showinfo("Search", "No match found.")

    def show_all(self):
        self.search_var.set("")
        self.show_expenses(self.manager.expenses)

    # ---------- REPORT WINDOWS ----------

    def make_popup(self, title, resizable=False):
        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg=BG)
        win.resizable(resizable, resizable)
        win.transient(self.root)
        tk.Label(win, text=title, bg=ACCENT, fg="white",
                 font=("Segoe UI", 13, "bold"), pady=8).pack(fill="x")
        body = ttk.Frame(win, padding=15)
        body.pack(fill="both", expand=True)
        return win, body

    def show_category_summary(self):
        if len(self.manager.expenses) == 0:
            messagebox.showinfo("Category Summary", "No data yet.")
            return
        totals = self.manager.category_totals()
        grand_total = sum(totals.values())

        win, body = self.make_popup("Category Summary")
        row = 0
        for category, total in totals.items():
            percent = total / grand_total * 100 if grand_total > 0 else 0
            ttk.Label(body, text=category, width=11).grid(row=row, column=0, sticky="w", pady=4)
            bar = ttk.Progressbar(body, style="Bar.Horizontal.TProgressbar", length=220, maximum=100)
            bar["value"] = percent
            bar.grid(row=row, column=1, padx=10)
            ttk.Label(body, text=f"{total:>9.2f}   ({percent:4.1f}%)").grid(row=row, column=2, sticky="e")
            row = row + 1
        ttk.Separator(body).grid(row=row, column=0, columnspan=3, sticky="ew", pady=8)
        ttk.Label(body, text="Total", font=("Segoe UI", 10, "bold")).grid(row=row + 1, column=0, sticky="w")
        ttk.Label(body, text=f"{grand_total:.2f}", font=("Segoe UI", 10, "bold")).grid(
            row=row + 1, column=2, sticky="e")
        ttk.Button(body, text="Close", command=win.destroy).grid(row=row + 2, column=0, columnspan=3, pady=(12, 0))

    def show_statistics(self):
        stats = self.manager.get_statistics()
        if len(stats) == 0:
            messagebox.showinfo("Statistics", "No data yet.")
            return
        win, body = self.make_popup("Spending Statistics")
        row = 0
        for name, value in stats.items():
            ttk.Label(body, text=name, width=12).grid(row=row, column=0, sticky="w", pady=3)
            ttk.Label(body, text=f"{value:,.2f}", font=("Segoe UI", 10, "bold")).grid(
                row=row, column=1, sticky="e", padx=(30, 0))
            row = row + 1
        ttk.Label(body, text=f"Based on {len(self.manager.expenses)} expenses (NumPy)",
                  foreground="#747d8c").grid(row=row, column=0, columnspan=2, pady=(10, 0))
        ttk.Button(body, text="Close", command=win.destroy).grid(row=row + 1, column=0, columnspan=2, pady=(10, 0))

    # Analytics Actions

    def has_data(self):
        if len(self.manager.expenses) == 0:
            messagebox.showinfo("No data", "No expenses yet. Add or import expenses first.")
            return False
        return True

    def show_monthly_report(self):
        if not self.has_data():
            return
        _, text = self.capture_output(insights.monthly_report, insights.to_dataframe(self.manager.expenses))
        self.show_text_popup("Monthly Report (Pandas)", text)

    def show_spending_charts(self):
        if not self.has_data():
            return
        _, text = self.capture_output(insights.show_charts, insights.to_dataframe(self.manager.expenses))
        if text:
            self.update_status(len(self.manager.expenses))

    def show_budget_forecast(self):
        if not self.has_data():
            return
        budget = simpledialog.askfloat("Budget Forecast", "Enter your monthly budget (Tk):",
                                       minvalue=1.0, maxvalue=10_000_000.0, parent=self.root)
        if budget is None:
            return
        _, text = self.capture_output(insights.budget_forecast,
                                      insights.to_dataframe(self.manager.expenses), budget)
        self.show_text_popup("Budget Forecast (NumPy polyfit)", text, width=68, height=10)

    # Train models if missing
    def ensure_models(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        os.chdir(base_dir)

        model_files = [
            "kmeans.joblib",
            "logistic_regression.joblib",
            "decision_tree.joblib",
            "knn.joblib",
        ]

        missing = False
        for filename in model_files:
            full_path = os.path.join(base_dir, "models", filename)
            if not os.path.exists(full_path):
                missing = True
                break

        if missing:
            clean_csv = os.path.join(base_dir, "data", "processed", "student_spending_clean.csv")
            if not os.path.exists(clean_csv):
                import data_prep
                self.capture_output(data_prep.main)
            import train_models
            self.capture_output(train_models.main)

    def show_compare_students(self):
        if not self.has_data():
            return
        try:
            self.ensure_models()
            _, text = self.capture_output(insights.compare_with_students,
                                          insights.to_dataframe(self.manager.expenses))
        except FileNotFoundError as err:
            messagebox.showerror("Missing file", str(err))
            return
        if text:
            self.show_text_popup("Compare with Other Students", text, width=72, height=14)

    def open_risk_check(self):
        win, body = self.make_popup("Overspending Risk Check")
        ttk.Label(body, text="Enter monthly details in USD (same unit as the student dataset).",
                  foreground="#57606f").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))

        income_var = tk.StringVar(value="1000")
        aid_var = tk.StringVar(value="500")
        age_var = tk.StringVar(value="21")
        gender_var = tk.StringVar(value="Male")
        year_var = tk.StringVar(value="Junior")
        major_var = tk.StringVar(value="Computer Science")
        pay_var = tk.StringVar(value="Mobile Payment App")

        fields = [
            ("Monthly Income (USD)", ttk.Entry(body, textvariable=income_var, width=24)),
            ("Financial Aid / Allowance (USD)", ttk.Entry(body, textvariable=aid_var, width=24)),
            ("Age (16-40)", ttk.Entry(body, textvariable=age_var, width=24)),
            ("Gender", ttk.Combobox(body, textvariable=gender_var, state="readonly", width=22,
                                    values=("Female", "Male", "Non-binary"))),
            ("Year in School", ttk.Combobox(body, textvariable=year_var, state="readonly", width=22,
                                            values=("Freshman", "Sophomore", "Junior", "Senior"))),
            ("Major", ttk.Combobox(body, textvariable=major_var, state="readonly", width=22,
                                   values=("Biology", "Computer Science", "Economics", "Engineering", "Psychology"))),
            ("Payment Method", ttk.Combobox(body, textvariable=pay_var, state="readonly", width=22,
                                            values=("Cash", "Credit/Debit Card", "Mobile Payment App"))),
        ]
        for idx, (label, widget) in enumerate(fields, start=1):
            ttk.Label(body, text=label).grid(row=idx, column=0, sticky="w", pady=4, padx=(0, 12))
            widget.grid(row=idx, column=1, sticky="w", pady=4)

        def run_check():
            try:
                income = float(income_var.get())
                aid = float(aid_var.get())
                age = float(age_var.get())
                if income < 0 or aid < 0 or not (16 <= age <= 40):
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid input", "Enter valid numbers (income/aid >= 0, age 16-40).", parent=win)
                return

            profile = {
                "monthly_income": income,
                "financial_aid": aid,
                "age": age,
                "gender": gender_var.get(),
                "year_in_school": year_var.get(),
                "major": major_var.get(),
                "preferred_payment_method": pay_var.get(),
            }
            try:
                self.ensure_models()
                _, text = self.capture_output(insights.overspend_risk, profile)
            except FileNotFoundError as err:
                messagebox.showerror("Missing file", str(err), parent=win)
                return
            self.show_text_popup("Overspending Risk Result", text, width=68, height=12)

        btns = ttk.Frame(body)
        btns.grid(row=len(fields) + 1, column=0, columnspan=2, pady=(12, 0))
        ttk.Button(btns, text="Check Risk", style="Accent.TButton", command=run_check).pack(side="left", padx=5)
        ttk.Button(btns, text="Close", command=win.destroy).pack(side="left", padx=5)

    def import_csv_gui(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        init_dir = os.path.join(base_dir, "data", "raw")
        if not os.path.isdir(init_dir):
            init_dir = base_dir
        path = filedialog.askopenfilename(
            title="Select Expense CSV to Import",
            initialdir=init_dir,
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not path:
            return
        member = simpledialog.askstring("Member Filter (Optional)",
                                        "Only one member (e.g. M1), or leave blank for all:",
                                        parent=self.root)
        if member is None:
            return
        member = member.strip() or None

        try:
            df, log_text = self.capture_output(insights.import_csv, path, member)
        except (FileNotFoundError, KeyError, ValueError) as err:
            messagebox.showerror("Import failed", f"Could not import:\n{err}")
            return

        added = 0
        for row in df.itertuples():
            if row.id not in self.manager.ids:
                self.manager.expenses.append(Expense(row.id, row.title, float(row.amount),
                                                     row.category, row.date.strftime("%Y-%m-%d")))
                self.manager.ids.add(row.id)
                added += 1
        self.manager.save()
        self.show_expenses(self.manager.expenses)
        summary = f"Imported {added} clean expenses ({len(df) - added} already existed).\n\nCleaning log:\n{log_text}"
        self.show_text_popup("CSV Import Complete", summary, width=68, height=14)

    def export_csv_gui(self):
        if not self.has_data():
            return
        base_dir = os.path.dirname(os.path.abspath(__file__))
        init_dir = os.path.join(base_dir, "data", "processed")
        if not os.path.isdir(init_dir):
            init_dir = base_dir
        path = filedialog.asksaveasfilename(
            title="Export Expenses to CSV",
            initialdir=init_dir,
            initialfile="my_expenses_export.csv",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )
        if not path:
            return
        _, text = self.capture_output(insights.export_csv, insights.to_dataframe(self.manager.expenses), path)
        messagebox.showinfo("Export Complete", text or f"Exported to {path}")


# ------------------------------------------
# PROGRAM STARTS HERE
# ------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseApp(root)
    root.mainloop()
