"""Calculation logic for income tax, National Insurance and student loans.

All figures are annual and in GBP. Rules come from the rules file, not from this code.
"""
from dataclasses import dataclass

from .rules import load_rules


@dataclass(frozen=True)
class TaxResult:
    salary: float
    personal_allowance: float
    taxable_income: float
    basic_rate_tax: float
    higher_rate_tax: float
    additional_rate_tax: float
    income_tax: float
    national_insurance: float
    student_loan: float
    total_deductions: float
    take_home: float
    effective_rate: float


def personal_allowance(salary, rules):
    """Full allowance, reduced by £1 for every £2 of income above the taper start."""
    full = rules["personal_allowance"]
    taper_start = rules["personal_allowance_taper_starts"]
    if salary <= taper_start:
        return float(full)
    reduction = (salary - taper_start) / 2
    return max(0.0, full - reduction)


def income_tax(salary, rules):
    """Returns (allowance, taxable income, basic tax, higher tax, additional tax)."""
    allowance = personal_allowance(salary, rules)
    taxable = max(0.0, salary - allowance)
    rates = rules["income_tax_rates"]
    basic_width = rules["basic_band_width"]
    # Additional rate applies to gross income above £125,140. In taxable terms that
    # threshold is 125,140 minus the allowance, so the higher band shrinks during the taper.
    higher_width = max(0.0, rules["higher_rate_limit"] - allowance - basic_width)

    basic = min(taxable, basic_width) * rates["basic"]
    higher = min(max(taxable - basic_width, 0.0), higher_width) * rates["higher"]
    additional = max(taxable - basic_width - higher_width, 0.0) * rates["additional"]
    return allowance, taxable, basic, higher, additional


def national_insurance(salary, rules):
    """Class 1 employee NI: 8% between the primary threshold and the upper limit, 2% above."""
    ni = rules["national_insurance"]
    main_band = max(0.0, min(salary, ni["upper_earnings_limit"]) - ni["primary_threshold"])
    upper_band = max(0.0, salary - ni["upper_earnings_limit"])
    return main_band * ni["main_rate"] + upper_band * ni["upper_rate"]


def student_loan(salary, plans, rules):
    """Sum of repayments for each plan, each at its rate above its threshold."""
    total = 0.0
    for plan in sorted(set(plans)):
        if plan not in rules["student_loan_plans"]:
            raise ValueError(f"Unknown student loan plan: {plan}")
        p = rules["student_loan_plans"][plan]
        total += max(0.0, salary - p["threshold"]) * p["rate"]
    return total


def calculate(salary, student_loan_plans=(), rules=None):
    """Works out deductions and take-home pay for an annual gross salary."""
    if rules is None:
        rules = load_rules()
    if salary < 0:
        raise ValueError("Salary cannot be negative.")

    allowance, taxable, basic, higher, additional = income_tax(salary, rules)
    tax = basic + higher + additional
    ni = national_insurance(salary, rules)
    loan = student_loan(salary, student_loan_plans, rules)
    total = tax + ni + loan

    return TaxResult(
        salary=float(salary),
        personal_allowance=allowance,
        taxable_income=taxable,
        basic_rate_tax=basic,
        higher_rate_tax=higher,
        additional_rate_tax=additional,
        income_tax=tax,
        national_insurance=ni,
        student_loan=loan,
        total_deductions=total,
        take_home=salary - total,
        effective_rate=(total / salary) if salary > 0 else 0.0,
    )
