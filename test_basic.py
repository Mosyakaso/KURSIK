import pytest
from app import app, db
from flask import url_for

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client

def test_home_page(client):
    """Тест главной страницы"""
    response = client.get('/')
    assert response.status_code == 200
    assert b'Система учета рабочего времени' in response.data

def test_login_page(client):
    """Тест страницы логина"""
    response = client.get('/')
    assert response.status_code == 200
    assert b'Логин' in response.data or b'Войти' in response.data

def test_404_page(client):
    """Тест несуществующей страницы"""
    response = client.get('/nonexistent')
    assert response.status_code == 404