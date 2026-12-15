from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Quantity = Annotated[int, Field(gt=0, le=10000)]


class EquipmentCreate(BaseModel):
    name: Name
    quantity: Quantity


class EquipmentRename(BaseModel):
    name: Name


class Restock(BaseModel):
    quantity: Quantity


class EquipmentView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    total: int
    available: int


class RentalCreate(BaseModel):
    equipment_id: Annotated[int, Field(gt=0)]
    borrower: Name
    quantity: Quantity


class RentalView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    equipment_id: int
    borrower: str
    quantity: int
    returned: bool
