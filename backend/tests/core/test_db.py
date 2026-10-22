from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select

from app.core.db import SessionLocal
from app.models import Customer


def test_kst_datetime_round_trip() -> None:
    # UTC 08:00 으로 넣어도 DB 에는 KST 17:00 으로 저장되고, 읽으면 +09:00 이 붙는다
    with SessionLocal() as session:
        customer = Customer(
            name="왕복 테스트", created_at=datetime(2026, 9, 30, 8, 0, tzinfo=UTC)
        )
        session.add(customer)
        session.flush()
        session.expire(customer)  # 메모리 값이 아니라 DB 에서 다시 읽게 한다

        loaded = session.scalars(
            select(Customer).where(Customer.id == customer.id)
        ).one()
        assert loaded.created_at.isoformat() == "2026-09-30T17:00:00+09:00"
        assert loaded.created_at.utcoffset() == timedelta(hours=9)
        session.rollback()


def test_naive_datetime_is_rejected() -> None:
    with SessionLocal() as session:
        session.add(Customer(name="naive", created_at=datetime(2026, 9, 30, 8, 0)))
        with pytest.raises(Exception, match="시간대가 없는 datetime"):
            session.flush()
        session.rollback()
