import sys
import unittest
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / 'core'))
import pyquran


class VerseScopeTests(unittest.TestCase):
    def test_search_by_verse_number_across_chapters(self):
        for mode, query in ((1, 'الصَّمَدُ'), (2, 'الصمد'), (3, 'الصمد')):
            with self.subTest(mode=mode):
                self.assertEqual(pyquran.search_sequence([query], verseNum=1, mode=mode),
                                 {query: []})
                word = 'الصمد' if mode == 2 else 'الصَّمَدُ'
                self.assertEqual(pyquran.search_sequence([query], verseNum=2, mode=mode),
                                 {query: [(word, 2, 2, 112)]})

    def test_chapters_without_the_requested_verse_are_skipped(self):
        query = 'وسعها'
        expected = pyquran.search_sequence([query], chapterNum=2, verseNum=286, mode=2)
        self.assertTrue(expected[query])
        self.assertEqual(pyquran.search_sequence([query], verseNum=286, mode=2), expected)
        self.assertEqual(pyquran.search_sequence([query], verseNum=287, mode=2), {query: []})
        with self.assertRaises(ValueError):
            pyquran.search_sequence([query], verseNum=-1, mode=2)

    def test_get_token_reference_bounds(self):
        for chapter in (0, -1, 115):
            with self.subTest(chapter=chapter), self.assertRaises(ValueError):
                pyquran.get_token(1, 1, chapter)
        self.assertEqual(pyquran.get_token(1, 0, 1), '')
        self.assertEqual(pyquran.get_token(1, 8, 1), '')
        with self.assertRaises(ValueError):
            pyquran.get_token(1, -1, 1)
        self.assertEqual(pyquran.get_token(1, 6, 114), 'من')


if __name__ == '__main__':
    unittest.main()
