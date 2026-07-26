from datetime import date, datetime
from pydantic import BaseModel, Field


class HabitBase(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None
    icon: str = "✨"
    color: str = "#7c3aed"
    frequency: str = "daily"
    weekdays: list[int] | None = None
    weekly_target: int | None = Field(default=None, ge=1, le=7)
    reminder_time: str | None = None
    grace_enabled: bool = True


class HabitCreate(HabitBase):
    pass


class HabitUpdate(HabitBase):
    archived: bool = False


class CheckinSet(BaseModel):
    date: date
    completed: bool = True


class CheckinOut(BaseModel):
    date: date
    completed: bool
    model_config = {"from_attributes": True}


class HabitOut(HabitBase):
    id: int
    archived: bool
    created_at: datetime
    current_streak: int = 0
    longest_streak: int = 0
    checkins: list[CheckinOut] = []
    model_config = {"from_attributes": True}


class HabitStats(BaseModel):
    habit: HabitOut
    rates: dict[str, float]
