"""테스트는 개발 DB 가 아니라 <DB이름>_test 에서 돈다.

- 시작할 때 테스트 DB 를 비우고 alembic upgrade head 로 테이블을 만든다 (마이그레이션 검증 겸).
- 고정 시각 FIXED_NOW 로 시드해서, 언제 돌려도 결과가 같다.
- 로컬(127.0.0.1)과 컨테이너(mysql) 둘 다 같은 방식으로 동작한다 (DATABASE_URL 의 DB 이름만 바꾼다).
"""

from collections.abc import Generator
from datetime import datetime
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import make_url, text

from app.core.config import settings

# app.core.db 가 엔진을 만들기 전에 DB 이름을 바꿔야 하므로, app 의 나머지는 이 아래에서 import 한다
_url = make_url(settings.DATABASE_URL)
if not (_url.database or "").endswith("_test"):
    _url = _url.set(database=f"{_url.database}_test")
settings.DATABASE_URL = _url.render_as_string(hide_password=False)

from fastapi.testclient import TestClient  # noqa: E402

from app.core import clock  # noqa: E402
from app.core.db import Base, SessionLocal, sync_engine  # noqa: E402
from app.main import app  # noqa: E402
from app.seeds import seed_all  # noqa: E402

FIXED_NOW = datetime(2026, 9, 30, 13, 50, tzinfo=settings.tz)
"""mock 스냅샷 기준 시각. 대시보드 기대값(5.9%, 13:42 주문 등)이 이 시각 기준이다"""

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


def alembic_config() -> Config:
    return Config(str(ALEMBIC_INI))


@pytest.fixture(scope="session", autouse=True)
def test_database() -> None:
    """테스트 DB 를 비우고 마이그레이션으로 테이블을 만든 뒤 고정 시각으로 시드한다."""
    assert sync_engine.url.database and sync_engine.url.database.endswith("_test")
    Base.metadata.drop_all(sync_engine)
    with sync_engine.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS alembic_version"))
    command.upgrade(alembic_config(), "head")
    with SessionLocal() as session:
        seed_all(session, FIXED_NOW)
        session.commit()


@pytest.fixture
def fixed_now(monkeypatch: pytest.MonkeyPatch) -> datetime:
    """clock.now() 를 FIXED_NOW 로 고정한다. 시드 기준 시각에 맞춰 조회하는 테스트에 쓴다."""
    monkeypatch.setattr(clock, "now", lambda: FIXED_NOW)
    return FIXED_NOW


@pytest.fixture(scope="module")
def client() -> Generator[TestClient]:
    with TestClient(app) as c:
        yield c
