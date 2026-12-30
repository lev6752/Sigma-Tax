import tempfile
import unittest
from pathlib import Path

from app.db import init_db, add_purchase, list_purchases


class PurchaseTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.temp_dir.name) / "test.db")
        await init_db(self.db_path)

    async def asyncTearDown(self):
        self.temp_dir.cleanup()

    async def test_purchase_is_saved_per_user(self):
        await add_purchase(self.db_path, 11, "Наушники", 2500)
        rows = await list_purchases(self.db_path, 11)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0:2], ("Наушники", 2500.0))
        self.assertEqual(await list_purchases(self.db_path, 22), [])

    async def test_purchase_without_price(self):
        await add_purchase(self.db_path, 11, "Книга")
        rows = await list_purchases(self.db_path, 11)
        self.assertIsNone(rows[0][1])


if __name__ == "__main__":
    unittest.main()
