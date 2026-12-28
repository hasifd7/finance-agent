"""Deterministic money calculations. The model never does the arithmetic itself."""
import csv
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation


def load_transactions(path):
    """Read a CSV with columns date,description,category,amount.

    Positive amounts are income, negative amounts are spending.
    """
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        missing = {"date", "description", "category", "amount"} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV is missing columns: {', '.join(sorted(missing))}")
        for line, row in enumerate(reader, start=2):
            try:
                amount = Decimal(row["amount"].replace(",", "").strip())
                if not amount.is_finite():
                    raise ValueError("amount is not a number")
                rows.append({
                    "date": date.fromisoformat(row["date"].strip()),
                    "description": row["description"].strip(),
                    "category": row["category"].strip().lower() or "uncategorised",
                    "amount": amount,
                })
            except (ValueError, InvalidOperation, AttributeError) as e:
                raise ValueError(f"Bad data on line {line}: {e!r}") from e
    return rows


def _money(value):
    return float(round(value, 2))


def list_months(transactions):
    return sorted({t["date"].strftime("%Y-%m") for t in transactions})


def monthly_summary(transactions, month):
    """Income, spending, savings and spending by category for a YYYY-MM month."""
    rows = [t for t in transactions if t["date"].strftime("%Y-%m") == month]
    if not rows:
        return {"error": f"No transactions for {month}", "available_months": list_months(transactions)}
    income = sum((t["amount"] for t in rows if t["amount"] > 0), Decimal(0))
    by_category = defaultdict(Decimal)
    for t in rows:
        if t["amount"] < 0:
            by_category[t["category"]] -= t["amount"]
    spending = sum(by_category.values(), Decimal(0))
    return {
        "month": month,
        "income": _money(income),
        "spending": _money(spending),
        "saved": _money(income - spending),
        "savings_rate_percent": _money((income - spending) / income * 100) if income else None,
        "spending_by_category": {
            k: _money(v) for k, v in sorted(by_category.items(), key=lambda kv: -kv[1])
        },
    }


def check_budget(transactions, month, budgets):
    """Compare a month's spending with {category: limit}."""
    summary = monthly_summary(transactions, month)
    if "error" in summary:
        return summary
    spent = summary["spending_by_category"]
    result = {}
    for category, limit in budgets.items():
        used = spent.get(category.lower(), 0.0)
        result[category.lower()] = {
            "limit": limit,
            "spent": used,
            "remaining": round(limit - used, 2),
            "over_budget": used > limit,
        }
    unbudgeted = sorted(set(spent) - {c.lower() for c in budgets})
    return {"month": month, "categories": result, "spent_without_budget": unbudgeted}


def savings_plan(target, current, monthly_saving, annual_return_percent=0):
    """Months needed to reach a target, compounding monthly."""
    if monthly_saving < 0 or current < 0 or target <= 0 or annual_return_percent < 0:
        return {"error": "target must be positive; other values cannot be negative"}
    rate = annual_return_percent / 100 / 12
    balance, months = current, 0
    while balance < target:
        balance = balance * (1 + rate) + monthly_saving
        months += 1
        if months > 1200:
            return {"error": "Target is not reached within 100 years at this rate"}
    return {"months": months, "final_balance": round(balance, 2),
            "assumed_annual_return_percent": annual_return_percent}
