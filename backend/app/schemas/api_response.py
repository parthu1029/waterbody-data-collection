from typing import Generic, TypeVar, Optional
from pydantic.generics import GenericModel

T = TypeVar("T")


class SuccessResponse(GenericModel, Generic[T]):
    success: bool = True
    data: T


class ErrorResponse(GenericModel):
    success: bool = False
    error: dict
