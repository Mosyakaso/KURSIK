import unittest
import json
import sys
import os

# Добавляем путь к проекту
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app, db, Employee, Attendance
from datetime import datetime, date

class BasicTestCase(unittest.TestCase):
    
    def setUp(self):
        """Настройка тестовой среды"""
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        app.config['WTF_CSRF_ENABLED'] = False
        
        self.app = app.test_client()
        
        # Создаем таблицы в тестовой БД
        with app.app_context():
            db.create_all()
            
            # Добавляем тестового сотрудника
            test_employee = Employee(
                name="Тестовый Сотрудник",
                position="Тестировщик",
                hire_date=date.today()
            )
            db.session.add(test_employee)
            db.session.commit()
    
    def tearDown(self):
        """Очистка после тестов"""
        with app.app_context():
            db.session.remove()
            db.drop_all()
    
    def test_index_page(self):
        """Тест главной страницы"""
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Система учета рабочего времени', response.data)
    
    def test_login_success(self):
        """Тест успешного входа"""
        response = self.app.post('/login', data={
            'username': 'admin',
            'password': 'admin'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Панель администратора', response.data)
    
    def test_login_failure(self):
        """Тест неудачного входа"""
        response = self.app.post('/login', data={
            'username': 'wrong',
            'password': 'wrong'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Неверный логин или пароль', response.data)
    
    def test_dashboard_access(self):
        """Тест доступа к панели администратора"""
        # Пытаемся получить доступ без авторизации
        response = self.app.get('/dashboard')
        # Должно перенаправить на логин
        self.assertEqual(response.status_code, 302)
    
    def test_add_employee(self):
        """Тест добавления сотрудника"""
        # Сначала логинимся
        self.app.post('/login', data={
            'username': 'admin',
            'password': 'admin'
        })
        
        # Добавляем сотрудника
        response = self.app.post('/add_employee', data={
            'name': 'Новый Тест',
            'position': 'Разработчик'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Новый Тест', response.data)
    
    def test_check_in(self):
        """Тест отметки прихода"""
        # Логинимся
        self.app.post('/login', data={
            'username': 'admin',
            'password': 'admin'
        })
        
        # Отмечаем приход
        response = self.app.post('/check_in', data={
            'employee_id': '1'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Приход отмечен', response.data)
    
    def test_check_out(self):
        """Тест отметки ухода"""
        # Логинимся
        self.app.post('/login', data={
            'username': 'admin',
            'password': 'admin'
        })
        
        # Сначала отмечаем приход
        self.app.post('/check_in', data={'employee_id': '1'})
        
        # Затем отмечаем уход
        response = self.app.post('/check_out', data={
            'employee_id': '1'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Уход отмечен', response.data)
    
    def test_database_models(self):
        """Тест моделей базы данных"""
        with app.app_context():
            # Проверяем создание сотрудника
            employee = Employee.query.first()
            self.assertIsNotNone(employee)
            self.assertEqual(employee.name, "Тестовый Сотрудник")
            
            # Проверяем создание посещения
            attendance = Attendance(
                employee_id=1,
                date=date.today(),
                check_in=datetime.now()
            )
            db.session.add(attendance)
            db.session.commit()
            
            saved_attendance = Attendance.query.first()
            self.assertIsNotNone(saved_attendance)
            self.assertEqual(saved_attendance.employee_id, 1)

if __name__ == '__main__':
    unittest.main()