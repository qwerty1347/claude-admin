from sqlalchemy import func, select

from app.core.db import SessionLocal
from app.seeds import dashboard
from tests.conftest import FIXED_NOW


def row_counts() -> dict[str, int]:
    with SessionLocal() as session:
        return {
            model.__tablename__: session.scalar(select(func.count()).select_from(model))
            or 0
            for model in dashboard.SEED_MODELS
        }


def test_seed_is_idempotent() -> None:
    # 다시 실행해도 비우고 넣으므로 행 수가 같다
    before = row_counts()
    with SessionLocal() as session:
        dashboard.seed(session, FIXED_NOW)
        session.commit()
    assert row_counts() == before
    assert before["orders"] == 45
    assert before["hourly_visits"] == 168
