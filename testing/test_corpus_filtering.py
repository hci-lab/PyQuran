import sys
import unittest
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / 'core'))
import pyquran
import filtering
import quran


class TestCorpusFiltering(unittest.TestCase):
    def test_pause_marks_do_not_count_as_words_or_interrupt_a_phrase(self):
        verse = quran.get_verse(2, 2)
        self.assertEqual(verse, 'ذلك الكتب لا ريب فيه هدى للمتقين')
        self.assertEqual(pyquran.count_token(verse), 7)
        self.assertEqual(pyquran.get_frequency(verse), dict.fromkeys(verse.split(), 1))
        phrase = 'لا ريب فيه'
        self.assertEqual(pyquran.search_sequence([phrase], chapterNum=2, verseNum=2),
                         {phrase: [('لَا رَيْبَ فِيهِ', 0, 2, 2)]})

    def test_standalone_marks_preserve_word_boundaries(self):
        self.assertEqual(filtering.recitation_symbols_filter('ۖ كَ ۗ  ۘ ۙ لِ ۚ ۛ ۜ ۩'),
                         'كَ لِ')
        self.assertEqual(filtering.recitation_symbols_filter('وَيَبْصُۜطُ'), 'وَيَبْصُطُ')
        self.assertTrue(quran.get_verse(7, 206, True).endswith('يَسْجُدُونَ'))

    def test_small_high_yeh_and_hamza_compatibility(self):
        self.assertEqual(filtering.recitation_symbols_filter('يُحْـِۧىَ'), 'يُحْىَ')
        self.assertEqual(filtering.recitation_symbols_filter('وَبِٱلْـَٔاخِرَةِ'),
                         'وَبِالْءَاخِرَةِ')
        self.assertEqual(filtering.recitation_symbols_filter('شَيْـًٔا'), 'شَئًْا')
        self.assertEqual(filtering.recitation_symbols_filter('فَٱدَّٰرَْٰٔتُمْ'),
                         'فَادَّرَْٔتُمْ')

    def test_custom_symbols_only_filter_selected_marks(self):
        text = 'ٱ ۛ هُۥ هِۦ ۩'
        self.assertEqual(filtering.recitation_symbols_filter(text, []), text)
        self.assertEqual(filtering.recitation_symbols_filter(text, ['ۛ', 'ۥ']),
                         'ٱ هُ هِۦ ۩')


if __name__ == '__main__':
    unittest.main()
