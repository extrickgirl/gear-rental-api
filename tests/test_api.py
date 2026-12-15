import pytest


@pytest.fixture
def equipment_id(client):
    response = client.post('/equipment', json={'name': 'Camera', 'quantity': 5})
    assert response.status_code == 201
    return response.json()['id']


@pytest.fixture
def rental_id(client, equipment_id):
    response = client.post('/rentals', json={'equipment_id': equipment_id, 'borrower': 'Alex', 'quantity': 2})
    assert response.status_code == 201
    return response.json()['id']


def test_health(client):
    assert client.get('/health').json() == {'status': 'ok'}


def test_create_equipment(client):
    response = client.post('/equipment', json={'name': ' Camera ', 'quantity': 5})
    assert response.status_code == 201
    assert response.json() == {'id': 1, 'name': 'Camera', 'total': 5, 'available': 5}


def test_list_equipment(client, equipment_id):
    assert client.get('/equipment').json() == [{'id': equipment_id, 'name': 'Camera', 'total': 5, 'available': 5}]


def test_empty_lists(client):
    assert client.get('/equipment').json() == []
    assert client.get('/rentals').json() == []


def test_get_equipment(client, equipment_id):
    response = client.get(f'/equipment/{equipment_id}')
    assert response.status_code == 200
    assert response.json()['name'] == 'Camera'


def test_rename(client, equipment_id):
    response = client.patch(f'/equipment/{equipment_id}', json={'name': 'Lens'})
    assert response.status_code == 200
    assert client.get(f'/equipment/{equipment_id}').json()['name'] == 'Lens'


def test_restock(client, equipment_id, rental_id):
    response = client.post(f'/equipment/{equipment_id}/restock', json={'quantity': 3})
    assert response.status_code == 200
    assert (response.json()['total'], response.json()['available']) == (8, 6)


def test_delete(client, equipment_id):
    response = client.delete(f'/equipment/{equipment_id}')
    assert response.status_code == 204
    assert response.content == b''
    assert client.get(f'/equipment/{equipment_id}').status_code == 404


def test_delete_with_history(client, equipment_id, rental_id):
    assert client.delete(f'/equipment/{equipment_id}').status_code == 409
    assert client.post(f'/rentals/{rental_id}/return').status_code == 200
    assert client.delete(f'/equipment/{equipment_id}').status_code == 409


def test_rent_updates_stock(client, equipment_id, rental_id):
    assert client.get(f'/equipment/{equipment_id}').json()['available'] == 3
    result = client.get(f'/rentals/{rental_id}')
    assert result.status_code == 200
    assert result.json() == {'id': rental_id, 'equipment_id': equipment_id, 'borrower': 'Alex', 'quantity': 2, 'returned': False}


def test_list_rentals(client, rental_id):
    assert [r['id'] for r in client.get('/rentals').json()] == [rental_id]


def test_filter_rentals(client, equipment_id, rental_id):
    another = client.post('/rentals', json={'equipment_id': equipment_id, 'borrower': 'Sam', 'quantity': 1}).json()['id']
    assert client.post(f'/rentals/{rental_id}/return').status_code == 200
    assert [r['id'] for r in client.get('/rentals?returned=true').json()] == [rental_id]
    assert [r['id'] for r in client.get('/rentals?returned=false').json()] == [another]


def test_insufficient_stock(client, equipment_id, rental_id):
    response = client.post('/rentals', json={'equipment_id': equipment_id, 'borrower': 'Sam', 'quantity': 4})
    assert response.status_code == 409
    assert client.get(f'/equipment/{equipment_id}').json()['available'] == 3
    assert len(client.get('/rentals').json()) == 1


def test_return(client, equipment_id, rental_id):
    response = client.post(f'/rentals/{rental_id}/return')
    assert response.status_code == 200
    assert response.json()['returned'] is True
    assert client.get(f'/equipment/{equipment_id}').json()['available'] == 5
    assert client.post(f'/rentals/{rental_id}/return').status_code == 409
    assert client.get(f'/equipment/{equipment_id}').json()['available'] == 5


@pytest.mark.parametrize('method,path,payload', [
    ('GET', '/equipment/999', None),
    ('PATCH', '/equipment/999', {'name': 'Lens'}),
    ('POST', '/equipment/999/restock', {'quantity': 1}),
    ('DELETE', '/equipment/999', None),
    ('GET', '/rentals/999', None),
    ('POST', '/rentals/999/return', None),
    ('POST', '/rentals', {'equipment_id': 999, 'borrower': 'Alex', 'quantity': 1}),
])
def test_not_found(client, method, path, payload):
    response = client.request(method, path, json=payload)
    assert response.status_code == 404
    assert 'not found' in response.json()['detail'].lower()


@pytest.mark.parametrize('method,path,payload', [
    ('POST', '/equipment', {'name': '', 'quantity': 1}),
    ('POST', '/equipment', {'name': 'Camera', 'quantity': 0}),
    ('POST', '/equipment', {'name': 'Camera', 'quantity': 10001}),
    ('POST', '/equipment', {'name': 'Camera'}),
    ('PATCH', '/equipment/1', {'name': '   '}),
    ('POST', '/equipment/1/restock', {'quantity': -1}),
    ('POST', '/rentals', {'equipment_id': 1, 'borrower': '', 'quantity': 1}),
    ('POST', '/rentals', {'equipment_id': 1, 'borrower': 'Alex', 'quantity': 0}),
    ('POST', '/rentals', {'equipment_id': 0, 'borrower': 'Alex', 'quantity': 1}),
    ('GET', '/equipment/abc', None),
    ('GET', '/equipment/0', None),
    ('GET', '/rentals?returned=invalid', None),
])
def test_validation(client, method, path, payload):
    assert client.request(method, path, json=payload).status_code == 422
