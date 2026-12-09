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
    ):
        return self.equipment_service.create_equipment(equipment_data)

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
    ):
        return self.equipment_service.get_all_equipment(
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
    ):
        equipment = self.equipment_service.get_equipment(equipment_id)

        if not equipment:
            raise HTTPException(
                status_code=404,
                detail="Equipment not found",
            )

        return equipment


    @equipment_router.put(
        "/{equipment_id}",
    )
    def update_equipment(
        self,
        equipment_id: int,
        equipment_data: EquipmentUpdate,
    ):
        equipment = self.equipment_service.update_equipment(
            equipment_id, equipment_data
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
    ):
        deleted = self.equipment_service.delete_equipment(equipment_id)

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Equipment not found",
            )

        return {"message": "Equipment deleted successfully"}
