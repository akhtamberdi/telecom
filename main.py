from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from sqlalchemy.orm import Session

from database import UsageEvent, User, engine, write_session

app = FastAPI(title="Учёт мобильного трафика")
USER_ID = 1


class Usage(BaseModel):
    event_id: str
    mb: int = Field(strict=True, gt=0)


def get_user(db: Session) -> User:
    user = db.get(User, USER_ID)
    if user is None:
        raise HTTPException(status_code=404, detail="Абонент не найден")
    return user


@app.get("/balance")
def get_balance():
    with Session(engine) as db:
        user = get_user(db)
        return {"remaining_mb": user.remaining_mb}


@app.post("/usage")
def record_usage(usage: Usage):
    with write_session() as db:
        user = get_user(db)
        event = db.get(UsageEvent, (user.id, usage.event_id))
        if event is not None:
            return {"remaining_mb": user.remaining_mb}

        if usage.mb > user.remaining_mb:
            raise HTTPException(status_code=409, detail="Недостаточно трафика")

        user.remaining_mb -= usage.mb
        db.add(UsageEvent(user_id=user.id, event_id=usage.event_id, mb=usage.mb))
        return {"remaining_mb": user.remaining_mb}
