from pydantic import BaseModel, ConfigDict

class EquipmentCreate(BaseModel):
    name: str
    manufacturer: str | None = None
    model_number: str | None = None
    description: str | None = None


class EquipmentUpdate(BaseModel):
    name: str | None = None
    manufacturer: str | None = None
    model_number: str | None = None
    description: str | None = None


class EquipmentResponse(BaseModel):
    id: int
    name: str
    manufacturer: str | None = None
    model_number: str | None = None
    description: str | None = None

    model_config = ConfigDict(from_attributes=True)
