from sqlalchemy import Boolean, CheckConstraint, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Equipment(Base):
    __tablename__ = 'equipment'
    __table_args__ = (
        CheckConstraint('total > 0'),
        CheckConstraint('available >= 0 AND available <= total'),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    total: Mapped[int]
    available: Mapped[int]


class Rental(Base):
    __tablename__ = 'rentals'
    __table_args__ = (CheckConstraint('quantity > 0'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    equipment_id: Mapped[int] = mapped_column(ForeignKey('equipment.id'), index=True)
    borrower: Mapped[str] = mapped_column(String(100))
    quantity: Mapped[int]
    returned: Mapped[bool] = mapped_column(Boolean, default=False)
