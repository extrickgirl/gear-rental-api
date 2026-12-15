from typing import Annotated

from fastapi import APIRouter, Depends, Path, Response

from ..database import get_service
from ..schemas import EquipmentCreate, EquipmentRename, EquipmentView, Restock
from ..services import RentalService

router = APIRouter(prefix='/equipment', tags=['Equipment'])
Service = Annotated[RentalService, Depends(get_service)]
Id = Annotated[int, Path(gt=0)]


@router.get('', response_model=list[EquipmentView])
def list_equipment(service: Service):
    return service.list_equipment()


@router.post('', response_model=EquipmentView, status_code=201)
def create_equipment(data: EquipmentCreate, service: Service):
    return service.create_equipment(data)


@router.get('/{equipment_id}', response_model=EquipmentView)
def get_equipment(equipment_id: Id, service: Service):
    return service.get_equipment(equipment_id)


@router.patch('/{equipment_id}', response_model=EquipmentView)
def rename_equipment(equipment_id: Id, data: EquipmentRename, service: Service):
    return service.rename_equipment(equipment_id, data)


@router.post('/{equipment_id}/restock', response_model=EquipmentView)
def restock(equipment_id: Id, data: Restock, service: Service):
    return service.restock(equipment_id, data)


@router.delete('/{equipment_id}', status_code=204)
def delete_equipment(equipment_id: Id, service: Service):
    service.delete_equipment(equipment_id)
    return Response(status_code=204)
