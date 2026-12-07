"""A letter with shadda and a vowel looks the same in either storage order.
Searching and counting must not depend on which order the user typed."""
import unittest

import pyquran as q

SHADDA, FATHA, KASRA, SUKUN = q.shadda, q.fatha, q.kasra, q.sukun

# 1:1, last word: الرَّحِيمِ
CORPUS_ORDER = 'الر' + SHADDA + FATHA + 'حِيمِ'
TYPED_ORDER = 'الر' + FATHA + SHADDA + 'حِيمِ'


class TestNormalizeMarkOrder(unittest.TestCase):
    def test_moves_shadda_to_the_front(self):
        self.assertEqual(q.normalize_mark_order(TYPED_ORDER), CORPUS_ORDER)
        self.assertEqual(q.normalize_mark_order('ب' + KASRA + SHADDA), 'ب' + SHADDA + KASRA)

    def test_leaves_corpus_order_and_plain_text_unchanged(self):
        for text in (CORPUS_ORDER, 'الرحيم', '', 'بِسْمِ'):
            with self.subTest(text=text):
                self.assertEqual(q.normalize_mark_order(text), text)

    def test_keeps_the_relative_order_of_other_marks(self):
        # small high yeh (U+06E7) before a vowel then shadda
        self.assertEqual(q.normalize_mark_order('ي' + 'ۧ' + KASRA + SHADDA),
                         'ي' + SHADDA + 'ۧ' + KASRA)

    def test_the_corpus_is_already_in_shadda_first_order(self):
        for sura in range(1, 115):
            for verse in q.quran.get_sura(sura, with_tashkeel=True):
                self.assertEqual(q.normalize_mark_order(verse), verse,
                                 f'sura {sura} has a vowel stored before shadda')


class TestUserInputInEitherOrder(unittest.TestCase):
    def test_search_with_tashkeel_finds_both_orders(self):
        for query in (CORPUS_ORDER, TYPED_ORDER):
            with self.subTest(query=ascii(query)):
                result = q.search_sequence([query], chapterNum=1, verseNum=1, mode=1)
                self.assertEqual(list(result), [query])  # keyed by what the user typed
                self.assertEqual(result[query], [(CORPUS_ORDER, 4, 1, 1)])

    def test_search_in_a_user_supplied_verse(self):
        verse = 'بِسْمِ ' + TYPED_ORDER
        result = q.search_sequence([CORPUS_ORDER], verse=verse, mode=1)
        self.assertEqual(result, {CORPUS_ORDER: [(CORPUS_ORDER, 2)]})

    def test_frequency_of_character_counts_both_orders(self):
        corpus_reh, typed_reh = 'ر' + SHADDA + FATHA, 'ر' + FATHA + SHADDA
        result = q.frequency_of_character([corpus_reh, typed_reh], chapterNum=1,
                                          with_tashkeel=True)
        self.assertEqual(result, {corpus_reh: 4, typed_reh: 4})

    def test_frequency_of_character_in_a_user_supplied_verse(self):
        result = q.frequency_of_character(['ر' + SHADDA + FATHA], verse=TYPED_ORDER,
                                          with_tashkeel=True)
        self.assertEqual(result, {'ر' + SHADDA + FATHA: 1})

    def test_search_string_with_tashkeel_accepts_both_orders(self):
        word = 'ر' + FATHA + 'ب' + KASRA + SHADDA
        for key in (KASRA + SHADDA, SHADDA + KASRA):
            with self.subTest(key=ascii(key)):
                self.assertEqual(q.search_string_with_tashkeel(word, key), [(1, 3)])

    def test_get_frequency_treats_both_orders_as_one_word(self):
        self.assertEqual(q.get_frequency(CORPUS_ORDER + ' ' + TYPED_ORDER), {CORPUS_ORDER: 2})

    def test_grouping_letter_diacritics_is_quiet_and_consistent(self):
        import contextlib, io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            groups = q.grouping_letter_diacritics('ر' + FATHA + SHADDA)
        self.assertEqual(groups, ['ر' + SHADDA + FATHA])
        self.assertEqual(out.getvalue(), '')  # no debug printing


if __name__ == '__main__':
    unittest.main()
