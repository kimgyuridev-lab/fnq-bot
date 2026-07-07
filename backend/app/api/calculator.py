import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.chat import CalculatorLog, User
from app.schemas.chat import WeeklyHolidayRequest, WeeklyHolidayResponse
from app.services.calculator import calculate_weekly_holiday_allowance


router = APIRouter(prefix="/api/calculator", tags=["calculator"])


@router.post("/weekly-holiday", response_model=WeeklyHolidayResponse)
def weekly_holiday(
    payload: WeeklyHolidayRequest,
    db: Session = Depends(get_db),
) -> WeeklyHolidayResponse:
    user = db.get(User, payload.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    result = calculate_weekly_holiday_allowance(
        hourly_wage=payload.hourly_wage,
        weekly_hours=payload.weekly_hours,
        attended_all_scheduled_days=payload.attended_all_scheduled_days,
    )
    db.add(
        CalculatorLog(
            user_id=payload.user_id,
            calc_type="WEEKLY_HOLIDAY",
            input_params=json.dumps(payload.model_dump(), ensure_ascii=False),
            calc_result=result["calculated_allowance"],
        )
    )
    db.commit()
    return WeeklyHolidayResponse(**result)
