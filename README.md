# Personal Finance Agent

A command-line assistant that answers questions about your spending, budgets and savings goals.
Claude chooses which calculation to run; the arithmetic is done in Python.

## Setup

    pip install -r requirements.txt
    export ANTHROPIC_API_KEY=your-key      # Windows PowerShell: $env:ANTHROPIC_API_KEY="your-key"
    python agent.py                        # uses the sample data
    python agent.py my.csv --currency INR  # uses your own data

API use is billed to your Anthropic account.

## Your data

CSV columns: `date` (YYYY-MM-DD), `description`, `category`, `amount`.
Income is positive and spending is negative.

Summaries, category names, totals and your questions are sent to the Anthropic API.
Individual transaction descriptions are not sent by the current tools.
Don't commit real statements: `.gitignore` excludes CSV files other than the sample.

## Example questions

- How did I do in November 2026?
- Am I over a 3000 dining budget for November?
- How long to save 3 lakh if I put away 20000 a month?

## Tests

    python -m unittest

## Limits

No bank connection, no memory between sessions, and no licensed financial advice.
