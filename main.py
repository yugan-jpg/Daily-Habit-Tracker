from contextlib import asynccontextmanager
from datetime import date, datetime, time, timedelta
import random
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import Base, SessionLocal, engine, get_db
from models import Habit, Checkin
from schemas import HabitCreate, HabitUpdate, CheckinSet, HabitOut, HabitStats
import crud
from streaks import is_due


def seed(db: Session):
    if db.query(Habit).count(): return
    samples = [
        {"name": "Morning run", "description": "A little fresh air before work", "icon": "🏃", "color": "#f97316", "frequency": "daily", "reminder_time": "07:00"},
        {"name": "Read", "description": "Read something worth remembering", "icon": "📚", "color": "#8b5cf6", "frequency": "daily", "reminder_time": "21:00"},
        {"name": "Strength training", "description": "Build consistency, not perfection", "icon": "💪", "color": "#10b981", "frequency": "weekly", "weekly_target": 3, "reminder_time": "18:00"},
    ]
    today = date.today()
    for index, values in enumerate(samples):
        habit = Habit(**values, created_at=datetime.combine(today - timedelta(days=60), time(9)))
        db.add(habit); db.flush()
        for n in range(60):
            d = today - timedelta(days=n)
            probability = .78 if index < 2 else .48
            if random.Random(index * 1000 + n).random() < probability:
                db.add(Checkin(habit_id=habit.id, date=d, completed=True))
    db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()
    yield


app = FastAPI(title="Streaks API", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


def get_habit(db: Session, habit_id: int) -> Habit:
    habit = db.get(Habit, habit_id)
    if not habit: raise HTTPException(404, "Habit not found")
    return habit


@app.get("/api/habits", response_model=list[HabitOut])
def list_habits(include_archived: bool = False, db: Session = Depends(get_db)):
    q = db.query(Habit)
    if not include_archived: q = q.filter_by(archived=False)
    return [crud.as_habit_out(h) for h in q.order_by(Habit.created_at.desc()).all()]


@app.post("/api/habits", response_model=HabitOut, status_code=201)
def add_habit(data: HabitCreate, db: Session = Depends(get_db)): return crud.as_habit_out(crud.create_habit(db, data))


@app.put("/api/habits/{habit_id}", response_model=HabitOut)
def edit_habit(habit_id: int, data: HabitUpdate, db: Session = Depends(get_db)): return crud.as_habit_out(crud.update_habit(db, get_habit(db, habit_id), data))


@app.delete("/api/habits/{habit_id}", status_code=204)
def delete_habit(habit_id: int, db: Session = Depends(get_db)):
    db.delete(get_habit(db, habit_id)); db.commit()


@app.put("/api/habits/{habit_id}/checkin", response_model=HabitOut)
def checkin(habit_id: int, data: CheckinSet, db: Session = Depends(get_db)):
    habit = get_habit(db, habit_id)
    crud.set_checkin(db, habit_id, data.date, data.completed)
    db.refresh(habit); return crud.as_habit_out(habit)


@app.get("/api/habits/{habit_id}/stats", response_model=HabitStats)
def stats(habit_id: int, db: Session = Depends(get_db)):
    habit = get_habit(db, habit_id); today = date.today(); completed = {c.date for c in habit.checkins if c.completed}
    rates = {}
    weekdays = [int(x) for x in habit.weekdays.split(",")] if habit.weekdays else None
    for span in (30, 90, 365):
        days = [today - timedelta(days=i) for i in range(span)]
        if habit.frequency == "weekly": denominator = span; numerator = sum(d in completed for d in days)
        else:
            due = [d for d in days if d >= habit.created_at.date() and is_due(d, habit.frequency, weekdays)]
            denominator = len(due); numerator = sum(d in completed for d in due)
        rates[str(span)] = round(100 * numerator / denominator, 1) if denominator else 0
    return {"habit": crud.as_habit_out(habit), "rates": rates}


@app.get("/api/export")
def export_data(db: Session = Depends(get_db)):
    return {"exported_at": date.today().isoformat(), "habits": [crud.as_habit_out(h) for h in db.query(Habit).all()]}
