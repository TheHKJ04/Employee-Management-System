from app import create_app

app = create_app()
client = app.test_client()
resp = client.post('/employee/add', data={
    'name': 'Test Employee',
    'email': 'test@example.com',
    'password': 'secret123',
    'salary': '12000',
    'department': 'IT',
    'position': 'Developer',
    'date_of_joining': '2025-01-01',
    'status': 'Active'
}, follow_redirects=False)
print('status', resp.status_code)
print('location', resp.headers.get('Location'))
