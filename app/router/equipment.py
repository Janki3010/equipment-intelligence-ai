from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from fastapi_restful.cbv import cbv
from app.database.database import get_db
from app.schemas.equipment import (
    EquipmentCreate,
    EquipmentUpdate,
    EquipmentResponse,
)
from app.services.equipment_service import EquipmentService


equipment_router = APIRouter(prefix="/equipment", tags=["Equipment"],)


@cbv(equipment_router)
class EquipmentRouter:
    def __init__(self):
        self.equipment_service = EquipmentService()

    @equipment_router.post(
        "/",
        response_model=EquipmentResponse,
        status_code=status.HTTP_201_CREATED,
    )
    def create_equipment(
        self,
        equipment_data: EquipmentCreate,
        db: Session = Depends(get_db),
    ):
        return self.equipment_service.create_equipment(db, equipment_data)

    from fastapi import Query

    @equipment_router.get(
        "/",
        response_model=list[EquipmentResponse],
    )
    def get_all_equipment(
            self,
            skip: int = Query(default=0, ge=0),
            limit: int = Query(default=10, ge=1, le=100),
            search: str | None = None,
            manufacturer: str | None = None,
            db: Session = Depends(get_db),
    ):
        return self.equipment_service.get_all_equipment(
            db=db,
            skip=skip,
            limit=limit,
            search=search,
            manufacturer=manufacturer,
        )

    @equipment_router.get(
        "/{equipment_id}",
        response_model=EquipmentResponse,
    )
    def get_equipment(
        self,
        equipment_id: int,
        db: Session = Depends(get_db),
    ):
        equipment = self.equipment_service.get_equipment(db, equipment_id)

        if not equipment:
            raise HTTPException(
                status_code=404,
                detail="Equipment not found",
            )

        return equipment


    @equipment_router.put(
        "/{equipment_id}",
        response_model=EquipmentResponse,
    )
    def update_equipment(
        self,
        equipment_id: int,
        equipment_data: EquipmentUpdate,
        db: Session = Depends(get_db),
    ):
        equipment = self.equipment_service.update_equipment(
            db, equipment_id, equipment_data
        )

        if not equipment:
            raise HTTPException(
                status_code=404,
                detail="Equipment not found",
            )

        return equipment


    @equipment_router.delete("/{equipment_id}")
    def delete_equipment(
        self,
        equipment_id: int,
        db: Session = Depends(get_db),
    ):
        deleted = self.equipment_service.delete_equipment(db, equipment_id)

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Equipment not found",
            )

        return {"message": "Equipment deleted successfully"}
