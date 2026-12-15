from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Equipment, Rental


class Repository:
    def __init__(self, session: Session):
        self.session = session

    def list_equipment(self):
        return list(self.session.scalars(select(Equipment).order_by(Equipment.id)))

    def get_equipment(self, equipment_id: int):
        return self.session.get(Equipment, equipment_id)

    def add_equipment(self, item: Equipment):
        self.session.add(item)

    def delete_equipment(self, item: Equipment):
        self.session.delete(item)

    def has_rentals(self, equipment_id: int):
        statement = select(Rental.id).where(Rental.equipment_id == equipment_id).limit(1)
        return self.session.scalar(statement) is not None

    def list_rentals(self, returned: bool | None):
        statement = select(Rental).order_by(Rental.id)
        if returned is not None:
            statement = statement.where(Rental.returned == returned)
        return list(self.session.scalars(statement))

    def get_rental(self, rental_id: int):
        return self.session.get(Rental, rental_id)

    def add_rental(self, rental: Rental):
        self.session.add(rental)

    def commit(self):
        self.session.commit()
