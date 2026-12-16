# backend 규칙

루트 `CLAUDE.md` 의 「개발 방향」(실무형·공통 모듈)을 따른다. 상세 계획·이유는 `docs/2 BACKEND-PLAN.md`.

## 시각

```
DB (KST DATETIME) ──KSTDateTime──▶ 파이썬 datetime(+09:00) ──KSTDateTimeStr──▶ JSON "2026-09-30 13:42:00"
```

- DB 컬럼은 `app.core.db.KSTDateTime`. 시간대 없는(naive) datetime 은 저장하지 않는다 (에러).
- 응답 스키마의 시각 필드는 `app.schemas.common.KSTDateTimeStr` ("Y-m-d H:i:s", KST, 오프셋 없음).
  필드마다 `field_serializer` 를 만들지 않는다.
- 현재 시각은 `app.core.clock.now()` 만 쓴다 (`datetime.now()` 직접 호출 금지). UTC 가 필요한 외부 연동만 `clock.utcnow()`.
- 날짜만 있는 값(일자 집계 등)은 `date` / DB `DATE`.

## 스키마

- 요청·응답 스키마는 `CamelModel` 을 상속한다 (파이썬 snake_case, JSON camelCase).
- 응답은 공통 틀 `ApiResponse[T]` / `ApiError` 로 감싼다.
- 여러 스키마에서 쓰는 타입은 `app/schemas/common.py` 에 한 번만 둔다.
- 대시보드 스키마는 프론트 `src/types/dashboard.ts` 와 함께 수정한다.

## 코드 스타일

- ruff 가 자동 강제한다: Claude 편집은 `.claude/hooks/ruff.sh`, 커밋은 pre-commit.
- `pyproject.toml` 의 isort `known-first-party = ["app"]` 를 지우지 않는다 (pre-commit 이 루트에서 실행될 때 import 그룹이 깨진다).
