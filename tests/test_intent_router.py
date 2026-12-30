import unittest

from app.intent_router import route_intent


class IntentRouterTests(unittest.TestCase):
    def test_routes_study_and_normalizes_yo(self):
        self.assertEqual(route_intent("Хочу узнать про учёбу").name, "study")

    def test_routes_travel_before_unknown_fallback(self):
        self.assertEqual(route_intent("Найди гостиницу в Казани").name, "travel")

    def test_routes_finance(self):
        self.assertEqual(route_intent("Мне подарили 2000 рублей").name, "finance")

    def test_unknown_and_empty_messages(self):
        self.assertIsNone(route_intent("Привет, как дела?"))
        self.assertIsNone(route_intent("   "))

    def test_task_intent(self):
        self.assertEqual(route_intent("Напомни про дела").name, "tasks")
        self.assertEqual(route_intent("Покажи список дел").name, "tasks")


if __name__ == "__main__":
    unittest.main()
