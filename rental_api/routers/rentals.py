from typing import Annotated

from fastapi import APIRouter, Depends, Path

from ..database import get_service
from ..schemas import RentalCreate, RentalView
from ..services import RentalService

router = APIRouter(prefix='/rentals', tags=['Rentals'])
Service = Annotated[RentalService, Depends(get_service)]
Id = Annotated[int, Path(gt=0)]


@router.get('', response_model=list[RentalView])
def list_rentals(service: Service, returned: bool | None = None):
    return service.list_rentals(returned)


@router.post('', response_model=RentalView, status_code=201)
def rent(data: RentalCreate, service: Service):
    return service.rent(data)


@router.get('/{rental_id}', response_model=RentalView)
def get_rental(rental_id: Id, service: Service):
    return service.get_rental(rental_id)


@router.post('/{rental_id}/return', response_model=RentalView)
def return_rental(rental_id: Id, service: Service):
    return service.return_rental(rental_id)
