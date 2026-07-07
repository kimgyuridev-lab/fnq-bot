from app.services.calculator import calculate_weekly_holiday_allowance


def test_weekly_holiday_allowance_eligible() -> None:
    result = calculate_weekly_holiday_allowance(10320, 15, True)

    assert result["is_eligible"] is True
    assert result["calculated_allowance"] == 30960


def test_weekly_holiday_allowance_under_15_hours() -> None:
    result = calculate_weekly_holiday_allowance(10320, 14.5, True)

    assert result["is_eligible"] is False
    assert result["calculated_allowance"] == 0


def test_weekly_holiday_allowance_absent() -> None:
    result = calculate_weekly_holiday_allowance(10320, 20, False)

    assert result["is_eligible"] is False
    assert result["calculated_allowance"] == 0
