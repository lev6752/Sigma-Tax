import unittest

from app.keyboards import MENU, main_menu


class TelegramKeyboardTests(unittest.TestCase):
    def test_all_primary_sections_are_present(self):
        labels = {label for row in MENU for label in row}
        expected = {
            "📋 Мои задачи",
            "⭐ Мои желания",
            "🛍 Мои покупки",
            "💰 Мои финансы",
            "➕ Доходы",
            "➖ Расходы",
            "🏦 Мои вклады",
            "📊 Аналитика",
            "📚 Моя учёба",
            "🎬 Кино и отдых",
            "🏠 Главное меню",
            "❓ Помощь",
        }
        self.assertTrue(expected.issubset(labels))

    def test_keyboard_is_resized(self):
        keyboard = main_menu()
        self.assertTrue(keyboard.resize_keyboard)
        self.assertEqual(len(keyboard.keyboard), len(MENU))


if __name__ == "__main__":
    unittest.main()
