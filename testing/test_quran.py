"""The unittest module for quran.py.
"""
import unittest


from pyquran.tools.quran import *

class Testing_quran(unittest.TestCase):

    def test_verse_ends_at_last_word_after_filtering_saktah(self):
        for chapter, verse, plain, vocalized in (
            (18, 1, 'عوجا', 'عِوَجَا'),
            (69, 28, 'ماليه', 'مَالِيَهْ'),
        ):
            for with_tashkeel, ending in ((False, plain), (True, vocalized)):
                with self.subTest(chapter=chapter, verse=verse, with_tashkeel=with_tashkeel):
                    self.assertTrue(get_verse(chapter, verse, with_tashkeel).endswith(ending))

    def test_get_sura(self):
        self.assertEqual(len(get_sura(1)), 7)
        self.assertEqual(len(get_sura(2)), 286)
        self.assertEqual(len(get_sura(49)), 18)
        self.assertEqual(len(get_sura(76)), 31)

        self.assertEqual(len(get_sura(1, True)), 7)
        self.assertEqual(len(get_sura(2, True)), 286)
        self.assertEqual(len(get_sura(49, True)), 18)
        self.assertEqual(len(get_sura(76, True)), 31)

    def test_fetch_aya(self):
        aya = 'يختص برحمته من يشاء والله ذو الفضل العظيم'
        self.assertEqual(fetch_aya(3, 74), aya)

        aya = 'الم'
        self.assertEqual(fetch_aya(29, 1), aya)


        self.assertEqual(len(fetch_aya(28, 88)), 82)

        aya = 'الر تلك ءايت الكتب الحكيم'
        self.assertEqual(fetch_aya(10, 1), aya)

        aya = 'واتبع ما يوحى إليك واصبر حتى يحكم الله وهو خير الحكمين'
        self.assertEqual(fetch_aya(10, 109), aya)

        self.assertEqual(len(fetch_aya(6, 165)), 105)

        aya = 'الحمد لله رب العلمين'
        self.assertEqual(fetch_aya(1, 2), aya)

    def test_invalid_chapter_numbers(self):
        for chapter in (0, -1, 115, True, '1'):
            with self.subTest(chapter=chapter):
                with self.assertRaises(ValueError):
                    get_sura(chapter)
                with self.assertRaises(ValueError):
                    get_sura_name(chapter)
                with self.assertRaises(ValueError):
                    fetch_aya(chapter, 1)
                self.assertEqual(get_verse(chapter, 1), '')
        self.assertEqual(get_sura_name(114), get_sura_name()[-1])

    def test_invalid_verses_and_last_valid_verse(self):
        for verse in (0, -1, 8, True, '1'):
            with self.subTest(verse=verse):
                with self.assertRaises(ValueError):
                    fetch_aya(1, verse)
                self.assertEqual(get_verse(1, verse), '')
        self.assertEqual(fetch_aya(1, 7), get_sura(1)[-1])
        self.assertEqual(get_verse(114, 6), get_sura(114)[-1])

    def test_get_sura_number_finds_every_sura_by_name(self):
        for number in range(1, 115):
            with self.subTest(sura=number):
                name = get_sura_name(number)
                self.assertEqual(get_sura_number(name), number)

    def test_get_sura_number_rejects_unknown_names(self):
        for name in ('الفاتحه', 'Al-Fatiha', ''):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    get_sura_number(name)




if __name__ == '__main__':
    unittest.main()
