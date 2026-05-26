from pydantic import BaseModel


class LeaveBalanceResponse(BaseModel):
    leave_type: str
    total_days: float
    used_days: float
    remaining_days: float
    year: int

    class Config:
        from_attributes = True
