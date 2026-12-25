# ==========================================
# Project : Student Expense Tracker 2.0
# File    : tracker.py  (data classes, file handling,
#           calculations + text menu version)
# Run     : python tracker.py   (text menu)
#           The GUI version is main.py
# Mid-term: Class & Object, List, Tuple, Set,
#           Dictionary, Function, Loop,
#           File Handling (JSON), Exception
#           Handling, NumPy
# Final   : Pandas reports, Matplotlib charts,
#           budget forecast, K-Means spending type,
#           ML overspending risk, CSV import/export
#           (new code is in insights.py)
# ==========================================

import os                       # to build the file path
import json                     # to save and load data in a file
from datetime import datetime   # to check the date format
import numpy as np              # to calculate statistics
import insights                 # NEW: data science features (final term)

# File where all expenses are saved (kept next to this .py file,
# so it works no matter which folder the program is started from)
FILE_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expenses.json")

# TUPLE: fixed list of categories (cannot be changed)
CATEGORIES = ("Food", "Transport", "Bills", "Education", "Other")


# ------------------------------------------
# CLASS 1: Expense  (one expense record)
# ------------------------------------------
class Expense:

    def __init__(self, exp_id, title, amount, category, date):
        self.exp_id = exp_id
        self.title = title
        self.amount = amount
        self.category = category
        self.date = date

    # Change the object into a dictionary (for saving in JSON)
    def to_dict(self):
        return {
            "id": self.exp_id,
            "title": self.title,
            "amount": self.amount,
            "category": self.category,
            "date": self.date
        }

    # Print one expense in a single line
    def show(self):
        print(f"{self.exp_id:<6}{self.title:<22}{self.amount:<10}{self.category:<12}{self.date}")


# ------------------------------------------
# CLASS 2: ExpenseManager  (manages all expenses)
# ------------------------------------------
class ExpenseManager:

    def __init__(self):
        self.expenses = []   # LIST: stores all Expense objects
        self.ids = set()     # SET: stores IDs so no duplicate ID is allowed
        self.skipped = []    # LIST: messages about bad records found in the file
        self.load()          # load old data when program starts

    # Check one record from the file and turn it into an Expense object.
    # Raises ValueError with a message if the record is wrong.
    def make_expense(self, d):
        if not isinstance(d, dict):
            raise ValueError("not a record")
        try:
            exp_id = str(d["id"]).strip()
            title = str(d["title"]).strip()
            amount = float(d["amount"])
            category = d["category"]
            date = str(d["date"]).strip()
        except KeyError as missing:
            raise ValueError(f"missing field {missing}")
        except (ValueError, TypeError):
            raise ValueError("amount is not a number")

        if exp_id == "":
            raise ValueError("empty ID")
        if exp_id in self.ids:
            raise ValueError(f"duplicate ID {exp_id}")
        if title == "":
            raise ValueError(f"empty title (ID {exp_id})")
        if amount <= 0:
            raise ValueError(f"amount must be more than 0 (ID {exp_id})")
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise ValueError(f"invalid date '{date}' (ID {exp_id})")
        if category not in CATEGORIES:
            category = "Other"   # unknown category is kept as "Other"
        return Expense(exp_id, title, amount, category, date)

    # Read data from the JSON file
    def load(self):
        try:
            with open(FILE_NAME, "r") as f:
                data = json.load(f)
        except FileNotFoundError:
            print("No file found. Starting fresh.")
            return
        except (json.JSONDecodeError, UnicodeDecodeError, OSError):
            # empty, unreadable or wrongly formatted file
            print("File is empty or damaged. Starting fresh.")
            return

        if not isinstance(data, list):
            print("File format is wrong (expected a list of records). Starting fresh.")
            return

        # Load good records one by one, skip the bad ones
        number = 1
        for d in data:
            try:
                e = self.make_expense(d)
                self.expenses.append(e)
                self.ids.add(e.exp_id)
            except ValueError as error:
                self.skipped.append(f"Record {number}: {error}")
            number = number + 1

        print("Loaded", len(self.expenses), "records.")
        if len(self.skipped) > 0:
            print("Skipped", len(self.skipped), "bad record(s):")
            for message in self.skipped:
                print("  -", message)

    # Write all data into the JSON file
    def save(self):
        try:
            data = []
            for e in self.expenses:
                data.append(e.to_dict())
            with open(FILE_NAME, "w") as f:
                json.dump(data, f, indent=4)
        except OSError:
            print("Could not save file.")

    # Find an expense by its ID
    def find(self, exp_id):
        for e in self.expenses:
            if e.exp_id == exp_id:
                return e
        return None

    # Add a new expense
    def add(self, e):
        self.expenses.append(e)
        self.ids.add(e.exp_id)
        self.save()

    # Delete an expense by its ID
    def delete(self, exp_id):
        e = self.find(exp_id)
        if e is None:
            print("Record not found.")
        else:
            self.expenses.remove(e)
            self.ids.remove(exp_id)
            self.save()
            print("Deleted.")

    # Calculate total spending of each category
    # Returns a DICTIONARY: category -> total amount
    def category_totals(self):
        totals = {}
        for c in CATEGORIES:
            totals[c] = 0
        for e in self.expenses:
            if e.category in totals:
                totals[e.category] = totals[e.category] + e.amount
            else:
                totals["Other"] = totals["Other"] + e.amount
        return totals

    # Calculate statistics using NumPy
    # Returns a DICTIONARY: name -> value  (empty if no data)
    def get_statistics(self):
        if len(self.expenses) == 0:
            return {}
        amounts = []
        for e in self.expenses:
            amounts.append(e.amount)
        arr = np.array(amounts)   # NUMPY ARRAY
        return {
            "Total": np.sum(arr),
            "Average": np.mean(arr),
            "Median": np.median(arr),
            "Highest": np.max(arr),
            "Lowest": np.min(arr),
            "Std Dev": np.std(arr)
        }

    # Print total spending and percentage of each category
    def category_summary(self):
        if len(self.expenses) == 0:
            print("No data yet.")
            return
        totals = self.category_totals()
        grand_total = sum(totals.values())
        print(f"{'Category':<12}{'Total':<10}Percent")
        for c, t in totals.items():
            percent = t / grand_total * 100 if grand_total > 0 else 0
            print(f"{c:<12}{t:<10.2f}{percent:.1f}%")

    # Print statistics
    def statistics(self):
        stats = self.get_statistics()
        if len(stats) == 0:
            print("No data yet.")
            return
        for name, value in stats.items():
            print(f"{name:<8}: {value:.2f}")


