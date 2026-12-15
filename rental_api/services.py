from .models import Equipment, Rental
from .repository import Repository
from .schemas import EquipmentCreate, EquipmentRename, RentalCreate, Restock


class DomainError(Exception):
    status_code: int


class NotFound(DomainError):
    status_code = 404


class Conflict(DomainError):
    status_code = 409


class RentalService:
    def __init__(self, repo: Repository):
        self.repo = repo

    def list_equipment(self):
        return self.repo.list_equipment()

    def get_equipment(self, equipment_id: int):
        item = self.repo.get_equipment(equipment_id)
        if item is None:
            raise NotFound('Equipment not found')
        return item

    def create_equipment(self, data: EquipmentCreate):
        item = Equipment(name=data.name, total=data.quantity, available=data.quantity)
        self.repo.add_equipment(item)
        self.repo.commit()
        return item

    def rename_equipment(self, equipment_id: int, data: EquipmentRename):
        item = self.get_equipment(equipment_id)
        item.name = data.name
        self.repo.commit()
        return item

    def restock(self, equipment_id: int, data: Restock):
        item = self.get_equipment(equipment_id)
        item.total += data.quantity
        item.available += data.quantity
        self.repo.commit()
        return item

    def delete_equipment(self, equipment_id: int):
        item = self.get_equipment(equipment_id)
        if self.repo.has_rentals(equipment_id):
            raise Conflict('Cannot delete equipment with rental history')
        self.repo.delete_equipment(item)
        self.repo.commit()

    def list_rentals(self, returned: bool | None):
        return self.repo.list_rentals(returned)

    def get_rental(self, rental_id: int):
        rental = self.repo.get_rental(rental_id)
        if rental is None:
            raise NotFound('Rental not found')
        return rental

    def rent(self, data: RentalCreate):
        item = self.get_equipment(data.equipment_id)
        if item.available < data.quantity:
            raise Conflict('Not enough equipment available')
        rental = Rental(equipment_id=item.id, borrower=data.borrower,
                        quantity=data.quantity, returned=False)
        item.available -= data.quantity
        self.repo.add_rental(rental)
        self.repo.commit()
        return rental

    def return_rental(self, rental_id: int):
        rental = self.get_rental(rental_id)
        if rental.returned:
            raise Conflict('Rental already returned')
        item = self.get_equipment(rental.equipment_id)
        item.available += rental.quantity
        rental.returned = True
        self.repo.commit()
        return rental
