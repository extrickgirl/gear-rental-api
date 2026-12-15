import pytest
from fastapi.testclient import TestClient
from rental_api.main import create_app


@pytest.fixture
def client():
    with TestClient(create_app('sqlite://')) as test_client:
        yield test_client
