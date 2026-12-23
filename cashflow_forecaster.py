#!/usr/bin/env python3
"""
MSME Cash Flow Forecaster - Starter
Simple tool to analyze sample UPI/bank transactions and invoices,
compute cash position, aging, and basic forecast for Indian MSMEs.
"""

from datetime import datetime, timedelta
from collections import defaultdict
import statistics

# Sample data: Transactions (positive = inflow, negative = outflow)
# In real use, load from CSV of bank statement or UPI history
TRANSACTIONS = [
    {"date": "2026-12-01", "desc": "UPI Customer Payment", "amount": 85000},
    {"date": "2026-12-05", "desc": "Supplier Invoice Payment", "amount": -42000},
    {"date": "2026-12-10", "desc": "UPI Customer Payment", "amount": 62000},
    {"date": "2026-12-12", "desc": "GST Payment", "amount": -18500},
    {"date": "2026-12-15", "desc": "Salary", "amount": -35000},
    {"date": "2026-12-18", "desc": "UPI Customer Payment", "amount": 91000},
    {"date": "2026-12-20", "desc": "Rent", "amount": -22000},
    {"date": "2026-12-22", "desc": "Supplier Advance", "amount": -15000},
]

# Sample open invoices (receivables)
INVOICES = [
    {"invoice_id": "INV-001", "customer": "ABC Traders", "amount": 75000, "due_date": "2026-12-10", "status": "overdue"},
    {"invoice_id": "INV-002", "customer": "XYZ Retail", "amount": 45000, "due_date": "2026-12-25", "status": "open"},
    {"invoice_id": "INV-003", "customer": "PQR Enterprises", "amount": 120000, "due_date": "2026-11-20", "status": "overdue"},
    {"invoice_id": "INV-004", "customer": "LMN Stores", "amount": 30000, "due_date": "2027-01-05", "status": "open"},
]

def parse_date(d):
    return datetime.strptime(d, "%Y-%m-%d")

def calculate_cash_position(transactions):
    return sum(t["amount"] for t in transactions)

def aging_receivables(invoices, today=None):
    if today is None:
        today = datetime(2026, 12, 23)
    buckets = {"0-15": 0, "16-30": 0, "31-45": 0, "45+": 0}
    overdue_list = []
    for inv in invoices:
        if inv["status"] == "paid":
            continue
        due = parse_date(inv["due_date"])
        days = (today - due).days
        if days <= 0:
            continue  # not yet due
        amount = inv["amount"]
        if days <= 15:
            buckets["0-15"] += amount
        elif days <= 30:
            buckets["16-30"] += amount
        elif days <= 45:
            buckets["31-45"] += amount
        else:
            buckets["45+"] += amount
        if days > 0:
            overdue_list.append({**inv, "days_overdue": days})
    return buckets, overdue_list

def simple_forecast(transactions, weeks=4):
    # Very basic: average weekly net + assume collection of open receivables over time
    weekly_nets = []
    current = 0
    # Group by week roughly
    for t in transactions:
        current += t["amount"]
    # Naive forecast: use recent average daily net * 7
    if not transactions:
        return []
    total = sum(t["amount"] for t in transactions)
    days_span = (parse_date(transactions[-1]["date"]) - parse_date(transactions[0]["date"])).days or 1
    avg_daily = total / days_span
    forecast = []
    for w in range(1, weeks + 1):
        proj = avg_daily * 7 * w
        forecast.append({"week": w, "projected_net": round(proj, 0)})
    return forecast

def main():
    print("=" * 60)
    print("MSME CASH FLOW FORECASTER - Starter Demo")
    print("Date: 23 December 2026")
    print("=" * 60)

    cash = calculate_cash_position(TRANSACTIONS)
    print(f"\nCurrent cash position (from sample txns): ₹{cash:,.0f}")

    buckets, overdue = aging_receivables(INVOICES)
    print("\nReceivables Aging:")
    for bucket, amt in buckets.items():
        print(f"  {bucket} days: ₹{amt:,.0f}")

    total_overdue = sum(buckets.values())
    print(f"\nTotal overdue receivables: ₹{total_overdue:,.0f}")

    if overdue:
        print("\nOverdue Invoices:")
        for inv in sorted(overdue, key=lambda x: x["days_overdue"], reverse=True):
            print(f"  {inv['invoice_id']} | {inv['customer']} | ₹{inv['amount']:,} | {inv['days_overdue']} days overdue")

    forecast = simple_forecast(TRANSACTIONS)
    print("\nSimple 4-Week Projection (based on recent average):")
    for f in forecast:
        print(f"  Week {f['week']}: ₹{f['projected_net']:,.0f}")

    # Insights
    print("\n" + "=" * 60)
    print("INSIGHTS & RECOMMENDED ACTIONS")
    print("=" * 60)
    if total_overdue > 50000:
        print("⚠️  Significant overdue receivables. Prioritize follow-up on 45+ day invoices.")
        print("   Consider offering early payment discount or listing on TReDS.")
    if cash < 0:
        print("⚠️  Negative cash position. Immediate working capital needed.")
    elif cash < 50000:
        print("⚠️  Low cash buffer. Review upcoming payables and accelerate collections.")
    else:
        print("✅ Cash position healthy based on sample data.")

    print("\nNext steps:")
    print("1. Replace sample data with your bank CSV and invoice list.")
    print("2. Add GST liability tracking.")
    print("3. Integrate real forecasting model or AI classification.")
    print("\nDemo complete. Customize for your MSME use case!")

if __name__ == "__main__":
    main()
