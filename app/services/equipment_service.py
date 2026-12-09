from sqlalchemy.orm import Session

from app.schemas.equipment import EquipmentCreate, EquipmentUpdate
from app.repositories.equipment_repository import EquipmentRepository

class EquipmentService:
    def __init__(self):
        self.equipment_repository = EquipmentRepository()


    def create_equipment(self, equipment_data: EquipmentCreate):
        return self.equipment_repository.create_equipment(equipment_data)

    def get_equipment(self, equipment_id: int):
        return self.equipment_repository.get_equipment_by_id(equipment_id)

    def get_all_equipment(
            self,
            skip: int = 0,
            limit: int = 10,
            search: str | None = None,
            manufacturer: str | None = None,
    ):
        return self.equipment_repository.get_all_equipment(
            skip=skip,
            limit=limit,
            search=search,
            manufacturer=manufacturer,
        )

    def update_equipment(
            self,
            equipment_id: int,
            equipment_data: EquipmentUpdate,
    ):
        return self.equipment_repository.update_equipment(equipment_id, equipment_data)

    def delete_equipment(self, equipment_id: int):
        return self.equipment_repository.delete_equipment(equipment_id)