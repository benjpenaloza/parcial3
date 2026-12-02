import unittest
from app import app

class PruebasWeb(unittest.TestCase):
    def setUp(self):
        self.cliente = app.test_client()

    def test_saludo(self):
        r = self.cliente.get("/hello?name=Kali")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_data(as_text=True), "Hello, Kali!")

    def test_tipo_de_respuesta(self):
        r = self.cliente.get("/hello?name=Kali")
        self.assertEqual(r.mimetype, "text/plain")
