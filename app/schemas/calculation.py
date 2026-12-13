from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator, model_validator


class CalculationType(str, Enum):
    ADD = "add"
    SUB = "sub"
    MULTIPLY = "multiply"
    DIVIDE = "divide"
    POWER = "power"
    MODULUS = "modulus"


class CalculationCreate(BaseModel):
    type: CalculationType
    inputs: list[float] = Field(..., min_length=2)

    @field_validator("type", mode="before")
    @classmethod
    def normalize_type(cls, v):
        if isinstance(v, str):
            return v.strip().lower()
        return v

    @model_validator(mode="after")
    def validate_operands(self):
        if self.type in (CalculationType.DIVIDE, CalculationType.MODULUS):
            if any(x == 0 for x in self.inputs[1:]):
                raise ValueError(f"{self.type.value} by zero is not allowed")
        return self


class CalculationUpdate(BaseModel):
    type: CalculationType
    inputs: list[float] = Field(..., min_length=2)

    @field_validator("type", mode="before")
    @classmethod
    def normalize_type(cls, v):
        if isinstance(v, str):
            return v.strip().lower()
        return v

    @model_validator(mode="after")
    def validate_operands(self):
        if self.type in (CalculationType.DIVIDE, CalculationType.MODULUS):
            if any(x == 0 for x in self.inputs[1:]):
                raise ValueError(f"{self.type.value} by zero is not allowed")
        return self


class CalculationRead(BaseModel):
    id: str
    type: str
    inputs: list[float]
    result: float
    user_id: str
    created_at: datetime

    model_config = {"from_attributes": True}


class CalculationSummary(BaseModel):
    total_calculations: int
    average_operand: float
    average_result: float
    highest_result: Optional[float] = None
    most_used_operation: Optional[str] = None
    operation_counts: dict[str, int]
