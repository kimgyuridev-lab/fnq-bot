def calculate_weekly_holiday_allowance(
    hourly_wage: int,
    weekly_hours: float,
    attended_all_scheduled_days: bool = True,
) -> dict:
    is_eligible = weekly_hours >= 15 and attended_all_scheduled_days
    allowance = int((weekly_hours / 5) * hourly_wage) if is_eligible else 0

    if not attended_all_scheduled_days:
        desc = "계약된 근무일에 결근이 있어 주휴수당 대상이 아닙니다."
    elif weekly_hours < 15:
        desc = "일주일 소정근로시간이 15시간 미만이므로 주휴수당 대상이 아닙니다."
    else:
        desc = "일주일 소정근로시간이 15시간 이상이고 개근했으므로 주휴수당 대상입니다."

    return {
        "is_eligible": is_eligible,
        "calculated_allowance": allowance,
        "formula": f"({weekly_hours:g}시간 / 5) * {hourly_wage:,}원",
        "desc": desc,
    }
