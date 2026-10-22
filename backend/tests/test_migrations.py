from alembic import command

from tests.conftest import alembic_config


def test_migrations_match_models() -> None:
    # conftest 가 upgrade head 로 만든 테스트 DB 와 모델이 같아야 한다 (모델만 고치고 리비전을 안 만든 경우 실패)
    command.check(alembic_config())
