import unittest
from app import app

class TestFlaskApp(unittest.TestCase):
    def test_hello(self):
        client = app.test_client()
        resp = client.get('/hello?name=DevSecOps')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Hello, DevSecOps!', resp.data)

if __name__ == '__main__':
    unittest.main()
