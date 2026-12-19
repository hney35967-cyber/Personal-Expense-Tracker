#!/usr/bin/env python3
"""A simple command-line expense tracker.

Run with:  python expense_tracker.py
"""

import math
from datetime import date, datetime

# Single controlled list of categories: users pick by number, never free text.
CATEGORIES = ["Food", "Transport", "Bills", "Shopping", "Other"]
DATE_FORMAT = "%Y-%m-%d"
MAX_TITLE_WIDTH = 28  # long titles are truncated in the table only

# ---------------------------------------------------------------------------
# SAMPLE DATA: these 8 expenses are demo data so the reviewer sees meaningful
# output immediately. They are not real; delete this list to start empty.
# ---------------------------------------------------------------------------
expenses = [
    {"title": "Grocery run",         "amount": 86.40,  "category": "Food",      "date": "2026-12-01"},
    {"title": "Bus pass",            "amount": 45.00,  "category": "Transport", "date": "2026-12-02"},
    {"title": "Electricity bill",    "amount": 120.75, "category": "Bills",     "date": "2026-12-05"},
    {"title": "Winter jacket",       "amount": 99.99,  "category": "Shopping",  "date": "2026-12-07"},
    {"title": "Lunch with friends",  "amount": 32.50,  "category": "Food",      "date": "2026-12-10"},
    {"title": "Internet bill",       "amount": 55.00,  "category": "Bills",     "date": "2026-12-12"},
    {"title": "Taxi to airport",     "amount": 28.30,  "category": "Transport", "date": "2026-12-15"},
    {"title": "Birthday gift",       "amount": 40.00,  "category": "Other",     "date": "2026-12-18"},
]


# ---------------------------------------------------------------------------
# Input helpers: each one loops until it gets valid input, so nothing crashes.
# ---------------------------------------------------------------------------
def ask_title():
    while True:
        title = input("Title: ").strip()
        if title:
            return title
        print("  Oops, the title can't be empty. Please try again.")


def ask_amount():
    while True:
        raw = input("Amount: ").strip().replace(",", "")
        try:
            amount = float(raw)
        except ValueError:
            print("  Please enter a number, for example 12.50.")
            continue
        if not math.isfinite(amount):
            print("  Please enter a regular number, for example 12.50.")
            continue
        amount = round(amount, 2)
        if amount <= 0:
            print("  The amount must be greater than zero (at least 0.01).")
            continue
        return amount  # always a float, rounded to cents


def ask_category():
    print("Category:")
    for number, name in enumerate(CATEGORIES, start=1):
        print(f"  {number}. {name}")
    while True:
        raw = input(f"Pick a category (1-{len(CATEGORIES)}): ").strip()
        if raw.isdigit() and 1 <= int(raw) <= len(CATEGORIES):
            return CATEGORIES[int(raw) - 1]
        print(f"  Please type a number from 1 to {len(CATEGORIES)}.")


def ask_date():
    today = date.today().strftime(DATE_FORMAT)
    while True:
        raw = input(f"Date (YYYY-MM-DD) [Enter = today, {today}]: ").strip()
        if not raw:
            return today
        try:
            return datetime.strptime(raw, DATE_FORMAT).strftime(DATE_FORMAT)
        except ValueError:
            print("  That isn't a valid date. Use YYYY-MM-DD, e.g. 2026-12-19.")


# ---------------------------------------------------------------------------
# Menu actions
# ---------------------------------------------------------------------------
def add_expense():
    print("\n--- Add expense ---")
    expense = {
        "title": ask_title(),
        "amount": ask_amount(),
        "category": ask_category(),
        "date": ask_date(),
    }
    expenses.append(expense)
    print(f"\nSaved: {expense['title']} ({expense['category']}) "
          f"- {expense['amount']:,.2f} on {expense['date']}")


def shorten(text, width):
    return text if len(text) <= width else text[: width - 3] + "..."


