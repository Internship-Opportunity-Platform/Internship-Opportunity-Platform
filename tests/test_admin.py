"""Integration checks using an isolated database and synthetic records."""
import importlib.util
import os
import sys
import sqlite3
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


class AdminTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, DATA_DIR=self.temp.name,
                              ADMIN_EMAIL='admin@example.test', ADMIN_PASSWORD='test-password')
        self.env.start()
        spec = importlib.util.spec_from_file_location('platform_app', Path(__file__).resolve().parents[1] / 'app/app.py')
        self.module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = self.module
        spec.loader.exec_module(self.module)
        self.app = self.module.app
        self.app.config.update(TESTING=True)
        self.client = self.app.test_client()
        with self.app.app_context():
            db = self.module.get_db()
            db.execute("INSERT INTO students (full_name,email,password_hash,university,major) VALUES (?,?,?,?,?)",
                       ('Test Student', 'student@example.test', self.module.generate_password_hash('test'), 'Demo University', 'CS'))
            db.execute("INSERT INTO applications (student_id,opportunity_id,cv_file,applied_on) VALUES (1,1,'test.pdf','2026-12-04')")
            db.commit()

    def tearDown(self):
        self.env.stop()
        self.temp.cleanup()

    def login(self):
        self.client.get('/admin/login')
        with self.client.session_transaction() as session:
            token = session['csrf_token']
        response = self.client.post('/admin/login', data=dict(email='admin@example.test', password='test-password', csrf_token=token))
        self.assertEqual(response.status_code, 302)
        with self.client.session_transaction() as session:
            return session['csrf_token']

    def test_access_and_csrf(self):
        for path in ('/admin', '/admin/students', '/admin/companies', '/admin/applications', '/admin/reports?format=csv'):
            self.assertEqual(self.client.get(path).status_code, 302)
        self.client.get('/admin/login')
        with self.client.session_transaction() as session:
            token = session['csrf_token']
        self.client.post('/admin/login', data=dict(email='admin@example.test', password='wrong', csrf_token=token))
        self.assertEqual(self.client.get('/admin').status_code, 302)
        self.login()
        self.assertEqual(self.client.post('/admin/students/1/toggle').status_code, 400)

    def test_pages_reports_and_status(self):
        token = self.login()
        for path in ('/admin', '/admin/students?q=Test', '/admin/companies', '/admin/applications', '/admin/reports'):
            self.assertEqual(self.client.get(path).status_code, 200, path)
        response = self.client.get('/admin/reports?format=csv')
        self.assertIn(b'Demo Tech Co.,1,1,1,0,0', response.data)
        self.assertEqual(self.client.post('/admin/applications/1/status', data=dict(status='Invalid', csrf_token=token)).status_code, 400)
        self.client.post('/admin/applications/1/status', data=dict(status='Accepted', csrf_token=token))
        student = self.app.test_client()
        student.post('/login', data=dict(email='student@example.test', password='test'))
        self.assertIn(b'Accepted', student.get('/my-applications').data)
        self.client.post('/admin/students/1/toggle', data=dict(csrf_token=token))
        self.assertEqual(student.get('/my-applications').status_code, 302)
        self.client.post('/admin/students/1/toggle', data=dict(csrf_token=token))
        student.post('/login', data=dict(email='student@example.test', password='test'))
        self.assertEqual(student.get('/my-applications').status_code, 200)

    def test_legacy_schema_migration(self):
        legacy_path = str(Path(self.temp.name) / 'legacy.db')
        db = sqlite3.connect(legacy_path)
        db.executescript(self.module.SCHEMA)
        db.execute("INSERT INTO students (full_name,email,password_hash,university,major) VALUES ('Legacy Test','legacy@example.test','hash','Demo','CS')")
        db.commit()
        db.close()
        with patch.object(self.module, 'DB_PATH', legacy_path):
            self.module.init_db()
            self.module.init_db()
        db = sqlite3.connect(legacy_path)
        self.assertEqual(db.execute('SELECT full_name, active FROM students').fetchone(), ('Legacy Test', 1))
        self.assertEqual(db.execute('SELECT COUNT(*) FROM companies').fetchone()[0], 3)
        db.close()

    def test_companies_and_existing_database(self):
        token = self.login()
        for _ in range(2):
            self.client.post('/admin/companies', data=dict(name='New Demo', email='contact@example.test', csrf_token=token))
        self.assertIn(b'New Demo,0,0,0,0,0', self.client.get('/admin/reports?format=csv').data)
        self.client.post('/admin/companies/1/toggle', data=dict(csrf_token=token))
        student = self.app.test_client()
        student.post('/login', data=dict(email='student@example.test', password='test'))
        response = student.post('/opportunities/1/apply', follow_redirects=True)
        self.assertIn(b'This company is currently inactive', response.data)
        self.module.init_db()
        with self.app.app_context():
            self.assertEqual(self.module.get_db().execute("SELECT COUNT(*) FROM students").fetchone()[0], 1)
            self.assertEqual(self.module.get_db().execute("SELECT COUNT(*) FROM companies WHERE name='New Demo'").fetchone()[0], 1)


if __name__ == '__main__':
    unittest.main()
