"""모든 API 가 공유하는 스키마: camelCase 베이스, 공통 응답 틀."""

from datetime import datetime
from typing import Annotated

from fastapi import status
from pydantic import BaseModel, ConfigDict, PlainSerializer
from pydantic.alias_generators import to_camel

# 응답 JSON 에서 "Y-m-d H:i:s" 로 내보내는 시각. DB 에서 읽은 값은 이미 KST 라 형식만 바꾼다.
# (DB 컬럼 타입 app.core.db.KSTDateTime 과는 다른 것)
KSTDateTimeStr = Annotated[
    datetime,
    PlainSerializer(lambda v: v.strftime("%Y-%m-%d %H:%M:%S"), return_type=str),
]


class CamelModel(BaseModel):
    """파이썬에서는 snake_case, JSON 에서는 camelCase (FastAPI 는 응답을 by_alias 로 직렬화한다)."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        validate_by_name=True,
        # 기본값이 있는 필드도 응답에는 항상 들어가므로 OpenAPI 응답 스키마에서 필수로 표시한다
        # (예: ApiResponse.statusCode, ApiError.errors). 요청 스키마에서는 그대로 선택 필드.
        json_schema_serialization_defaults_required=True,
    )


# 성공·실패 판별은 HTTP 상태 코드로 한다. statusCode 는 같은 값을 본문에 한 번 더 적은 것.


class ApiResponse[T](CamelModel):
    """성공 응답: {"statusCode": 200, "code": "OK", "data": ...}"""

    status_code: int = status.HTTP_200_OK
    code: str = "OK"
    data: T


class Page[T](CamelModel):
    """목록 응답의 data: {"total": 42, "items": [...]}. 목록 API 는 모두 ApiResponse[Page[T]] 로 쓴다."""

    total: int
    """offset·limit 과 무관한 전체 개수"""
    items: list[T]


class FieldError(CamelModel):
    field: str
    """오류 위치. 예: query.page, body.items.0.name"""
    message: str


class ApiError(CamelModel):
    """실패 응답: {"statusCode": 422, "code": "VALIDATION_ERROR", "message": ..., "errors": [...]}"""

    status_code: int
    code: str
    """프론트가 분기하는 기계용 값. 예: NOT_FOUND, ORDER_ALREADY_SHIPPED"""
    message: str
    """사람에게 보여주는 문구"""
    errors: list[FieldError] = []
    """필드별 오류. 없으면 빈 배열"""