def view_all():
    print("\n--- All expenses ---")
    if not expenses:
        print("No expenses yet. Add one from the menu!")
        return

    rows = sorted(expenses, key=lambda e: e["date"])
    title_w = min(MAX_TITLE_WIDTH, max(len("Title"), *(len(e["title"]) for e in rows)))
    cat_w = max(len("Category"), *(len(c) for c in CATEGORIES))
    amounts = [f"{e['amount']:,.2f}" for e in rows]
    total_text = f"{sum_cents(rows) / 100:,.2f}"
    amt_w = max(len("Amount"), *(len(a) for a in amounts), len(total_text))
    date_w = len("YYYY-MM-DD")

    header = (f"{'Title':<{title_w}}  {'Category':<{cat_w}}  "
              f"{'Amount':>{amt_w}}  {'Date':<{date_w}}")
    line = "-" * len(header)
    print(header)
    print(line)
    for e, amt in zip(rows, amounts):
        print(f"{shorten(e['title'], title_w):<{title_w}}  {e['category']:<{cat_w}}  "
              f"{amt:>{amt_w}}  {e['date']:<{date_w}}")
    print(line)
    label = f"{'TOTAL':<{title_w}}  {'':<{cat_w}}  "
    print(f"{label}{total_text:>{amt_w}}")
    print(f"({len(rows)} expense{'s' if len(rows) != 1 else ''})")


def sum_cents(rows):
    """Sum in whole cents (integers) so float rounding never skews totals."""
    return sum(round(e["amount"] * 100) for e in rows)


def percentages_in_tenths(cents_by_cat, grand_total):
    """Return {category: tenths of a percent} that always add up to exactly 1000
    (i.e. 100.0%), using the largest-remainder method."""
    floors, remainders = {}, {}
    for cat, cents in cents_by_cat.items():
        floors[cat], remainders[cat] = divmod(cents * 1000, grand_total)
    leftover = 1000 - sum(floors.values())
    for cat in sorted(remainders, key=remainders.get, reverse=True)[:leftover]:
        floors[cat] += 1
    return floors


def view_summary():
    print("\n--- Summary by category ---")
    grand_total = sum_cents(expenses)
    if grand_total == 0:
        print("No expenses yet. Add one from the menu!")
        return

    cents_by_cat = {cat: 0 for cat in CATEGORIES}
    for e in expenses:
        cents_by_cat[e["category"]] += round(e["amount"] * 100)
    tenths = percentages_in_tenths(cents_by_cat, grand_total)

    ordered = sorted(CATEGORIES, key=lambda c: (-cents_by_cat[c], c))
    cat_w = max(len("Category"), *(len(c) for c in CATEGORIES))
    amt_w = max(len("Total"), len(f"{grand_total / 100:,.2f}"))

    header = f"{'Category':<{cat_w}}  {'Total':>{amt_w}}  {'Share':>6}"
    line = "-" * (len(header) + 22)
    print(header)
    print(line)
    for cat in ordered:
        bar = "#" * round(tenths[cat] / 1000 * 20)
        print(f"{cat:<{cat_w}}  {cents_by_cat[cat] / 100:>{amt_w},.2f}  "
              f"{tenths[cat] / 10:>5.1f}%  {bar}")
    print(line)
    print(f"{'TOTAL':<{cat_w}}  {grand_total / 100:>{amt_w},.2f}  "
          f"{sum(tenths.values()) / 10:>5.1f}%")


# ---------------------------------------------------------------------------
# Main menu loop
# ---------------------------------------------------------------------------
MENU = """
===== Expense Tracker =====
1. Add expense
2. View all expenses
3. View summary by category
4. Exit"""


def main():
    actions = {"1": add_expense, "2": view_all, "3": view_summary}
    print("Welcome! (Starting with 8 sample expenses so you can explore.)")
    while True:
        print(MENU)
        choice = input("Choose an option (1-4): ").strip()
        if choice == "4":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("  Please enter a number from 1 to 4.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
