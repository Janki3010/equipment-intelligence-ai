from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.equipment import Equipment
from app.schemas.equipment import EquipmentCreate, EquipmentUpdate

class EquipmentRepository:
    def create_equipment(self, db: Session, equipment_data: EquipmentCreate):
        equipment = Equipment(**equipment_data.model_dump())

        db.add(equipment)
        db.commit()
        db.refresh(equipment)

        return equipment


    def get_equipment_by_id(self, db: Session, equipment_id: int):
        return db.query(Equipment).filter(
            Equipment.id == equipment_id
        ).first()


    def get_all_equipment(
            self,
            db: Session,
            skip: int = 0,
            limit: int = 10,
            search: str | None = None,
            manufacturer: str | None = None,
    ):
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

        return query.offset(skip).limit(limit).all()

    def update_equipment(
            self,
        db: Session,
        equipment: Equipment,
        equipment_data: EquipmentUpdate,
    ):
        update_data = equipment_data.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            setattr(equipment, key, value)

        db.commit()
        db.refresh(equipment)

        return equipment


    def delete_equipment(self, db: Session, equipment: Equipment):
        db.delete(equipment)
        db.commit()

        return True
