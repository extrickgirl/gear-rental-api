from unittest.mock import create_autospec

import pytest

from rental_api.main import health
from rental_api.routers import equipment, rentals
from rental_api.schemas import EquipmentCreate, EquipmentRename, RentalCreate, Restock
from rental_api.services import RentalService


def test_health_handler():
    assert health() == {'status': 'ok'}


@pytest.mark.parametrize('handler,method,args,expected_args', [
    (equipment.list_equipment, 'list_equipment', (), ()),
    (equipment.create_equipment, 'create_equipment', (EquipmentCreate(name='Tripod', quantity=2),), (EquipmentCreate(name='Tripod', quantity=2),)),
    (equipment.get_equipment, 'get_equipment', (1,), (1,)),
    (equipment.rename_equipment, 'rename_equipment', (1, EquipmentRename(name='New')), (1, EquipmentRename(name='New'))),
    (equipment.restock, 'restock', (1, Restock(quantity=2)), (1, Restock(quantity=2))),
    (equipment.delete_equipment, 'delete_equipment', (1,), (1,)),
    (rentals.list_rentals, 'list_rentals', (), (None,)),
    (rentals.rent, 'rent', (RentalCreate(equipment_id=1, borrower='Alex', quantity=1),), (RentalCreate(equipment_id=1, borrower='Alex', quantity=1),)),
    (rentals.get_rental, 'get_rental', (7,), (7,)),
    (rentals.return_rental, 'return_rental', (7,), (7,)),
])
def test_route_handler(handler, method, args, expected_args):
    service = create_autospec(RentalService, instance=True)
    mock_method = getattr(service, method)
    result = handler(*args, service=service)
    mock_method.assert_called_once_with(*expected_args)
    if method == 'delete_equipment':
        assert result.status_code == 204
        assert result.body == b''
    else:
        assert result is mock_method.return_value


def test_list_rentals_with_filter():
    service = create_autospec(RentalService, instance=True)
    assert rentals.list_rentals(service, returned=False) is service.list_rentals.return_value
    service.list_rentals.assert_called_once_with(False)
