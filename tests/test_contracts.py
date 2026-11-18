import pytest
from pydantic import BaseModel, ValidationError


class ExamplePlan(BaseModel):
    objective: str
    steps: list[str]


def test_pydantic_contract_accepts_valid_payload() -> None:
    plan = ExamplePlan.model_validate({"objective": "Fix bug", "steps": ["Reproduce", "Patch"]})
    assert len(plan.steps) == 2


def test_pydantic_contract_rejects_invalid_payload() -> None:
    with pytest.raises(ValidationError):
        ExamplePlan.model_validate({"objective": "Fix bug", "steps": "not-a-list"})
