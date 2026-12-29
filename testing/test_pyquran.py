"""The unittest module for pyquran.py.
"""
import os
import tempfile
import unittest
from xml.etree import ElementTree

import numpy as np


from pyquran.tools.arabic import *
from pyquran.tools import quran
import pyquran


class Testing_pyquran(unittest.TestCase):

    def test_search_string_with_tashkeel(self):
        sentence = 'ﺺِﻓْ ﺫَﺍْ ﺚَﻧَﺍْ ﻚَﻣْ ﺝَﺍْﺩَ ﺶَﺨْﺻٌ'
        x = pyquran.search_string_with_tashkeel(sentence, fatha + sukun)
        y = [(3, 5), (7, 9), (10, 12), (13, 15), (17, 19)]
        self.assertEqual(x, y)


    def test_get_tashkeel_binary(self):
        binaryPatternY = '0010101'
        subAyah = 'الْأَحْيَاءُ'
        binaryPatternX =  pyquran.get_tashkeel_binary(subAyah)[0]
        self.assertEqual(binaryPatternX,binaryPatternY)
        binaryPatternY = '1010 101011 001011'
        subAyah = 'إِنَّا أَعْطَيْنَكَ الْكَوْثَرَ'
        binaryPatternX =  pyquran.get_tashkeel_binary(subAyah)[0]
        self.assertEqual(binaryPatternX,binaryPatternY)
        binaryPatternY = '101 00011 0001011 0001101'
        subAyah = 'بِسْمِ اللَّهِ الرَّحْمَنِ الرَّحِيمِ'
        binaryPatternX =  pyquran.get_tashkeel_binary(subAyah)[0]
        self.assertEqual(binaryPatternX,binaryPatternY)
        binaryPatternY = '11011 1011 10 10 00011101 110 10 00101 00111 0010101 001101 001101'
        subAyah = ' يُسَبِّحُ لِلَّهِ مَا فِي السَّمَوَاتِ وَمَا فِي الْأَرْضِ الْمَلِكِ الْقُدُّوسِ الْعَزِيزِ الْحَكِيمِ'
        binaryPatternX =  pyquran.get_tashkeel_binary(subAyah)[0]
        self.assertEqual(binaryPatternX,binaryPatternY)

        
    def test_get_frequency(self):    
        ver_w_taskeel = quran.get_verse(1,1,with_tashkeel=True)
        fre_dec = {'الرَّحِيمِ': 1, 'الرَّحْمَنِ': 1, 'اللَّهِ': 1, 'بِسْمِ': 1}
        self.assertEqual(pyquran.get_frequency(ver_w_taskeel),fre_dec)
        fre_dec={'أُنزِلَ': 2,
                 'إِلَيْكَ': 1,
                 'بِمَا': 1,
                 'قَبْلِكَ': 1,
                 'مِن': 1,
                 'هُمْ': 1,
                 'وَالَّذِينَ': 1,
                 'وَبِالْءَاخِرَةِ': 1,
                 'وَمَا': 1,
                 'يُؤْمِنُونَ': 1,
                 'يُوقِنُونَ': 1}

        freq = pyquran.get_frequency(quran.get_verse(2,4,with_tashkeel=True))
                             
        self.assertEqual(freq,fre_dec)


    def test_generate_frequency_dictionary(self):
        fre_dec = {'أحد': 2,
                   'الصمد': 1,
                   'الله': 2,
                   'قل': 1,
                   'كفوا': 1,
                   'لم': 1,
                   'له': 1,
                   'هو': 1,
                   'ولم': 2,
                   'يكن': 1,
                   'يلد': 1,
                   'يولد': 1}
        sura = pyquran.generate_frequency_dictionary(suraNumber=112)
        self.assertEqual(sura,fre_dec)


    def test_check_sura_with_frequency(self):
        freq = pyquran.generate_frequency_dictionary(suraNumber=2)
        self.assertEqual(pyquran.check_sura_with_frequency(2,freq),True)

        freq = pyquran.generate_frequency_dictionary(suraNumber=95)
        self.assertEqual(pyquran.check_sura_with_frequency(95,freq),True)

    def test_get_words_of_one_sura(self):
        words = pyquran.get_words(1)
        self.assertEqual(len(words), 29)
        self.assertEqual(words[:4], ['بسم', 'الله', 'الرحمن', 'الرحيم'])
        self.assertEqual(words[-1], 'الضالين')
        self.assertEqual(words.count('عليهم'), 2)

    def test_get_words_of_the_whole_quran(self):
        words = pyquran.get_words()
        self.assertEqual(len(words), 77433)
        by_sura = [word for number in range(1, 115)
                   for word in pyquran.get_words(number)]
        self.assertEqual(words, by_sura)

    def test_get_words_rejects_invalid_sura_numbers(self):
        for sura_number in (0, 115, '1'):
            with self.subTest(sura_number=sura_number):
                with self.assertRaises(ValueError):
                    pyquran.get_words(sura_number)

    def test_get_unique_words_of_one_sura(self):
        unique_words = pyquran.get_unique_words(1)
        self.assertEqual(len(unique_words), 26)
        self.assertEqual(unique_words,
                         set(pyquran.generate_frequency_dictionary(1)))

    def test_get_unique_words_of_the_whole_quran(self):
        self.assertEqual(len(pyquran.get_unique_words()), 14814)

    def test_get_unique_words_rejects_invalid_sura_numbers(self):
        for sura_number in (0, 115, '1'):
            with self.subTest(sura_number=sura_number):
                with self.assertRaises(ValueError):
                    pyquran.get_unique_words(sura_number)

    def test_quran_words_frequences_data_lists_sura_unique_words(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'frequencies.xml')
            pyquran.quran_words_frequences_data(path)
            suras = ElementTree.parse(path).getroot().findall('sura')

        self.assertEqual(len(suras), 114)
        for sura_number, sura in enumerate(suras, 1):
            with self.subTest(sura=sura_number):
                actual = sura.get('sura_unique_words')
                self.assertIsNotNone(actual)
                expected = sorted(pyquran.get_unique_words(sura_number))
                self.assertEqual(actual.split(','), expected)

    def test_sort_dictionary_by_similarity(self):

        freq = pyquran.generate_frequency_dictionary(suraNumber=113)
        fre_dec = {'أعوذ': 1,
                   'إذا': 2,
                   'العقد': 1,
                   'الفلق': 1,
                   'النفثت': 1,
                   'برب': 1,
                   'حاسد': 1,
                   'حسد': 1,
                   'خلق': 1,
                   'شر': 4,
                   'غاسق': 1,
                   'فى': 1,
                   'قل': 1,
                   'ما': 1,
                   'من': 1,
                   'وقب': 1,
                   'ومن': 3}
        
        self.assertEqual(pyquran.sort_dictionary_by_similarity(freq),fre_dec)

        freq = pyquran.generate_frequency_dictionary(suraNumber=112)
        fre_dec={'الله': 2, 'ولم': 2, 'قل': 1, 'هو': 1, 'الصمد': 1, 'لم': 1, 'يلد': 1, 'يولد': 1, 'له': 1, 'كفوا': 1, 'أحد': 2, 'يكن': 1}
        self.assertEqual(pyquran.sort_dictionary_by_similarity(freq,threshold=0.2),fre_dec)

        
        fre_dec={'ولم': 2, 'الصمد': 1, 'لم': 1, 'يولد': 1, 'الله': 2, 'له': 1, 'أحد': 2, 'قل': 1, 'هو': 1, 'يلد': 1, 'يكن': 1, 'كفوا': 1}
        self.assertEqual(pyquran.sort_dictionary_by_similarity(freq,threshold=0.45),fre_dec)


    def test_frequency_of_character(self):
        ver_w_taskeel = quran.get_verse(1,1,with_tashkeel=True)
        self.assertEqual(pyquran.frequency_of_character(['ا','ض',"بً"],with_tashkeel=False),{'ا': 38667, 'ض': 1686, 'بً': 0})
        self.assertEqual(pyquran.frequency_of_character(['ا','ض',"بً"],with_tashkeel=True),{'ا': 38667, 'ض': 1686, 'بً': 218})
        self.assertEqual(pyquran.frequency_of_character(['ا','ض',"بً"],verseNum=1,with_tashkeel=True),{'ا': 426, 'ض': 18, 'بً': 2})
        self.assertEqual(pyquran.frequency_of_character(['ا','ض',"بً"],verseNum=4,chapterNum=12,with_tashkeel=True),{'ا': 4, 'ض': 0, 'بً': 1})
        self.assertEqual(pyquran.frequency_of_character(['ا','ض',"بً"],verse=ver_w_taskeel),{'ا': 3, 'ض': 0, 'بً': 0})


    def test_get_token(self):
        self.assertEqual(pyquran.get_token(4,1,1),'الرحيم')
        self.assertEqual(pyquran.get_token(5,1,1),'')
        self.assertEqual(pyquran.get_token(20,0,5),'')
        with self.assertRaises(ValueError): 
           pyquran.get_token(20,0,-5)
        self.assertEqual(pyquran.get_token(95,1,5),'')
        self.assertEqual(pyquran.get_token(4,1,1,with_tashkeel=True),'الرَّحِيمِ')


    def test_search_sequence(self):

        result=pyquran.search_sequence(['بِسْمِ اللَّهِ','الرحمن'],verseNum=1,chapterNum=1)
        real={'الرحمن': [('الرَّحْمَنِ', 3, 1, 1)],
              'بسم الله': [('بِسْمِ اللَّهِ', 0, 1, 1)]}
        self.assertEqual(result,real)

        result=pyquran.search_sequence(['بِسْمِ اللَّهِ','الرحمن'],verseNum=1,chapterNum=1,mode=1)
        real={'الرحمن': [], 'بِسْمِ اللَّهِ': [('بِسْمِ اللَّهِ', 0, 1, 1)]}
        self.assertEqual(result,real)


    def test_search_substring_with_combining_hamza_in_72_2(self):
        for mode, query, expected in (
            (1, 'من', []),
            (1, 'مَنّ', [('فََٔامَنَّا', 4, 2, 72)]),
            (2, 'من', [('فٔامنا', 4, 2, 72)]),
            (3, 'من', [('فََٔامَنَّا', 4, 2, 72)]),
        ):
            with self.subTest(mode=mode, query=query):
                result = pyquran.search_sequence(
                    [query], chapterNum=72, verseNum=2, mode=mode
                )
                self.assertEqual(result, {query: expected})

    def test_search_substring_reports_each_matching_word_once(self):
        result = pyquran.search_sequence(['من'], verse='من فٔامنا منمن من', mode=2)
        self.assertEqual(result, {'من': [('من', 1), ('فٔامنا', 2), ('منمن', 3), ('من', 4)]})

    def test_search_start_anchor_matches_only_the_verse_start(self):
        for mode, query, expected_word in (
            (1, '^قُلْ', 'قُلْ'),
            (2, '^قل', 'قل'),
            (3, '^قل', 'قُلْ'),
        ):
            with self.subTest(mode=mode):
                middle = '^اللَّهُ' if mode == 1 else '^الله'
                result = pyquran.search_sequence(
                    [query, middle], chapterNum=112, verseNum=1, mode=mode
                )
                self.assertEqual(result, {query: [(expected_word, 1, 1, 112)], middle: []})

    def test_search_end_anchor_matches_only_the_verse_end(self):
        for mode, query, expected_word in (
            (1, 'أَحَدٌ$', 'أَحَدٌ'),
            (2, 'أحد$', 'أحد'),
            (3, 'أحد$', 'أَحَدٌ'),
        ):
            with self.subTest(mode=mode):
                middle = 'اللَّهُ$' if mode == 1 else 'الله$'
                result = pyquran.search_sequence(
                    [query, middle], chapterNum=112, verseNum=1, mode=mode
                )
                self.assertEqual(result, {query: [(expected_word, 4, 1, 112)], middle: []})

    def test_search_grouped_anchors_with_repeated_words(self):
        query = '(?:^من|من$)'
        result = pyquran.search_sequence([query], verse='مَنْ مَنَّ مَنٌّ', mode=3)
        self.assertEqual(result, {query: [('مَنْ', 1), ('مَنٌّ', 3)]})

    def test_search_lookahead_after_first_word_in_112_1(self):
        for mode, query, expected in (
            (1, r'^قُلْ(?=\s)', 'قُلْ'),
            (2, r'^قل(?=\s)', 'قل'),
            (3, r'^قل(?=\s)', 'قُلْ'),
        ):
            with self.subTest(mode=mode):
                result = pyquran.search_sequence([query], chapterNum=112, verseNum=1, mode=mode)
                self.assertEqual(result, {query: [(expected, 1, 1, 112)]})

    def test_search_lookbehind_before_last_word_in_112_1(self):
        for mode, query, expected in (
            (1, r'(?<=\s)أَحَدٌ$', 'أَحَدٌ'),
            (2, r'(?<=\s)أحد$', 'أحد'),
            (3, r'(?<=\s)أحد$', 'أَحَدٌ'),
        ):
            with self.subTest(mode=mode):
                result = pyquran.search_sequence([query], chapterNum=112, verseNum=1, mode=mode)
                self.assertEqual(result, {query: [(expected, 4, 1, 112)]})

    def test_search_wildcard_stays_in_word_while_lookahead_sees_separator(self):
        query = r'(?i)(a)\1.*(?=\s)'
        across_words = r'^aA.*b$'
        result = pyquran.search_sequence([query, across_words], verse='aA aa b', mode=2)
        self.assertEqual(result, {query: [('aA', 1), ('aa', 2)], across_words: []})

    def test_search_final_word_and_phrase_before_saktah(self):
        for chapter, verse, position, plain, vocalized in (
            (18, 1, 11, 'له عوجا', 'لَّهُ عِوَجَا'),
            (69, 28, 4, 'عنى ماليه', 'عَنِّى مَالِيَهْ'),
        ):
            for mode, query, expected in (
                (1, vocalized, vocalized), (2, plain, plain), (3, plain, vocalized),
            ):
                with self.subTest(chapter=chapter, verse=verse, mode=mode):
                    word_query = query.split()[-1] + '$'
                    phrase_query = query + '$'
                    result = pyquran.search_sequence(
                        [word_query, phrase_query], chapterNum=chapter, verseNum=verse, mode=mode
                    )
                    self.assertEqual(result, {
                        word_query: [(expected.split()[-1], position, verse, chapter)],
                        phrase_query: [(expected, 0, verse, chapter)],
                    })

    def test_search_anchors_with_wildcards_and_literal_symbols(self):
        queries = ['^.*', '.*$', '[^x]+', r'\^', '[$]']
        result = pyquran.search_sequence(queries, verse='من ^$ من', mode=2)
        self.assertEqual(result, {
            '^.*': [('من', 1)],
            '.*$': [('من', 3)],
            '[^x]+': [('من', 1), ('^$', 2), ('من', 3)],
            r'\^': [('^$', 2)],
            '[$]': [('^$', 2)],
        })

    def test_search_anchors_respect_surrounding_whitespace(self):
        queries = ['^من', 'من$']
        self.assertEqual(pyquran.search_sequence(queries, verse=' من ', mode=2),
                         {'^من': [], 'من$': []})
        self.assertEqual(pyquran.search_sequence(queries, verse='من\n', mode=2),
                         {'^من': [('من', 1)], 'من$': [('من', 1)]})

    def test_mode3_phrase_anchors_preserve_verse_whitespace(self):
        query = '^من من$'
        for verse in (' من من ', ' من من', 'من من ', 'من  من', 'من\tمن'):
            with self.subTest(verse=verse):
                self.assertEqual(pyquran.search_sequence([query], verse=verse, mode=3),
                                 {query: []})
        self.assertEqual(pyquran.search_sequence([query], verse='مِنْ مَنْ', mode=3),
                         {query: [('مِنْ مَنْ', 0)]})

    def test_mode3_phrase_returns_original_words_and_separators(self):
        query = r'من\s* من'
        verse = '  مِنْ  مَنْ\nمَنَّ\t مَنٌّ '
        self.assertEqual(pyquran.search_sequence([query], verse=verse, mode=3),
                         {query: [('مِنْ  مَنْ', 0), ('مَنَّ\t مَنٌّ', 0)]})

        # The phrase ends inside a word that contains a combining hamza.
        self.assertEqual(pyquran.search_sequence(['من ف'], verse=' مِنْ فََٔامَنَّا ', mode=3),
                         {'من ف': [('مِنْ فََٔامَنَّا', 0)]})

    def test_mode3_phrase_returns_no_extra_word_at_an_empty_match(self):
        query = '(?<=من من)'
        self.assertEqual(pyquran.search_sequence([query], verse='مِنْ مَنْ', mode=3),
                         {query: [('مَنْ', 0)]})

    def test_search_with_pattern(self):
        result = pyquran.search_with_pattern(pattern="01101011000101",chapterNum=2)
        real=['ءَامِنُوا كَمَا ءَامَنَ النَّاسُ', 'وَلَتَجِدَنَّهُمْ أَحْرَصَ النَّاسِ', 'بِالْمَعْرُوفِ حَقًّا عَلَى الْمُتَّقِينَ', 'بِالْمَعْرُوفِ حَقًّا عَلَى الْمُحْسِنِينَ', 'لِلتَّقْوَى وَلَا تَنسَوُا الْفَضْلَ']
        self.assertEqual(result,real)

        result=pyquran.search_with_pattern(pattern="0110101100111010101",chapterNum=2)
        self.assertEqual(result,[])

        result = pyquran.search_with_pattern(pattern="01111",chapterNum=1)
        real = ['الرَّحِيمِ مَلِكِ', 'نَعْبُدُ وَإِيَّاكَ', 'الْمُسْتَقِيمَ صِرَطَ']
        self.assertEqual(result,real)

        try:
            pyquran.search_with_pattern(pattern="01111")
            result=True
        except:
            result=False
        self.assertEqual(result,False)
            

        result=pyquran.search_with_pattern(pattern="01111",chapterNum=1,threshold=0.9)
        real=['الرَّحِيمِ مَلِكِ', 'نَعْبُدُ وَإِيَّاكَ', 'الْمُسْتَقِيمَ صِرَطَ']
        self.assertEqual(result,real)


    def test_count_rasm(self):

       # Test case 1: a short surah with a system.

       system = [[beh, teh, theh],
                 [jeem, hah, khah]]


       returnedNParray = pyquran.count_rasm(quran.get_sura(110), system)
       expectedFROW = [1, 0, 0, 0, 0, 1, 0, 4, 1, 0, 2, 0, 1, 1,
                       0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0,
                       0, 3, 0, 1, 1, 1, 0, 0]
       self.assertEqual(returnedNParray.shape, (3, 33))
       self.assertEqual(list(returnedNParray[0]), expectedFROW)

       # Shuffling a subsystem should give the same result.
       system = [[theh, beh, teh],
                 [jeem, hah, khah]]

       returnedNParray = pyquran.count_rasm(quran.get_sura(110), system)
       self.assertEqual(returnedNParray.shape, (3, 33))
       self.assertEqual(list(returnedNParray[0]), expectedFROW)

       # Shuffling the system should give the same result.
       system = [[jeem, hah, khah],
                 [theh, beh, teh]]

       returnedNParray = pyquran.count_rasm(quran.get_sura(110), system)
       self.assertEqual(returnedNParray.shape, (3, 33))
       self.assertEqual(list(returnedNParray[0]), expectedFROW)

       system = [[hah, jeem, khah],
                 [theh, teh, beh]]
       returnedNParray = pyquran.count_rasm(quran.get_sura(110), system)
       self.assertEqual(returnedNParray.shape, (3, 33))
       self.assertEqual(list(returnedNParray[0]), expectedFROW)

       # Build a very unusual system. :"D
       system = [[jeem, alef_hamza_above, waw, ghain],
                 [meem, sheen, teh_marbuta, zah],
                 [lam, alef_maksura, dal]]

       returnedNParray = pyquran.count_rasm(quran.get_sura(110), system)
       expectedFROW = [1, 0, 0, 2, 0, 1, 0, 4, 0, 0, 1, 0, 1,
                       0, 3, 1, 1, 0, 0, 1, 0, 0, 0, 1,
                       0, 0, 1, 1, 0]
       self.assertEqual(returnedNParray.shape, (3, 29))
       self.assertEqual(list(returnedNParray[0]), expectedFROW)




       # Test case 2: a long surah with a system.
       system = [[beh, teh, theh], [jeem, hah, khah]]
       returnedNParray = pyquran.count_rasm(quran.get_sura(2), system)
       self.assertEqual(returnedNParray.shape, (286, 33))

       # Test case 3: without a system.
       returnedNParray = pyquran.count_rasm(quran.get_sura(110))
       expectedFROW = [1, 0, 0, 0, 0, 1, 0, 4, 0, 0, 1, 0, 1, 1,
                       0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0,
                       1, 0, 0, 3, 0, 1, 1, 1, 0, 0]
       self.assertEqual(returnedNParray.shape, (3, 37))
       self.assertEqual(list(returnedNParray[0]), expectedFROW)

       # Test case 4: repeat a character in two subsystems.
       system = [[beh, teh, theh], [jeem, hah, khah, beh]]
       self.assertRaises(ValueError, pyquran.count_rasm, quran.get_sura(110), system)

       # Test case 5: pass a system as a flat list instead of a list of lists.
       self.assertRaises(ValueError, pyquran.count_rasm, quran.get_sura(110), [beh, teh, theh])
       self.assertRaises(ValueError, pyquran.count_rasm, quran.get_sura(110), [[beh, teh, theh], hah])


    def test_check_system(self):
        system = [[beh, teh, theh], [jeem, hah, khah]]
        actualList = pyquran.check_system(system)
        self.assertEqual(len(actualList), 33)
        indx = list(alphabet).index(beh)
        self.assertEqual(actualList[indx], [beh, teh, theh])
        indx = list(alphabet).index(jeem)
        # Subtract 2 because teh and theh count as beh (all three equal 7).
        self.assertEqual(actualList[indx-2], [jeem, hah, khah])


    def test_buckwalter_transliteration(self):
           # Test case 1: from Arabic without tashkeel to Buckwalter.
           self.assertEqual(pyquran.buckwalter_transliteration("مرحبا"), "mrHbA")

           # Test case 2: from Arabic with tashkeel to Buckwalter.
           arabicText = "يُولَدُ جَمِيعُ ٱلنّاسِ أَحْرَارًا مُتَسَاوِينَ فِي ٱلْكَرَامَةِ وَٱلْحُقُوقِ. وَقَدْ وُهِبُوا عَقْلًا وَضَمِيرًا وَعَلَيْهِمْ أَنْ يُعَامِلَ بَعْضُهُمْ بَعْضًا بِرُوحِ ٱلْإِخَاءِ"
           expectedTransliteration = "yuwladu jamiyEu {ln~Asi >aHoraArFA mutasaAwiyna fiy {lokaraAmapi wa{loHuquwqi. waqado wuhibuwA EaqolFA waDamiyrFA waEalayohimo >ano yuEaAmila baEoDuhumo baEoDFA biruwHi {lo<ixaA'i"
           self.assertEqual(pyquran.buckwalter_transliteration(arabicText),
                            expectedTransliteration)

           # Test case 3: from Buckwalter to Arabic.
           bulkwalter = "mutasaAwiyna fiy {lokaraAmapi wa{loHuquwqi."
           expectedTransliteration = "مُتَسَاوِينَ فِي ٱلْكَرَامَةِ وَٱلْحُقُوقِ."
           self.assertEqual(pyquran.buckwalter_transliteration(bulkwalter, True),
                            expectedTransliteration)

    def test_get_verse_count(self):
        # Count the verses in Al-Fatiha with the basmala.
        self.assertEqual(pyquran.get_verse_count(quran.get_sura(1)), 7)

        self.assertEqual(pyquran.get_verse_count(quran.get_sura(9)), 129)

    def test_count_token(self):
        # Count the tokens in a sura.
        self.assertEqual(pyquran.count_token(quran.get_sura(112)), 15)
        # Count the tokens in an ayah.
        self.assertEqual(pyquran.count_token(quran.get_sura(112)[0]), 4)

    def test_count_token_ignores_empty_fields(self):
        self.assertEqual(pyquran.count_token("  لا ريب   فيه  "), 3)
        self.assertEqual(pyquran.count_token(["", "لا ريب", "  فيه"]), 3)


if __name__ == '__main__':
    unittest.main()
