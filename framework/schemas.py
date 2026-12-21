"""The response contract, written from the consumer's side. `extra="forbid"` makes a test fail
when the API adds, renames or drops a field without the contract being updated."""

from typing import Any, Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, NonNegativeInt, PositiveInt


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=False)


class HealthSchema(Contract):
    status: Literal["ok"]
    version: str


class EventSchema(Contract):
    id: UUID
    name: str
    venue: str
    starts_at: AwareDatetime
    capacity: PositiveInt
    price_cents: NonNegativeInt
    tickets_sold: NonNegativeInt
    available: NonNegativeInt


class BookingSchema(Contract):
    id: UUID
    event_id: UUID
    customer_email: str
    quantity: PositiveInt
    total_cents: NonNegativeInt
    status: Literal["confirmed", "cancelled"]
    created_at: AwareDatetime
    cancelled_at: AwareDatetime | None


class ErrorSchema(Contract):
    detail: str


class ValidationIssue(BaseModel):
    type: str
    loc: list[str | int]
    msg: str
    input: Any = None


class ValidationErrorSchema(Contract):
    detail: list[ValidationIssue]
