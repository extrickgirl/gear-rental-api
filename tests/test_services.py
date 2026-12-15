from unittest.mock import create_autospec

import pytest

from rental_api.models import Equipment, Rental
from rental_api.repository import Repository
from rental_api.schemas import EquipmentCreate, EquipmentRename, RentalCreate, Restock
from rental_api.services import Conflict, NotFound, RentalService


@pytest.fixture
def repo():
    return create_autospec(Repository, instance=True)


@pytest.fixture
def service(repo):
    return RentalService(repo)


@pytest.fixture
def item(repo):
    value = Equipment(id=1, name='Camera', total=5, available=3)
    repo.get_equipment.return_value = value
    return value


@pytest.fixture
def rental(repo):
    value = Rental(id=7, equipment_id=1, borrower='Alex', quantity=2, returned=False)
    repo.get_rental.return_value = value
    return value


def test_list_equipment(service, repo, item):
    repo.list_equipment.return_value = [item]
    assert service.list_equipment() == [item]
    repo.list_equipment.assert_called_once_with()


def test_get_equipment(service, repo, item):
    assert service.get_equipment(1) is item
    repo.get_equipment.assert_called_once_with(1)


def test_get_missing_equipment(service, repo):
    repo.get_equipment.return_value = None
    with pytest.raises(NotFound):
        service.get_equipment(99)


def test_create_equipment(service, repo):
    item = service.create_equipment(EquipmentCreate(name='Tripod', quantity=4))
    assert (item.name, item.total, item.available) == ('Tripod', 4, 4)
    repo.add_equipment.assert_called_once_with(item)
    repo.commit.assert_called_once_with()


def test_rename_equipment(service, repo, item):
    assert service.rename_equipment(1, EquipmentRename(name='New name')) is item
    assert item.name == 'New name'
    repo.commit.assert_called_once_with()


def test_restock(service, repo, item):
    assert service.restock(1, Restock(quantity=4)) is item
    assert (item.total, item.available) == (9, 7)
    repo.commit.assert_called_once_with()


def test_delete_equipment(service, repo, item):
    repo.has_rentals.return_value = False
    service.delete_equipment(1)
    repo.delete_equipment.assert_called_once_with(item)
    repo.commit.assert_called_once_with()


def test_delete_with_history(service, repo, item):
    repo.has_rentals.return_value = True
    with pytest.raises(Conflict):
        service.delete_equipment(1)
    repo.delete_equipment.assert_not_called()
    repo.commit.assert_not_called()


@pytest.mark.parametrize('returned', [None, True, False])
def test_list_rentals(service, repo, rental, returned):
    repo.list_rentals.return_value = [rental]
    assert service.list_rentals(returned) == [rental]
    repo.list_rentals.assert_called_once_with(returned)


def test_get_rental(service, repo, rental):
    assert service.get_rental(7) is rental
    repo.get_rental.assert_called_once_with(7)


def test_get_missing_rental(service, repo):
    repo.get_rental.return_value = None
    with pytest.raises(NotFound):
        service.get_rental(99)


@pytest.mark.parametrize('quantity', [1, 3])
def test_rent(service, repo, item, quantity):
    result = service.rent(RentalCreate(equipment_id=1, borrower='Alex', quantity=quantity))
    assert (result.equipment_id, result.borrower, result.quantity, result.returned) == (1, 'Alex', quantity, False)
    assert item.available == 3 - quantity
    repo.add_rental.assert_called_once_with(result)
    repo.commit.assert_called_once_with()


def test_rent_insufficient_stock(service, repo, item):
    with pytest.raises(Conflict):
        service.rent(RentalCreate(equipment_id=1, borrower='Alex', quantity=4))
    assert item.available == 3
    repo.add_rental.assert_not_called()
    repo.commit.assert_not_called()


def test_return_rental(service, repo, item, rental):
    assert service.return_rental(7) is rental
    assert rental.returned is True
    assert item.available == 5
    repo.commit.assert_called_once_with()


def test_return_twice(service, repo, rental):
    rental.returned = True
    with pytest.raises(Conflict):
        service.return_rental(7)
    repo.get_equipment.assert_not_called()
    repo.commit.assert_not_called()


@pytest.mark.parametrize('method,args', [
    ('rename_equipment', (1, EquipmentRename(name='New'))),
    ('restock', (1, Restock(quantity=2))),
    ('delete_equipment', (1,)),
    ('rent', (RentalCreate(equipment_id=1, borrower='Alex', quantity=1),)),
])
def test_missing_equipment_in_mutations(service, repo, method, args):
    repo.get_equipment.return_value = None
    with pytest.raises(NotFound):
        getattr(service, method)(*args)
    repo.commit.assert_not_called()


def test_return_missing_rental(service, repo):
    repo.get_rental.return_value = None
    with pytest.raises(NotFound):
        service.return_rental(99)
    repo.commit.assert_not_called()
