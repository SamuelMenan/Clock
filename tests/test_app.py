import unittest
from src.app import App

class TestApp(unittest.TestCase):
    def setUp(self):
        self.app = App()

    def test_app_initialization(self):
        self.assertIsNotNone(self.app)

    def test_main_window_title(self):
        self.assertEqual(self.app.main_window.title(), "Mi Tkinter App")

    def test_widgets_exist(self):
        self.assertTrue(self.app.main_window.some_widget)  # Reemplazar 'some_widget' con el nombre real del widget

if __name__ == '__main__':
    unittest.main()