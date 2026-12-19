# Expense Tracker

A small command-line expense tracker written in plain Python 3 (no extra packages needed).

## How to run

```bash
python expense_tracker.py
```

The program starts with 8 **sample expenses** (clearly marked as demo data in the code) so you can try the views right away. Data lives in memory only, so it resets when you exit.

## Menu options

| Option | What it does |
|---|---|
| 1. Add expense | Prompts for a title, amount, category (pick by number) and date (press Enter for today, or type `YYYY-MM-DD`). |
| 2. View all expenses | Prints an aligned table (title, category, amount, date) sorted by date, plus a grand total. |
| 3. View summary by category | Shows each category's total and share of overall spending, sorted highest to lowest. Percentages always add up to exactly 100.0%. |
| 4. Exit | Quits the program. |

## Input validation

- Amount must be a positive number (stored as a float, rounded to 2 decimals).
- Title must not be empty.
- Category comes from one fixed list: Food, Transport, Bills, Shopping, Other.
- Dates must be valid `YYYY-MM-DD`.
- Invalid input shows a friendly message and asks again; it never crashes.

## Next feature to add

**Save and load expenses to a JSON file**, so data persists between runs. After that, edit/delete support would be the natural follow-up.
