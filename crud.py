from datetime import date, timedelta
from sqlalchemy.orm import Session
from models import Habit, Checkin
from schemas import HabitCreate, HabitUpdate
from streaks import daily_streak, weekly_streak, is_due


def as_habit_out(habit: Habit, today: date = date.today()) -> dict:
    checkins = sorted(habit.checkins, key=lambda c: c.date)
    completed = [c.date for c in checkins if c.completed]
    if habit.frequency == "weekly":
        current, longest = weekly_streak(completed, habit.weekly_target or 1, habit.created_at.date(), today)
    else:
        weekdays = [int(x) for x in habit.weekdays.split(",")] if habit.weekdays else None
        start = habit.created_at.date()
        due = [start + timedelta(days=i) for i in range((today - start).days + 1) if is_due(start + timedelta(days=i), habit.frequency, weekdays)]
        current, longest = daily_streak(completed, due, habit.grace_enabled, today)
    return {"id": habit.id, "name": habit.name, "description": habit.description, "icon": habit.icon, "color": habit.color, "frequency": habit.frequency, "weekdays": [int(x) for x in habit.weekdays.split(",")] if habit.weekdays else None, "weekly_target": habit.weekly_target, "reminder_time": habit.reminder_time, "grace_enabled": habit.grace_enabled, "archived": habit.archived, "created_at": habit.created_at, "current_streak": current, "longest_streak": longest, "checkins": [{"date": c.date, "completed": c.completed} for c in checkins]}


def create_habit(db: Session, data: HabitCreate) -> Habit:
    habit = Habit(**data.model_dump(exclude={"weekdays"}), weekdays=",".join(map(str, data.weekdays)) if data.weekdays else None)
    db.add(habit); db.commit(); db.refresh(habit); return habit


def update_habit(db: Session, habit: Habit, data: HabitUpdate) -> Habit:
    values = data.model_dump()
    values["weekdays"] = ",".join(map(str, values["weekdays"])) if values["weekdays"] else None
    for key, value in values.items(): setattr(habit, key, value)
    db.commit(); db.refresh(habit); return habit


def set_checkin(db: Session, habit_id: int, day: date, completed: bool) -> Checkin | None:
    row = db.query(Checkin).filter_by(habit_id=habit_id, date=day).first()
    if completed:
        if row: row.completed = True
        else: row = Checkin(habit_id=habit_id, date=day, completed=True); db.add(row)
    elif row:
        db.delete(row); row = None
    db.commit()
    return row
