# UK Take-Home Pay Calculator

A small Python project that works out UK income tax, National Insurance and student loan repayments for an employee, and shows take-home pay.

**Tax year modelled:** 2025/26
**Region:** England, Wales and Northern Ireland (rest-of-UK rates)

**Status:** Work in progress. Rates must be checked against gov.uk before you rely on any output.

> This is a learning project. It is not tax advice, it is not official HMRC software, and it should not be used for filing a tax return.

## What it calculates

- Personal allowance, including the reduction above £100,000 income
- Income tax at basic (20%), higher (40%) and additional (45%) rates
- Class 1 employee National Insurance (8% and 2%)
- Student loan repayments for Plan 1, Plan 2, Plan 5 and Postgraduate loans
- Take-home pay (annual and monthly) and effective deduction rate

## What it does not cover

- Scotland (different income tax bands and rates)
- Self-employment, dividends, savings or other non-salary income
- Pension contributions, salary sacrifice, benefits in kind, or tax codes
- Pay-period deductions. Results are annual and will differ slightly from payslips, which work monthly and use cumulative rules.

## Project structure

```
uk-tax-calculator/
├── rules/
│   └── rules_2025_26.json     # every rate and threshold, with sources
├── uk_tax/
│   ├── __init__.py
│   ├── __main__.py            # command-line interface
│   ├── calculator.py          # calculation logic
│   └── rules.py               # loads the rules file
├── tests/
│   └── test_calculator.py     # test cases with hand-calculated expected values
├── README.md
└── .gitignore
```

All rates live in `rules/rules_2025_26.json`. The code contains no hard-coded tax figures, so updating a tax year means editing one file.

## How to run

Requires Python 3.9 or later. No other packages are needed to run the calculator.

```bash
python -m uk_tax 50000
python -m uk_tax 50000 --plan plan_2
python -m uk_tax 60000 --plan plan_2 --plan postgraduate
```

## How to test

```bash
pip install pytest
python -m pytest -v
```

## Hand-checked examples

These figures are worked out by hand from the published rules and are checked in `tests/test_calculator.py`.

| Salary | Income tax | National Insurance | Take-home |
|---|---|---|---|
| £12,570 | £0.00 | £0.00 | £12,570.00 |
| £50,270 | £7,540.00 | £3,016.00 | £39,714.00 |
| £100,000 | £27,432.00 | £4,010.60 | £68,557.40 |
| £110,000 | £33,432.00 | £4,210.60 | £72,357.40 |
| £150,000 | £53,703.00 | £5,010.60 | £91,286.40 |

## Checking the rates

Before using or publishing this project, check every value in `rules/rules_2025_26.json` against:

- gov.uk "Income Tax rates and Personal Allowances"
- gov.uk "Rates and thresholds for employers" (National Insurance)
- gov.uk student loan repayment thresholds (search "student loan repayment thresholds")

Record the date you checked each value in the table below.

| Item | Checked against | Date checked |
|---|---|---|
| Personal allowance and bands | | |
| National Insurance thresholds and rates | | |
| Student loan thresholds and rates | | |

## Adding a new tax year

1. Copy `rules_2025_26.json` to a new file, for example `rules_2026_27.json`.
2. Update every value from gov.uk.
3. Update `tax_year` and `sources` in the new file.
4. Add tests for the new year's worked examples.

## Licence

Add a licence before publishing. MIT is a common choice for a project like this.
