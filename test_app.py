"""
Automated End-to-End Verification Test for AgroVision AI — Tomato Diagnostic Specialist
Tests 5 common diseases, healthy leaf detection, and non-leaf image rejection.
"""
import unittest
import os
import json
from app import app
from database import get_connection, get_history, get_stats

class AgroVisionTomatoIntegrationTest(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()
        with self.client.session_transaction() as sess:
            sess['user_id'] = 1
            sess['user_name'] = 'Kishan Patel'
            sess['user_email'] = 'testfarmer@agrovision.org'

    def test_00_unauthenticated_user_redirected_to_login(self):
        """Verify that any visitor without an active session is redirected to /login"""
        unauth_client = app.test_client()
        res = unauth_client.get('/')
        self.assertEqual(res.status_code, 302)
        self.assertIn('/login', res.headers['Location'])
        
        # Following redirect renders login page
        res_follow = unauth_client.get('/', follow_redirects=True)
        self.assertEqual(res_follow.status_code, 200)
        self.assertIn(b'Sign In', res_follow.data)
        print("[PASS] Test 0: Unauthenticated visitor strictly redirected to login page.")

    def test_01_index_page(self):
        """Test GET / returns 200 and loads Tomato AI dashboard"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'AgroVision', response.data)
        self.assertIn(b'Tomato', response.data)
        print("[PASS] Test 1: Home page renders successfully with Tomato scope.")

    def test_02_predict_sample_bacterial_spot(self):
        """Test POST /predict with sample_bacterial_spot.jpg"""
        response = self.client.post('/predict', data={
            'sample_name': 'sample_bacterial_spot.jpg'
        })
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data.decode())
        self.assertTrue(data['success'])
        self.assertTrue(data['is_valid_leaf'])
        self.assertEqual(data['condition'], 'Bacterial Spot')
        self.assertGreater(data['confidence'], 90.0)
        self.assertIn('Xanthomonas', data['guidance']['scientific_name'])
        print(f"[PASS] Test 2: Bacterial Spot prediction verified ({data['confidence']}%).")

    def test_03_predict_sample_early_blight(self):
        """Test POST /predict with sample_early_blight.jpg"""
        response = self.client.post('/predict', data={
            'sample_name': 'sample_early_blight.jpg'
        })
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data.decode())
        self.assertTrue(data['success'])
        self.assertTrue(data['is_valid_leaf'])
        self.assertEqual(data['condition'], 'Early Blight')
        self.assertGreater(data['confidence'], 90.0)
        self.assertIn('Alternaria solani', data['guidance']['scientific_name'])
        print(f"[PASS] Test 3: Early Blight prediction verified ({data['confidence']}%).")

    def test_04_predict_sample_healthy(self):
        """Test POST /predict with sample_healthy.jpg"""
        response = self.client.post('/predict', data={
            'sample_name': 'sample_healthy.jpg'
        })
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data.decode())
        self.assertTrue(data['success'])
        self.assertTrue(data['is_valid_leaf'])
        self.assertEqual(data['condition'], 'Healthy')
        self.assertGreater(data['confidence'], 90.0)
        print(f"[PASS] Test 4: Healthy Leaf prediction verified ({data['confidence']}%).")

    def test_05_predict_sample_late_blight(self):
        """Test POST /predict with sample_late_blight.jpg"""
        response = self.client.post('/predict', data={
            'sample_name': 'sample_late_blight.jpg'
        })
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data.decode())
        self.assertTrue(data['success'])
        self.assertTrue(data['is_valid_leaf'])
        self.assertEqual(data['condition'], 'Late Blight')
        self.assertGreater(data['confidence'], 90.0)
        self.assertIn('Phytophthora infestans', data['guidance']['scientific_name'])
        print(f"[PASS] Test 5: Late Blight prediction verified ({data['confidence']}%).")

    def test_06_predict_sample_septoria(self):
        """Test POST /predict with sample_septoria_leaf_spot.jpg"""
        response = self.client.post('/predict', data={
            'sample_name': 'sample_septoria_leaf_spot.jpg'
        })
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data.decode())
        self.assertTrue(data['success'])
        self.assertTrue(data['is_valid_leaf'])
        self.assertEqual(data['condition'], 'Septoria Leaf Spot')
        self.assertGreater(data['confidence'], 90.0)
        self.assertIn('Septoria lycopersici', data['guidance']['scientific_name'])
        print(f"[PASS] Test 6: Septoria Leaf Spot prediction verified ({data['confidence']}%).")

    def test_07_predict_sample_ylcv(self):
        """Test POST /predict with sample_yellow_leaf_curl_virus.jpg"""
        response = self.client.post('/predict', data={
            'sample_name': 'sample_yellow_leaf_curl_virus.jpg'
        })
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data.decode())
        self.assertTrue(data['success'])
        self.assertTrue(data['is_valid_leaf'])
        self.assertEqual(data['condition'], 'Yellow Leaf Curl Virus')
        self.assertGreater(data['confidence'], 90.0)
        self.assertIn('Yellow Leaf Curl Virus', data['guidance']['scientific_name'])
        print(f"[PASS] Test 7: Yellow Leaf Curl Virus prediction verified ({data['confidence']}%).")

    def test_08_reject_wrong_non_leaf_image(self):
        """Verify that quality gatekeeper rejects non-leaf / wrong photo"""
        response = self.client.post('/predict', data={
            'sample_name': 'sample_wrong_car.jpg'
        })
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data.decode())
        self.assertFalse(data['success'])
        self.assertFalse(data['is_valid_leaf'])
        self.assertIn('valid tomato leaf', data['error'].lower())
        print(f"[PASS] Test 8: Non-leaf photo rejected properly ('{data['error']}').")

    def test_09_database_logging_and_history(self):
        """Verify that records are persisted into SQLite database and visible in history"""
        history = get_history(limit=10)
        self.assertGreater(len(history), 0)
        stats = get_stats()
        self.assertGreater(stats['total'], 0)
        
        # Verify history page renders
        response = self.client.get('/history')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Tomato Analysis History Log', response.data)
        print(f"[PASS] Test 9: SQLite records verified ({len(history)} entries logged, stats={stats}).")

    def test_10_user_registration_and_login_flow(self):
        """Verify user registration, password hashing, and authentication"""
        import uuid
        client = app.test_client()
        test_email = f"farmer_{uuid.uuid4().hex[:6]}@agrovision.org"
        test_pass = "AgroPass2026!"
        
        # 1. Register new user
        reg_response = client.post('/register', data={
            'full_name': 'Kishan Patel',
            'email': test_email,
            'password': test_pass,
            'confirm_password': test_pass
        }, follow_redirects=True)
        self.assertEqual(reg_response.status_code, 200)
        self.assertIn(b'Kishan Patel', reg_response.data)

        # 2. Logout first so we are not logged in
        client.get('/logout', follow_redirects=True)

        # 3. Test duplicate registration prevention
        dup_response = client.post('/register', data={
            'full_name': 'Kishan Patel',
            'email': test_email,
            'password': test_pass,
            'confirm_password': test_pass
        }, follow_redirects=True)
        self.assertIn(b'already exists', dup_response.data)

        # 4. Test Login with wrong password
        bad_login = client.post('/login', data={
            'email': test_email,
            'password': 'WrongPassword123'
        }, follow_redirects=True)
        self.assertIn(b'Incorrect password', bad_login.data)

        # 5. Test Login with correct credentials
        good_login = client.post('/login', data={
            'email': test_email,
            'password': test_pass
        }, follow_redirects=True)
        self.assertEqual(good_login.status_code, 200)
        self.assertIn(b'Kishan Patel', good_login.data)
        print(f"[PASS] Test 10: User registration and authentication verified ({test_email}).")

    def test_11_users_directory_and_api(self):
        """Verify that regular users are blocked from seeing user directory, and admin key grants access"""
        # Regular user without admin key is redirected away
        regular_res = self.client.get('/admin/users')
        self.assertEqual(regular_res.status_code, 302)
        
        # Admin with secret key accesses admin page
        admin_res = self.client.get('/admin/users?key=agroadmin2026')
        self.assertEqual(admin_res.status_code, 200)
        self.assertIn(b'Registered Farmers & User Directory', admin_res.data)

        # API without key is blocked with 403 Forbidden
        unauth_api = self.client.get('/api/users')
        self.assertEqual(unauth_api.status_code, 403)

        # API with secret key succeeds
        auth_api = self.client.get('/api/users?key=agroadmin2026')
        self.assertEqual(auth_api.status_code, 200)
        data = json.loads(auth_api.data.decode())
        self.assertTrue(data['success'])
        self.assertGreater(data['count'], 0)
        print(f"[PASS] Test 11: Privacy verified -- user directory protected from friends ({data['count']} users).")

    def test_12_authenticated_predict_tracks_user(self):
        """Verify that leaf diagnosis automatically attaches user session metadata"""
        import uuid
        client = app.test_client()
        test_email = f"scantracker_{uuid.uuid4().hex[:6]}@agrovision.org"
        client.post('/register', data={
            'full_name': 'Aarav Sharma',
            'email': test_email,
            'password': 'SecurePassword123',
            'confirm_password': 'SecurePassword123'
        }, follow_redirects=True)

        # Make prediction while logged in
        pred_res = client.post('/predict', data={
            'sample_name': 'sample_healthy.jpg'
        })
        self.assertEqual(pred_res.status_code, 200)
        data = json.loads(pred_res.data.decode())
        self.assertTrue(data['success'])
        self.assertIsNotNone(data.get('user'))
        self.assertEqual(data['user']['email'], test_email)
        print(f"[PASS] Test 12: Authenticated leaf scan logged to user ({test_email}).")

if __name__ == '__main__':
    unittest.main()
