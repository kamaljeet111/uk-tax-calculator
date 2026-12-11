"""Command-line interface: python -m uk_tax SALARY [--plan PLAN]..."""
import argparse

from .calculator import calculate
from .rules import load_rules


def main(argv=None):
    rules = load_rules()
    parser = argparse.ArgumentParser(
        description="UK take-home pay estimate (England, Wales, NI). Not tax advice."
    )
    parser.add_argument("salary", type=float, help="gross annual salary in GBP")
    parser.add_argument(
        "--plan",
        action="append",
        default=[],
        choices=sorted(rules["student_loan_plans"]),
        help="student loan plan; repeat for more than one",
    )
    args = parser.parse_args(argv)

    r = calculate(args.salary, args.plan, rules)
    rows = [
        ("Personal allowance", r.personal_allowance),
        ("Taxable income", r.taxable_income),
        ("Basic rate tax (20%)", r.basic_rate_tax),
        ("Higher rate tax (40%)", r.higher_rate_tax),
        ("Additional rate tax (45%)", r.additional_rate_tax),
        ("Total income tax", r.income_tax),
        ("National Insurance", r.national_insurance),
        ("Student loan", r.student_loan),
        ("Total deductions", r.total_deductions),
        ("Take-home (yearly)", r.take_home),
    ]
    print(f"Tax year: {rules['tax_year']}")
    for label, value in rows:
        print(f"{label:<28}£{value:>12,.2f}")
    print(f"{'Take-home (monthly)':<28}£{r.take_home / 12:>12,.2f}")
    print(f"{'Effective deduction rate':<28}{r.effective_rate * 100:>12.1f}%")
    print("\nEstimate only. Not tax advice.")


if __name__ == "__main__":
    main()
