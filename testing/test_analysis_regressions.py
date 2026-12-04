from collections import Counter
from pathlib import Path
import sys
import unittest

import numpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
import pyquran


class TestWordFrequencies(unittest.TestCase):
    def test_default_dictionary_counts_words_across_all_chapters(self):
        expected = Counter()
        for number in range(1, 115):
            for verse in pyquran.quran.get_sura(number):
                expected.update(verse.split())

        self.assertEqual(pyquran.generate_frequency_dictionary(), dict(expected))

    def test_validation_compares_each_word_and_its_frequency(self):
        frequencies = pyquran.generate_frequency_dictionary(1)
        self.assertTrue(pyquran.check_sura_with_frequency(1, frequencies))
        self.assertFalse(pyquran.check_sura_with_frequency(1, {'x': 139}))

        # These two words have the same length, so the character total is unchanged.
        frequencies['الرحمن'] -= 1
        frequencies['الرحيم'] += 1
        self.assertFalse(pyquran.check_sura_with_frequency(1, frequencies))


class TestLetterMatrices(unittest.TestCase):
    def test_count_rasm_on_sura_two(self):
        matrix = pyquran.count_rasm(pyquran.quran.get_sura(2))
        self.assertTrue(numpy.issubdtype(matrix.dtype, numpy.integer))
        self.assertEqual(matrix.shape, (286, len(pyquran.alphabet)))

        verse = 'ذلك الكتب لا ريب فيه هدى للمتقين'
        expected = [verse.count(letter) for letter in pyquran.alphabet]
        self.assertEqual(matrix[1].tolist(), expected)

    def test_parse_sura_counts_the_requested_letters(self):
        matrix = pyquran.parse_sura(2, ['ل', 'ب'])
        self.assertTrue(numpy.issubdtype(matrix.dtype, numpy.integer))
        self.assertEqual(matrix.shape, (286, 2))
        self.assertEqual(matrix[1].tolist(), [5, 2])


if __name__ == '__main__':
    unittest.main()