# ------------------------------------------
# INPUT FUNCTIONS (with validation)
# ------------------------------------------

# Take text input that is not empty
def get_text(msg):
    while True:
        text = input(msg).strip()
        if text != "":
            return text
        print("This field cannot be empty.")

# Take a positive number as amount
def get_amount():
    while True:
        try:
            amount = float(input("Amount: "))
            if amount > 0:
                return amount
            print("Amount must be more than 0.")
        except ValueError:
            print("Please enter a number.")

# Let the user choose a category from the tuple
def get_category():
    number = 1
    for c in CATEGORIES:
        print(number, ".", c)
        number = number + 1
    while True:
        try:
            choice = int(input("Choose category number: "))
            if choice >= 1 and choice <= len(CATEGORIES):
                return CATEGORIES[choice - 1]
            print("Invalid number.")
        except ValueError:
            print("Please enter a number.")

# Take a valid date like 2026-11-16
def get_date():
    while True:
        date = input("Date (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(date, "%Y-%m-%d")
            return date
        except ValueError:
            print("Invalid date. Example: 2026-11-16")

def get_number(msg, low, high):
    while True:
        try:
            val = float(input(msg))
            if low <= val <= high:
                return val
            print(f"Enter a number between {low} and {high}.")
        except ValueError:
            print("Please enter a number.")

def get_choice(title, options):
    print(title)
    for i, opt in enumerate(options, 1):
        print(f"  {i}. {opt}")
    return options[int(get_number("Choose number: ", 1, len(options))) - 1]

def has_data(m):
    if len(m.expenses) == 0:
        print("No expenses yet.")
        return False
    return True


# ------------------------------------------
# MENU FUNCTIONS (1-7 Mid-Term)
# ------------------------------------------

def add_expense(m):
    exp_id = get_text("ID: ")
    if exp_id in m.ids:
        print("This ID already exists.")
        return
    title = get_text("Title: ")
    amount = get_amount()
    category = get_category()
    date = get_date()
    new_expense = Expense(exp_id, title, amount, category, date)
    m.add(new_expense)
    print("Expense added.")

def view_all(m):
    if len(m.expenses) == 0:
        print("No expenses yet.")
        return
    print(f"{'ID':<6}{'Title':<22}{'Amount':<10}{'Category':<12}Date")
    for e in m.expenses:
        e.show()

def search_expense(m):
    word = get_text("Enter title to search: ").lower()
    found = False
    for e in m.expenses:
        if word in e.title.lower():
            e.show()
            found = True
    if found == False:
        print("No match found.")

def update_expense(m):
    exp_id = get_text("ID to update: ")
    e = m.find(exp_id)
    if e is None:
        print("Record not found.")
        return
    e.title = get_text("New title: ")
    e.amount = get_amount()
    e.category = get_category()
    e.date = get_date()
    m.save()
    print("Updated.")

def delete_expense(m):
    exp_id = get_text("ID to delete: ")
    m.delete(exp_id)

# NEW DATA SCIENCE MENU FUNCTIONS (8-14 Final-Term)

def monthly_report(m):
    if has_data(m):
        insights.monthly_report(insights.to_dataframe(m.expenses))

def show_charts(m):
    if has_data(m):
        insights.show_charts(insights.to_dataframe(m.expenses))

def budget_forecast(m):
    if has_data(m):
        budget = get_number("Your monthly budget (Tk): ", 1, 10_000_000)
        insights.budget_forecast(insights.to_dataframe(m.expenses), budget)

def compare_students(m):
    if has_data(m):
        insights.compare_with_students(insights.to_dataframe(m.expenses))

def risk_check(m):
    print("Answer a few questions (money in USD, same unit as the student dataset).")
    profile = {
        "monthly_income": get_number("Monthly income (USD): ", 0, 100000),
        "financial_aid": get_number("Monthly financial aid / allowance (USD): ", 0, 100000),
        "age": get_number("Age: ", 16, 40),
        "gender": get_choice("Gender:", ("Female", "Male", "Non-binary")),
        "year_in_school": get_choice("Year in school:", ("Freshman", "Sophomore", "Junior", "Senior")),
        "major": get_choice("Major:", ("Biology", "Computer Science", "Economics", "Engineering", "Psychology")),
        "preferred_payment_method": get_choice("Payment method:", ("Cash", "Credit/Debit Card", "Mobile Payment App")),
    }
    insights.overspend_risk(profile)

def import_expenses(m):
    path = input("CSV file [data/raw/Group_members_expenses.csv]: ").strip() or "data/raw/Group_members_expenses.csv"
    member = input("Only one member (e.g. M1), or Enter for all: ").strip() or None
    try:
        df = insights.import_csv(path, member)
    except (FileNotFoundError, KeyError, ValueError) as err:
        print("Could not import:", err)
        return
    added = 0
    for row in df.itertuples():
        if row.id not in m.ids:                        # SET stops duplicate IDs
            m.expenses.append(Expense(row.id, row.title, float(row.amount),
                                      row.category, row.date.strftime("%Y-%m-%d")))
            m.ids.add(row.id)
            added += 1
    m.save()
    print(f"Imported {added} clean expenses ({len(df) - added} already existed).")

def export_expenses(m):
    if has_data(m):
        insights.export_csv(insights.to_dataframe(m.expenses))


# ------------------------------------------
# MAIN PROGRAM (Text Menu)
# ------------------------------------------
def main():
    m = ExpenseManager()
    while True:
        print("\n===== STUDENT EXPENSE TRACKER =====")
        print("1.  Add Expense")
        print("2.  View All")
        print("3.  Search")
        print("4.  Update")
        print("5.  Delete")
        print("6.  Category Summary")
        print("7.  Statistics")
        print("--- Data Science (Final Term) ---")
        print("8.  Monthly Report")
        print("9.  Spending Charts")
        print("10. Budget Forecast")
        print("11. Compare with Other Students (K-Means)")
        print("12. Overspending Risk Check (ML)")
        print("13. Import Expenses from CSV (with cleaning)")
        print("14. Export Expenses to CSV")
        print("0.  Exit")
        choice = input("Choose: ").strip()

        actions = {
            "1": add_expense, "2": view_all, "3": search_expense,
            "4": update_expense, "5": delete_expense,
            "6": lambda m: m.category_summary(), "7": lambda m: m.statistics(),
            "8": monthly_report, "9": show_charts, "10": budget_forecast,
            "11": compare_students, "12": risk_check,
            "13": import_expenses, "14": export_expenses,
        }
        if choice == "0":
            print("Goodbye!")
            break
        elif choice in actions:
            actions[choice](m)
        else:
            print("Invalid choice, try again.")


# Program starts from here
if __name__ == "__main__":
    main()
