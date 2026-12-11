"""Tests use values worked out by hand from the published rules.

Each comment shows the working so a reader can check the expected figure.
"""
import pytest

from uk_tax import calculate
from uk_tax.rules import load_rules

RULES = load_rules()


def test_no_tax_at_personal_allowance():
    # Allowance £12,570 covers the whole salary: no income tax, no NI.
    r = calculate(12570)
    assert r.income_tax == 0
    assert r.national_insurance == 0
    assert r.take_home == pytest.approx(12570)


def test_top_of_basic_rate_band():
    # Taxable 37,700 x 20% = 7,540.
    # NI: 8% x (50,270 - 12,570) = 8% x 37,700 = 3,016.
    r = calculate(50270)
    assert r.income_tax == pytest.approx(7540)
    assert r.national_insurance == pytest.approx(3016)
    assert r.take_home == pytest.approx(39714)


def test_full_allowance_at_100000():
    # No taper at exactly £100,000.
    # Taxable 87,430: basic 7,540 + higher 49,730 x 40% (19,892) = 27,432.
    # NI: 3,016 + 2% x 49,730 (994.60) = 4,010.60.
    r = calculate(100000)
    assert r.personal_allowance == 12570
    assert r.income_tax == pytest.approx(27432)
    assert r.national_insurance == pytest.approx(4010.6)
    assert r.take_home == pytest.approx(68557.4)


def test_allowance_reduced_at_110000():
    # Allowance = 12,570 - (110,000 - 100,000) / 2 = 7,570.
    # Taxable 102,430: basic 7,540 + higher 64,730 x 40% (25,892) = 33,432.
    # NI: 3,016 + 2% x 59,730 (1,194.60) = 4,210.60.
    r = calculate(110000)
    assert r.personal_allowance == pytest.approx(7570)
    assert r.income_tax == pytest.approx(33432)
    assert r.take_home == pytest.approx(72357.4)


def test_allowance_gone_at_125140():
    # Allowance = 12,570 - 12,570 = 0. Additional rate starts above 125,140 only.
    # Taxable 125,140: basic 7,540 + higher (125,140 - 37,700 = 87,440) x 40% (34,976) = 42,516.
    r = calculate(125140)
    assert r.personal_allowance == 0
    assert r.additional_rate_tax == 0
    assert r.income_tax == pytest.approx(42516)


def test_additional_rate_just_above_125140():
    # Taxable 130,000: basic 7,540 + higher 87,440 x 40% (34,976)
    # + additional 4,860 x 45% (2,187) = 44,703.
    r = calculate(130000)
    assert r.income_tax == pytest.approx(44703)


def test_additional_rate_at_150000():
    # Taxable 150,000: basic 7,540 + higher 87,440 x 40% (34,976)
    # + additional 24,860 x 45% (11,187) = 53,703.
    # NI: 3,016 + 2% x 99,730 (1,994.60) = 5,010.60.
    r = calculate(150000)
    assert r.personal_allowance == 0
    assert r.additional_rate_tax == pytest.approx(11187)
    assert r.income_tax == pytest.approx(53703)
    assert r.take_home == pytest.approx(91286.4)


def test_student_loan_plan_2():
    # 9% x (50,000 - 28,470) = 1,937.70.
    r = calculate(50000, ["plan_2"])
    assert r.student_loan == pytest.approx(1937.7)


def test_student_loan_below_threshold_is_zero():
    r = calculate(20000, ["plan_2"])
    assert r.student_loan == 0


def test_postgraduate_loan_uses_its_own_rate():
    # 6% x (30,000 - 21,000) = 540.
    r = calculate(30000, ["postgraduate"])
    assert r.student_loan == pytest.approx(540)


def test_deductions_and_take_home_add_up():
    r = calculate(75000, ["plan_2", "postgraduate"])
    assert r.total_deductions + r.take_home == pytest.approx(75000)


def test_negative_salary_is_rejected():
    with pytest.raises(ValueError):
        calculate(-1)


def test_unknown_plan_is_rejected():
    with pytest.raises(ValueError):
        calculate(50000, ["plan_99"])
