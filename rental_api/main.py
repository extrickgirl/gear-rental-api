import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .database import make_engine
from .models import Base
from .routers import equipment, rentals
from .services import DomainError


def health():
    return {'status': 'ok'}


async def domain_error_handler(request: Request, exc: DomainError):
    return JSONResponse(status_code=exc.status_code, content={'detail': str(exc)})


def create_app(database_url: str):
    engine = make_engine(database_url)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        Base.metadata.create_all(engine)
        try:
            yield
        finally:
            engine.dispose()

    app = FastAPI(title='Gear Rental API', version='1.0.0', lifespan=lifespan)
    app.state.engine = engine
    app.add_exception_handler(DomainError, domain_error_handler)
    app.add_api_route('/health', health, methods=['GET'], tags=['System'])
    app.include_router(equipment.router)
    app.include_router(rentals.router)
    return app


app = create_app(os.getenv('DATABASE_URL', 'sqlite:///./rental.db'))
