import tempfile
import unittest
from pathlib import Path

from app.db import (
    init_db,
    save_pending_finance,
    confirm_pending_finance,
    finance_summary,
)


class PendingFinanceTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.temp_dir.name) / "test.db")
        await init_db(self.db_path)

    async def asyncTearDown(self):
        self.temp_dir.cleanup()

    async def test_confirmation_is_persisted_and_saved_once(self):
        await save_pending_finance(
            self.db_path, 101, "expense", 850, "продукты", "Купил продукты"
        )
        # Read through a fresh database connection, as after a process restart.
        saved = await confirm_pending_finance(self.db_path, 101)
        self.assertEqual(saved, ("expense", 850.0, "продукты", "Купил продукты"))
        self.assertIsNone(await confirm_pending_finance(self.db_path, 101))
        income, refunds, expense = await finance_summary(self.db_path, 101)
        self.assertEqual((income, refunds, expense), (0.0, 0.0, 850.0))

    async def test_pending_record_is_scoped_to_user(self):
        await save_pending_finance(
            self.db_path, 101, "income", 2000, "доход", "Подарили"
        )
        self.assertIsNone(await confirm_pending_finance(self.db_path, 202))
        saved = await confirm_pending_finance(self.db_path, 101)
        self.assertEqual(saved[0:3], ("income", 2000.0, "доход"))


if __name__ == "__main__":
    unittest.main()
