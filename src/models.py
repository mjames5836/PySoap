from pydantic import BaseModel, Field, field_validator, model_validator
from datetime import date
from typing import Optional

class CleanedRecord(BaseModel):
    # Field(alias=...) allows the CSV to have a different name than your variable
    id: int = Field(gt=0) # Must be greater than 0
    name: str
    last_accessed: date
    # Literal-style check: Status must be one of these three
    status: str = Field(default="active")
    email: Optional[str] = None

    @field_validator('status')
    @classmethod
    def validate_status(cls, v: str):
        allowed = {'active', 'inactive', 'archived'}
        if v.lower() not in allowed:
            raise ValueError(f"Status must be one of {allowed}")
        return v.lower()

    @model_validator(mode='after')
    def check_date_not_future(self) -> 'CleanedRecord':
        if self.last_accessed > date.today():
            raise ValueError("last_accessed cannot be in the future")
        return self
