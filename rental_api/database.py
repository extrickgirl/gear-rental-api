from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from fastapi import Request

from .repository import Repository
from .services import RentalService


def make_engine(url: str):
    options = {'poolclass': StaticPool} if url == 'sqlite://' else {}
    engine = create_engine(url, connect_args={'check_same_thread': False}, **options)

    @event.listens_for(engine, 'connect')
    def enable_foreign_keys(connection, _):
        connection.execute('PRAGMA foreign_keys=ON')

    return engine


def get_service(request: Request):
    with Session(request.app.state.engine, expire_on_commit=False) as session:
        # SQLite: serialize writers before reading stock to prevent double booking.
        if request.method in {'POST', 'PATCH', 'DELETE'}:
            session.execute(text('BEGIN IMMEDIATE'))
        yield RentalService(Repository(session))
