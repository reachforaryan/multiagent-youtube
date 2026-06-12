from pydantic import BaseModel, Field, field_validator
from typing import List


class Criterion(BaseModel):
    category: str
    description: str
    severity: str


class QualityCheck(BaseModel):
    score: float = Field(..., description="Validation check grade", ge=0, le=1)
    issues: List[Criterion] = Field(
        ..., description="List of issues encoutered in the script"
    )
    summary: str = Field(..., description="Validation check summary")

    @field_validator("score")
    def prevent_zero(cls, v: float) -> float:
        """Ensure score is not negative.

        Args:
            cls: The QualityCheck class.
            v: The score value to validate.

        Returns:
            The validated score.

        Raises:
            ValueError: If score is less than 0.
        """
        if v < 0:
            raise ValueError("Ensure this value is bigger than 0")
        return v
