"""Check that the rasm column guide labels the actual counts."""
import unittest

import pyquran


class TestShapeSystems(unittest.TestCase):
    def test_kaf_column_in_sura_108(self):
        verses = pyquran.quran.get_sura(108)
        counts = pyquran.count_rasm(verses)
        columns = pyquran.check_system([])
        kaf_column = columns.index(['ك'])
        self.assertEqual(counts[:, kaf_column].tolist(), [2, 1, 1])


if __name__ == '__main__':
    unittest.main()
