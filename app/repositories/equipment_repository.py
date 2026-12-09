
from sqlalchemy import or_

from app.database.database import get_db
from app.models.equipment import Equipment
from app.schemas.equipment import EquipmentCreate, EquipmentUpdate
from app.repositories.base_repository import BaseRepository


class EquipmentRepository(BaseRepository):

    def __init__(self):
        super().__init__(Equipment)

    def create_equipment(self, equipment_data: EquipmentCreate):
        equipment = Equipment(**equipment_data.model_dump())

        return self.save(equipment)

    def get_equipment_by_id(self, equipment_id: int):
        return self.get_by_id(equipment_id)

    def get_all_equipment(
        self,
        skip: int = 0,
        limit: int = 10,
        search: str | None = None,
        manufacturer: str | None = None,
    ):
        filters = {}

        with get_db() as db:
            query = db.query(Equipment)

            if search:
                query = query.filter(
                    or_(
                        Equipment.name.ilike(f"%{search}%"),
                        Equipment.model_number.ilike(f"%{search}%"),
                    )
                )

            if manufacturer:
                query = query.filter(
                    Equipment.manufacturer.ilike(f"%{manufacturer}%")
                )

            return (
                query
                .offset(skip)
                .limit(limit)
                .all()
            )

    def update_equipment(
        self,
        equipment_id,
        equipment_data: EquipmentUpdate,
    ):
        update_equipment_data = equipment_data.model_dump(exclude_unset=True)
        return self.update_by_id(equipment_id, update_equipment_data)

    def delete_equipment(self, equipment_id):
        return self.delete_by_id(equipment_id)
