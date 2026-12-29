"""Main PyQuran library module.

* Date: Sat Nov 18 03:30:41 EET 2017

This module contains tools for `Quranic Analysis`.
(A more detailed description will follow.)

"""
import functools
import operator
import re
import difflib as dif
from collections import Counter, OrderedDict, defaultdict
from itertools import chain

import numpy
from pyarabic.araby import strip_tashkeel, strip_tatweel, separate

from ..tools import arabic, buckwalter, error, quran, searchHelper, shapeHelper
from ..tools.arabic import *

from xml.etree.ElementTree import ElementTree
from xml.etree.ElementTree import Element
import xml.etree.ElementTree as etree
from xml.dom import minidom

def parse_sura(n, alphabets=['ل', 'ب']):
    """Parse the sura and return a matrix (ndarray) with one row per aya
    and as many columns as there are letters in alphabets.

    What it does:
        Count the occurrences of each letter in alphabets for each aya.

        If `A` is an ndarray,
        then A[i,j] is the number of occurrences of the letter
        alphabets[j] in aya i.

    Args:
        param1 (int): the position of the sura in the Mus'haf.
        param2 ([str]): a list of letters.

    Returns:
        ndarray: a matrix with dimensions (a * m), where
        `a` is the number of ayat in the sura and
        `m` is the number of letters passed to the function through alphabets[].

    Issue:
        1. Your editor may flip a list of Arabic letters so that the first
           character appears on the right. In a list of English characters,
           the first element appears on the left.

        2. I didn't set the length of alphabets[] to 29 by default.
           Try it by supplying some letters in alphabets.

    """
    # Get the nth sura.
    sura  = quran.get_sura(n)
    # Get the ndarray dimensions.
    a = len(sura)
    m = len(alphabets)
    # Build an ndarray with the appropriate dimensions.
    A = numpy.zeros((a,m), dtype=int)


    # Fill the ndarray with the occurrence counts for alphabets[].
    i = 0 # number of the current aya
    j = 0 # occurrences
    for aya in sura:
        for letter in alphabets:
            A[i,j] = aya.count(letter)
            j += 1
        j = 0
        i += 1

    return A





def get_frequency(sentence):
    """Compute the frequency of each word in a sentence.

    Args:
        sentence (string): the sentence in which to count word occurrences.

    Returns:
        dict: {str: int}

    Example:
    ```python
    >>> q.get_frequency(q.quran.get_verse(1, 1))
    {'بسم': 1, 'الله': 1, 'الرحمن': 1, 'الرحيم': 1}

    ```
    """
    if type(sentence) != str:
        raise TypeError('sentece should be string')
    # Split the sentence into words.
    word_list = normalize_mark_order(sentence).split()
    # Count the occurrences of each unique word.
    frequency = Counter(word_list)
    # Sort by frequency in descending order.
    sorted_freq = dict(sorted(frequency.items(),key=operator.itemgetter(1),reverse=True))
    return sorted_freq



def generate_frequency_dictionary(suraNumber=None):
    """Count each word in a sura or in the whole Quran.

    Args:
        suraNumber (int): chapter number from 1 to 114. Omit to count all chapters.

    Returns:
        dict: each key is a word (str) and its value is the number of occurrences (int).

    Example:
    ```python
    >>> q.generate_frequency_dictionary(114)
    {'الناس': 4,
     'من': 2,
     'قل': 1,
     'أعوذ': 1,
     'برب': 1,
     'ملك': 1,
     'إله': 1,
     'شر': 1,
     'الوسواس': 1,
     'الخناس': 1,
     'الذى': 1,
     'يوسوس': 1,
     'فى': 1,
     'صدور': 1,
     'الجنة': 1,
     'والناس': 1}

    ```
    """
    if suraNumber is None:
        sura_numbers = range(1, arabic.swar_num + 1)
    else:
        if type(suraNumber) is not int:
            raise TypeError('suraNumber should be integer')
        if not 1 <= suraNumber <= arabic.swar_num:
            raise ValueError('suraNumber should be in range [1-114]')
        sura_numbers = (suraNumber,)

    verses = (verse for number in sura_numbers for verse in quran.get_sura(number))
    return get_frequency(' '.join(verses))


def check_sura_with_frequency(sura_num, freq_dec):
    """Check whether the dictionary contains every word in the sura with its true count.

    Args:
        sura_num (int): sura number from 1 to 114.
        freq_dec (dict): word counts to check.

    Returns:
        bool: True if the words and their counts match the sura.
    Example:
    ```python
    >>> frequency_dic = q.generate_frequency_dictionary(114)
    >>> q.check_sura_with_frequency(114, frequency_dic)
    True

    ```
    """
    if type(sura_num) != int:
        raise TypeError('sura_num should be integer')
    if type(freq_dec) != dict:
        raise TypeError('freq_dec should be dictionary')
    return freq_dec == generate_frequency_dictionary(sura_num)





def sort_dictionary_by_similarity(frequency_dictionary,threshold=0.8):
    """Group words by similarity. Sort the words in each group by frequency,
    most common first, and sort the groups in descending order.

    Args:
        frequency_dictionary: dict, the frequency dictionary to sort.
    Returns:
        dict: a sorted dictionary of the form {str: int}.

    Example:
    ```python
    >>> frequency_dic = q.generate_frequency_dictionary(113)

    # Similar words (threshold 0.8) are grouped; the most frequent group comes first.
    >>> q.sort_dictionary_by_similarity(frequency_dic)
    {'شر': 4,
     'ومن': 3,
     'من': 1,
     'إذا': 2,
     'حاسد': 1,
     'حسد': 1,
     'قل': 1,
     'أعوذ': 1,
     'برب': 1,
     'الفلق': 1,
     'ما': 1,
     'خلق': 1,
     'غاسق': 1,
     'وقب': 1,
     'النفثت': 1,
     'فى': 1,
     'العقد': 1}

    ```
    """
    if type(threshold) != float:
        raise TypeError('threshold should be float')
    if type(frequency_dictionary) != dict:
        raise TypeError('frequency_dictionary should be dictionary')
    if threshold < 0 or threshold > 1:
        raise ValueError('threshold should be float number in range [0-1]')

    # Each dictionary in the list, referred to as 'X', contains similar words.
    list_of_dics = []
    # Each key is the position of an 'X', and its value is the sum of the frequencies in that 'X'.
    list_of_dics_counts = dict()
    # Count the dictionaries.
    dic_num=0
    # Use the lock list to track words added to an 'X'.
    occurrence_list = set()
    # Loop over all words to group them.
    for word,count in frequency_dictionary.items():
        # Check whether an 'X' has locked the word.
        if word not in occurrence_list:
            # Sum all frequencies in this 'X'.
            sum_of_freqs = count
            # Create a new 'X' and add the first word.
            sub_dic = dict({word:count})
            # Add the word to the occurrence list to lock it.
            occurrence_list.add(word)
            # Loop over the remaining words to find similar words.
            for sub_word,sub_count in frequency_dictionary.items():
                # Check whether the word is locked.
                if sub_word not in occurrence_list:
                    # Compute the similarity probability.
                    similarity_prob = dif.SequenceMatcher(None,word,sub_word).ratio()
                    # Compare the word's similarity probability with the threshold.
                    if similarity_prob >= threshold:
                        # Add sub_word as a new word in this 'X'.
                        sub_dic[sub_word] = sub_count
                        # Lock the new word.
                        occurrence_list.add(sub_word)
                        # Add the new word's frequency to sum_of_freqs.
                        sum_of_freqs +=sub_count
            # Append 'X' to the list of dictionaries.
            list_of_dics.append(sub_dic)
            # Record the position of this 'X' and the sum of its frequencies.
            list_of_dics_counts[dic_num] = sum_of_freqs
            # Increment the number of dictionaries.
            dic_num +=1
    # Sort the dictionaries by count in descending order, most frequent first.
    list_of_dics_counts = dict(sorted(list_of_dics_counts.items(),key=operator.itemgetter(1),reverse=True))
    # Create the frequency dictionary to return.
    new_freq_dic =dict()
    # Combine the sorted dictionaries into one dictionary.
    for position in list_of_dics_counts.keys():
        new_sub_dic = dict(sorted(list_of_dics[position].items(),key=operator.itemgetter(1),reverse=True))
        for word,count in new_sub_dic.items():
            new_freq_dic[word] = count

    return new_freq_dic



def generate_latex_table(dictionary,filename,location="."):
    """Generate LaTeX code for a frequency table.

    Args:
        dictionary (dict): the frequency dictionary.
        filename (string): the file name.
        location (string): the directory in which to save the file. Defaults to the current directory.
    Returns:
        Boolean: True if the file was generated.
                 False if there is a problem with the folder name.

    Example:
    ```python
    >>> frequency_dic = q.generate_frequency_dictionary(114)

    # True means the file 'filename.tex' was generated.
    >>> q.generate_latex_table(frequency_dic, 'filename', '../location')  # doctest: +SKIP
    True

    ```
    """
    if type(filename) != str:
        raise TypeError('filename should be string')
    if type(dictionary) != dict:
        raise TypeError('dictionary should be dictionary')

    head_code = """\\documentclass{article}
%In the preamble section include the arabtex and utf8 packages
\\usepackage{arabtex}
\\usepackage{utf8}
\\usepackage{longtable}
\\usepackage{color, colortbl}
\\usepackage{supertabular}
\\usepackage{multicol}
\\usepackage{geometry}
\\geometry{left=.1in, right=.1in, top=.1in, bottom=.1in}

\\begin{document}
\\begin{multicols}{6}
\\setcode{utf8}

\\begin{center}"""

    tail_code = """\\end{center}
\\end{multicols}
\\end{document}"""

    begin_table = """\\begin{tabular}{ P{2cm}  P{1cm}}
\\textbf{words}    & \\textbf{\\#}  \\\\
\\hline
\\\\[0.01cm]"""
    end_table= """\\end{tabular}"""
    rows_num = 40
    if location != '.':
         filename = location +"/"+ filename

    try:
        file  = open(filename+'.tex', 'w', encoding='utf8')
        file.write(head_code+'\n')
        n= int(len(dictionary)/rows_num)
        words = [("\\<"+word+"> & "+str(frequancy)+' \\\\ \n') for word, frequancy in dictionary.items()]
        start=0
        end=rows_num
        new_words = []
        for i in range(n):
            new_words = new_words+ [begin_table+'\n'] +words[start:end] +[end_table+" \n"]
            start=end
            end+=rows_num
        remain_words = len(dictionary) - rows_num*n
        if remain_words > 0:
            new_words +=  [begin_table+" \n"]+ words[-1*remain_words:]+[end_table+" \n"]
        for word in new_words:
            file.write(word)
        file.write(tail_code)
        file.close()
        return True
    except:
        return False


def shape(system):
    """Declare a new system for the alphabet. Pass the letters as a list of lists,
       grouping the letters to count as one shape in each inner list. The returned
       dictionary assigns the same value to letters in a group and distinct values
       to the remaining letters.

        Args:

            param1 ([[char]]): a list of lists of letters. Each inner list contains
                               the letters to count as one shape.
        Returns:
            dictionary: a value for every letter, with each character as a key.
            Letters counted as one shape have the same value.
    """
    newSys=system
    alphabetMap = OrderedDict()
    indx = 0

    newAlphabet = list(set(chain(*system)))
    theRestOfAlphabets = list(set(alphabet) - set(newAlphabet))

    for char in alphabet:
        if char in theRestOfAlphabets:
            alphabetMap.update({char: indx})
            indx = indx + 1
        elif char in newAlphabet:
            # Find the sublist containing this character and give all its characters the same index.
            # Drop this sublist from the system.
            systemItem = shapeHelper.searcher(newSys, char)
            for char in newSys[systemItem]:
                alphabetMap.update({char: indx})

            newSys=newSys[0:systemItem]+newSys[systemItem+1:]
            newAlphabet = list(set(chain(*newSys)))
            indx = indx + 1
    '''
    for setOfNewAlphabet in system:
        for char in setOfNewAlphabet:
            alphabetMap.update({char: indx})
        indx = indx + 1

    for char in theRestOfAlphabets:
        alphabetMap.update({char: indx})
        indx = indx + 1
    '''
    alphabetMap.update({" ": 70})
    return alphabetMap


def count_rasm(text, system=None):
    """Count the occurrences of each letter (as defined by `system`) in a sura.

    Args:
        text: [str], a list of strings. Each inner list is an ayah.
        system: Optional, [[char]]. See [Alphabetical Systems](#alphabetical-systems).
        If `system` is omitted, the normal alphabet applies.

    Returns:
        (N * P) ndarray (Matrix A): N is the number of verses and P is the alphabet (as defined in `system`).\n
        `A[i][j]` is the number of occurrences of letter `j` in verse `i`.

    Example:
    ```python
    >>> newSystem = [[q.beh, q.teh, q.theh], [q.jeem, q.hah, q.khah]]
    >>> print(q.count_rasm(q.quran.get_sura(110), newSystem))
    [[1 0 0 0 0 1 0 4 1 0 2 0 1 1 0 0 0 1 0 0 0 0 0 1 0 0 3 0 1 1 1 0 0]
     [0 0 0 2 0 0 0 5 1 0 2 2 0 1 0 1 0 0 0 0 0 0 0 2 0 0 4 0 3 1 3 1 3]
     [0 0 0 0 0 1 0 4 6 0 2 1 0 2 0 2 0 0 0 0 0 0 1 2 0 2 0 1 2 2 2 0 0]]

    ```
    """

    # There is an intersection between subsets.
    if system == None:
        alphabetMap = dict()

        indx = 0
        for char in alphabet:
            alphabetMap.update({char: indx})
            indx = indx + 1
        alphabetMap.update({" ": 70})
        p=len(alphabet)#+1 # The last one is for the space character.

    else:
        for subSys in system:
            if not isinstance(subSys, list):
                raise ValueError ("system must be list of list not list")
        if shapeHelper.check_repetation(system):
            raise ValueError("there are a repetation in your system")

        p = len(alphabet) - len(list(set(chain(*system)))) + len(system)
        alphabetMap = shape(system)
    n=len(text)
    A=numpy.zeros((n, p), dtype=int)
    i=0
    j=0
    charCount =[]
    for verse in text:
        verse=shapeHelper.convert_text_to_numbers(verse, alphabetMap)
        for k in range(0,p,1) :
            charCount.insert(j, verse.count(k))
            j+=1
        A[i, :] =charCount
        i+=1
        charCount=[]
        j=0

    return A


def get_verse_count(surah):
    """
         Take a surah as a parameter and return the number of ayat it contains.

         What it does: Count the number of verses in the surah.

         Args:
             param1 (str): a string.

         Returns:
             int: the number of verses.
    """
    return len(surah)


def count_token(text):
    """Count whitespace-separated words in one verse or a list of verses."""
    if isinstance(text, list):
        return sum(len(verse.split()) for verse in text)
    return len(text.split())



def grouping_letter_diacritics(sentance):
    """Group each letter with its diacritics.

        Args:
            sentance: str

        Returns:
            [str]: a list of _x_, where _x_ is a letter accompanied by its
            diacritics.

    Example:
    ```python
    >>> q.grouping_letter_diacritics('إِنَّا أَعْطَيْنَكَ الْكَوْثَرَ')
    ['إِ',
     'نَّ',
     'ا',
     ' ',
     'أَ',
     'عْ',
     'طَ',
     'يْ',
     'نَ',
     'كَ',
     ' ',
     'ا',
     'لْ',
     'كَ',
     'وْ',
     'ثَ',
     'رَ']

    ```
    """
    sentance = normalize_mark_order(sentance)
    hroof_with_tashkeel = []
    for index,i in enumerate(sentance):
        if sentance[index] in (alphabet or alefat or hamzat) or sentance[index] == ' ':
            k = index
            harf_with_taskeel =sentance[index]
            while((k+1) != len(sentance) and (sentance[k+1] in (tashkeel or harakat or shortharakat or tanwin ))):
                harf_with_taskeel =harf_with_taskeel+""+sentance[k+1]
                k = k + 1
            index = k
            hroof_with_tashkeel.append(harf_with_taskeel)
    return hroof_with_tashkeel



def frequency_of_character(characters, verse=None, chapterNum=0, verseNum=0, with_tashkeel=False):
    """Count the occurrences of characters in a specific verse, a sura, or the entire Quran.

        Note:
             If neither verse nor chapterNum is supplied, the count covers the entire Quran.

        Args:
             verse: str, the verse in which to count characters. Defaults to None.
             chapterNum: int, the number of the sura in which to count characters. Defaults to 0.
             verseNum: int, the verse number within the sura.
             characters: [], the list of characters to count.
             with_tashkeel: Bool, whether to search with tashkeel.

        Returns:
             {dic}: {str : int} a dictionary in which each key is a character
                    and its value is the count for that character.

        Example:
        ```python
        # Count characters in verse 2 of every sura.
        >>> q.frequency_of_character(['أ', 'ب', 'تُ'], verseNum=2)
        {'أ': 101, 'ب': 133, 'تُ': 0}

        # Count characters in verse 2 of chapter 1.
        >>> q.frequency_of_character(['أ', 'ب', 'تُ'], chapterNum=1, verseNum=2)
        {'أ': 0, 'ب': 1, 'تُ': 0}

        # Count characters in the entire Quran. 'تُ' carries a damma, so keep the tashkeel.
        >>> q.frequency_of_character(['أ', 'ب', 'تُ'], with_tashkeel=True)
        {'أ': 8900, 'ب': 11491, 'تُ': 2149}

        ```
    """
    if type(characters) != list:
        raise TypeError('characters should be list of characters')
    if type(chapterNum) != int:
        raise TypeError('chapterNum  should be integer')
    if type(verseNum) != int:
        raise TypeError('verseNum  should be integer')

    # Count the characters in the corpus mark order, but report each count under
    # the caller's own spelling.
    requested = characters
    characters = [normalize_mark_order(char) for char in requested]
    if isinstance(verse, str):
        verse = normalize_mark_order(verse)

    # Store the frequencies in a dictionary.
    frequency = dict()
    # Check whether to count characters in a specific verse.
    if verse!=None:
        if type(verse) != str:
            raise TypeError('verse should be string')
        if not with_tashkeel:
            verse = strip_tashkeel(verse)
        # Count character frequencies.
        frequency = searchHelper.hellper_frequency_of_chars_in_verse(verse,characters)

    # Check whether to count characters in a specific chapter.
    elif chapterNum!=0:
        if chapterNum <0 or chapterNum > arabic.swar_num:
            raise ValueError('chapterNum should be integer number in range [1-114]')
        # Check whether to count characters in a specific verse of this chapter.
        if verseNum!=0:
            # Check whether verseNum is out of range.
            if(verseNum<0):
                raise ValueError('chapterNum should be positive integer ')
            verse = quran.get_sura(chapterNum,with_tashkeel=with_tashkeel)[verseNum-1]
            # Count character frequencies.
            frequency = searchHelper.hellper_frequency_of_chars_in_verse(verse,characters)
        else:
            # Count characters in the entire chapter.
            chapter = " ".join(quran.get_sura(chapterNum,with_tashkeel=with_tashkeel))
            # Count character frequencies.
            frequency = searchHelper.hellper_frequency_of_chars_in_verse(chapter,characters)
    else:
        if verseNum!=0:
            if(verseNum<0):
                raise ValueError('chapterNum should be positive integer ')
            # Count characters in a specific verse across the Quran.
            Quran = ""
            for i in range(swar_num):
                 Quran = Quran +" "+quran.get_verse(i+1,verseNum,with_tashkeel=with_tashkeel)+" "
            # Count character frequencies.
            frequency = searchHelper.hellper_frequency_of_chars_in_verse(Quran,characters)
        else:
            # Count characters in the entire Quran.
            Quran = ""
            for i in range(swar_num):
                 Quran = Quran +" "+ " ".join(quran.get_sura(i+1,with_tashkeel=with_tashkeel))+" "
            # Count character frequencies.
            frequency = searchHelper.hellper_frequency_of_chars_in_verse(Quran,characters)
    return {char: frequency[normalized] for char, normalized in zip(requested, characters)}




def get_token(tokenNum,verseNum,chapterNum,with_tashkeel=False):
    """
        Get a token from a specific verse in a specific chapter.

        Args:
            tokenNum (int): the position of the token.
            verseNum (int): the verse number.
            chapterNum (int): the chapter number.
            with_tashkeel (int): whether to search with tashkeel.

        Returns:
            str: the returned verse.

        Example:
        ```python
        >>> q.get_token(tokenNum=4, verseNum=1, chapterNum=1, with_tashkeel=True)
        'الرَّحِيمِ'

        ```
    """
    if type(tokenNum) != int:
        raise TypeError('tokenNum should be integer')
    if type(chapterNum) != int:
        raise TypeError('chapterNum  should be integer')
    if type(verseNum) != int:
        raise TypeError('verseNum  should be integer')

    if not 1 <= chapterNum <= arabic.swar_num:
        raise ValueError('chapterNum should be integer number in range [1-114]')
    if tokenNum <= 0:
        raise ValueError('tokenNum should be positive integer numbers and > 0')
    if verseNum < 0:
        raise ValueError('verseNum must be a positive integer')

    tokens = quran.get_verse(chapterNum, verseNum, with_tashkeel).split()
    if tokenNum > len(tokens):
        return ""
    return tokens[tokenNum - 1]








def search_sequence(sequancesList,verse=None,chapterNum=0,verseNum=0,mode=3):
    """Take a list of sequences and return the matches found in a verse,
    a chapter, or the entire Quran.

        For each match, the function returns:
            1 - the matched sequence
            2 - the number of the chapter in which it occurs
            3 - the token number for a word, or 0 for a sentence

        Note:
             - If verse != None, search that verse.

             - If verse is omitted and chapterNum and verseNum are supplied,
               search the specified verse.

             - If verse and verseNum are omitted and chapterNum is supplied,
               search that chapter.

             - If verse, chapterNum, and verseNum are all omitted,
               search the entire Quran.

        The search modes are:

            - Search for a sequence with tashkeel and return the match with tashkeel.

            - Search for a sequence without tashkeel and return the match without tashkeel.

            - Search for a sequence without tashkeel and return the match with tashkeel.


        Args:
            chapterNum: int, the number of the chapter to search.
            verseNum: int, the number of the verse to search.
            sequancesList: [], a list of sequences to match.
            mode: int, the search mode. Defaults to 3.

        Returns:
            dict: each key is a sequence and its value is a list of matched sequences and their positions.

        Example:
        ```python
        # Search only chapter 1 using mode 3 (the default).
        # The result maps each sequence to a list of
        # (matched_sequence, position, verse_number, chapter_number) tuples.
        # The position is 0 for a phrase and the word position for a single word.
        >>> q.search_sequence(sequancesList=['ملك يوم الدين'], chapterNum=1)
        {'ملك يوم الدين': [('مَلِكِ يَوْمِ الدِّينِ', 0, 4, 1)]}

        # Search the entire Quran using mode 3 (the default).
        >>> q.search_sequence(sequancesList=['ملك يوم'])
        {'ملك يوم': [('مَلِكِ يَوْمِ', 0, 4, 1),
                     ('الْمُلْكُ يَوْمَ', 0, 73, 6),
                     ('الْمُلْكُ يَوْمَئِذٍ', 0, 56, 22),
                     ('الْمُلْكُ يَوْمَئِذٍ', 0, 26, 25)]}

        ```
    """
    if type(sequancesList) != list:
        raise TypeError('sequancesList should to be list of strings')
    if type(verse) != str and verse != None:
        raise TypeError('verse should to be string')
    if type(chapterNum) != int:
        raise ValueError('chapterNum  should be integer')
    if type(verseNum) != int:
        raise ValueError('verseNum  should be integer')

    if chapterNum < 0 or chapterNum > arabic.swar_num:
        raise ValueError('chapterNum should be integer number in range [1-114]')
    if(verseNum<0):
        raise ValueError('verseNumr should be positive integer and > 0')
    if mode <= 0 or mode > 3:
        raise ValueError('mode should be positive integer numbers 1,2 or 3 only')


    if verse is not None:
        verse = normalize_mark_order(verse)

    final_dict = dict()
    # Loop over all sequences.
    for sequance in sequancesList:
        # Check for mode 1 (with tashkeel to with tashkeel).
        if mode==1:
             final_dict[sequance] = searchHelper.hellper_pre_search_sequance(
                                    sequance=normalize_mark_order(sequance),
                                    verse=verse,
                                    chapterNum=chapterNum,
                                    verseNum=verseNum,
                                    with_tashkeel=True)
        # Check for mode 2 (without tashkeel to without tashkeel).
        elif mode==2:
            final_dict[sequance] = searchHelper.hellper_pre_search_sequance(
                                   sequance=sequance,
                                   verse=verse,
                                   chapterNum=chapterNum,
                                   verseNum=verseNum,
                                   with_tashkeel=False)
        # Check for mode 3 (without tashkeel to with tashkeel).
        elif mode==3:
            sequance = strip_tashkeel(sequance)
            final_dict[sequance] = searchHelper.hellper_pre_search_sequance(
                                   sequance=sequance,
                                   verse=verse,
                                   chapterNum=chapterNum,
                                   verseNum=verseNum,
                                   with_tashkeel=True,
                                   mode3=True)
    return final_dict




def search_string_with_tashkeel(string, key):
    """
      Args:
         string: str, the sentence in which to search for the key.
         key: str, the tashkeel pattern.


      Assumption:
         Searches for tashkeel explicitly included in the string.

      Returns:
         If matches are found, a list of pairs (x, y), where x and y are the
         start and end indices of each match.
         If no matches are found, [].

      Example:
        ```python
        >>> string = 'صِفْ ذَاْ ثَنَاْ كَمْ جَاْدَ شَخْصٌ'

        # Find every fatha followed by a sukun.
        >>> q.search_string_with_tashkeel(string, q.fatha + q.sukun)
        [(3, 5), (7, 9), (10, 12), (13, 15), (17, 19)]

        ```

    """

    error.is_string(string, 'You must pass an string.')

    string = normalize_mark_order(string)
    key = normalize_mark_order(key)

    # Tashkeel pattern
    string_tashkeel_only = searchHelper.get_string_taskeel(string)

    # Search for the tashkeel pattern.
    results = []
    for m in re.finditer(key, string_tashkeel_only):

        spacesBeforeStart = \
            searchHelper.count_spaces_before_index(string_tashkeel_only, m.start())
        spacesBeforeEnd = \
            searchHelper.count_spaces_before_index(string_tashkeel_only, m.start())

        begin =  m.start() * 2 - spacesBeforeStart
        end   = m.end() * 2 - spacesBeforeEnd
        one_result = (m.start(), m.end())
        results.append(one_result)

    if results == []:
        return []
    else:
        return results


def buckwalter_transliteration(string, reverse=False):
   """Transliterate between Arabic and Buckwalter in either direction.
      See [Buckwalter](https://en.wikipedia.org/wiki/Buckwalter_transliteration).

     Args:
         string: The string to transliterate.
         reverse: Optional boolean. `False` transliterates from Arabic to
         Buckwalter. `True` transliterates from Buckwalter to Arabic.

     Returns:
         str: The transliterated string.



    Example:
    ```python
    >>> q.buckwalter_transliteration('إِنَّا أَعْطَيْنَكَ الْكَوْثَرَ')
    '<in~aA >aEoTayonaka Alokawovara'

    ```
    """
   for key, value in buckwalter.buck2uni.items():
       if not reverse:
            string = string.replace(value, key)
       else:
            string = string.replace(key, value)
   return string


def get_tashkeel_binary(ayah):
  '''
     get_tashkeel_pattern takes a string or list (an ayah or a token) and converts it to zeros and ones.

     What it does:
           Takes a token (an ayah or part of an ayah) and maps sukoon and characters
           without diacritics to zero and characters with harakat or tanwin to one.
     Args:
           param1 (str): a string or list

     Returns:
           str: Zeros and ones for each token.
  '''

  marksDictionary = {'ْ': 0, '': 0, 'ُ': 1, 'َ': 1, 'ِ': 1, 'ّ': 1, 'ٌ': 1, 'ً': 1, 'ٍ': 1}
  charWithOutTashkeelOrSukun = ''
  tashkeelPatternList = []  # list of zeros and ones
  marksList = []

  # Convert the list to a string without spaces.
  ayahModified = ''.join(ayah.strip())
  tashkeelPatternStringWithSpace = ''

  # Check whether the ayah contains a tatweel.
  if(tatweel in ayahModified):
     ayahModified = strip_tatweel(ayahModified)

  # If the ayah contains alef_mad, unpack it.
  if (alef_mad in ayahModified):
      ayahModified = unpack_alef_mad(ayahModified)


  # Separate the tashkeel from the ayah.
  ayahOrAyatWithoutTashkeel, marks = separate(ayahModified)

  for mark in marks:
    # PyArabic uses 'ـ' for characters without tashkeel. For that placeholder,
    # append the corresponding mark and pattern. Otherwise, append the haraka
    # to the marks list and its zero or one to the tashkeel pattern list.
    if (mark != 'ـ'):
      marksList.append(mark)
      tashkeelPatternList.append(marksDictionary[mark])
    else:
      marksList.append(charWithOutTashkeelOrSukun)
      tashkeelPatternList.append(marksDictionary[charWithOutTashkeelOrSukun])

  # Convert the tashkeel pattern list to a string, separating tokens in the ayah with spaces.
  for posOfCharInAyah in range(0, len(ayahOrAyatWithoutTashkeel)):
    if ayahOrAyatWithoutTashkeel[posOfCharInAyah] == ' ' and tashkeelPatternList[posOfCharInAyah] == 0:
         tashkeelPatternStringWithSpace += ' '
    else:
         tashkeelPatternStringWithSpace += str(tashkeelPatternList[posOfCharInAyah])
  return tashkeelPatternStringWithSpace, marksList


def factor_alef_mad(sentance):
  '''Return `sentance` with alef_mad factored into alef_hamza and alef_wasel.

     Args:
         sentance: str, a string or list.

     Returns:
         str: The sentence with alef_mad factored.

     Example:
    ```python
    >>> q.factor_alef_mad('آ')
    'أَأْ'

    ```
  '''
  ayahWithUnpackAlefMad = ''
  for charOfAyah in sentance:
     if charOfAyah != 'آ':
         ayahWithUnpackAlefMad += charOfAyah
     else:
         ayahWithUnpackAlefMad += 'أَ'
         ayahWithUnpackAlefMad += 'أْ'
  return ayahWithUnpackAlefMad




def check_system(system, index=None):
    '''Return the alphabet, including groups of letters treated as one letter.
    If you pass an index as the optional second argument, return only the letter
    at that index in the alphabet.


     Args:
        system: [[char]], a list of letters. Each sublist contains letters to be
        treated as one letter. See [Alphabetical Systems](#alphabetical-systems).
        index: Optional integer giving the index of a letter in the new system.

     Returns:
         list: The full sorted system or a specific index.

    Example:
    ```python
    >>> q.check_system([[q.alef, q.beh]])
    [['ء'],
     ['ٔ'],
     ['آ'],
     ['أ'],
     ['ؤ'],
     ['إ'],
     ['ئ'],
     ['ا', 'ب'],
     ['ة'],
     ['ت'],
     ['ث'],
     ['ج'],
     ['ح'],
     ['خ'],
     ['د'],
     ['ذ'],
     ['ر'],
     ['ز'],
     ['س'],
     ['ش'],
     ['ص'],
     ['ض'],
     ['ط'],
     ['ظ'],
     ['ع'],
     ['غ'],
     ['ف'],
     ['ق'],
     ['ك'],
     ['ل'],
     ['م'],
     ['ن'],
     ['ه'],
     ['و'],
     ['ى'],
     ['ي']]

    ```
    The example prints each letter as one element of a new alphabet list.
    The two letters alef and beh are treated as one letter.
    '''
    if shapeHelper.check_repetation(system) == True:
        raise ValueError ("there is a repetition in your system")


    p = len(alphabet) - len(list(set(chain(*system)))) + len(system)

    systemDict = shape(system)
    fullSys = [[key for key, value in systemDict.items() if value == i] for i
               in range(p)]
    if index==None:
        return fullSys
    else:
        return fullSys[index]


def search_with_pattern(pattern,sentence=None,verseNum=None,chapterNum=None,threshold=1):
    '''
       Search the sentence's pattern of zeros and ones using the similarity
       threshold and return the words covered by each match.

       Args:
           pattern (str): The pattern of zeros and ones to search for.
           sentence (str): The Arabic string with tashkeel to search.
           verseNum (int): The number of the verse to search.
           chapterNum (int): The number of the chapter to search.
           threshold (float): The similarity threshold. A value of 1 requires
                              an exact match. Other values return matches
                              according to the specified threshold.

       Cases:
           1. If you pass **sentence**, alone or with other arguments,
              the function searches only that sentence.
           2. If you omit **sentence** and pass **verseNum** and **chapterNum**,
              the function searches only the specified verse in that chapter.
           3. If you omit **sentence** and **verseNum** and pass only **chapterNum**,
              the function searches only that chapter.
           4. If you omit all arguments, the function searches **the entire Quran**.
              This is discouraged because it takes a long time.

       Returns:
           [list]: The matching words or sentences, or an empty list if no matches are found.

       Note: The search time depends on the threshold and the size of the chapter.
             Searching the entire Quran is unsupported because it takes more than 11 minutes.

       Example:
       ```python
       # Search only chapter 1.
       >>> q.search_with_pattern("011101", chapterNum=1)
       ['لِلَّهِ رَبِّ',
        'الْعَلَمِينَ',
        'أَنْعَمْتَ عَلَيْهِمْ',
        'الْمَغْضُوبِ عَلَيْهِمْ']

       ```
    '''
    if type(pattern) != str or len(pattern)!= (pattern.count('0')+pattern.count('1')):
        raise TypeError('pattern should to be string of 0\'s and 1\'s like \'011011010\'')
    if type(sentence) != str and sentence != None:
        raise TypeError('sentece should to be string')
    if type(chapterNum) != int and chapterNum != None:
        raise TypeError('chapterNum  should be integer')
    if type(verseNum) != int and verseNum != None:
        raise TypeError('verseNum  should be integer')

    if chapterNum < 0 or chapterNum > arabic.swar_num:
        raise ValueError('chapterNum should be integer number in range [1-114]')
    if(verseNum!=None and  verseNum<0):
        raise ValueError('verseNumr should be positive integer and > 0')

    if threshold > 1 or threshold < 0:
       raise ValueError('Threshold should be 0 <= Threshold <= 1')
    pattern = pattern.replace(' ','')
    if len(pattern)<=0:
        raise ValueError('pattern don\'t passed')

    # Check whether a sentence was supplied.
    if sentence != None:
        # Convert the sentence to zeros and ones.
        sentence_pattern,taskieel = get_tashkeel_binary(sentence)
        return searchHelper.hellper_search_with_pattern(pattern=pattern,
                                           sentence_pattern=sentence_pattern,
                                           sentence=sentence,
                                           ratio=threshold)
    else:
        # Check whether to search a specific chapter.
        if chapterNum != None:
            # Check whether to search a specific verse.
            if verseNum != None:
                sentence = quran.get_verse(chapterNum=chapterNum,
                                     verseNum=verseNum,
                                     with_tashkeel=True)
            # Search the whole chapter.
            else:
                sentence = " ".join(quran.get_sura(chapterNum,True))
        # Search the entire Quran.
        else:
            raise ValueError('please send sentece or verseNum and chapterNum to search.')

        # Convert the sentence to zeros and ones.
        sentence_pattern,taskieel = get_tashkeel_binary(sentence)
        sentence_pattern_without_spaces = sentence_pattern.replace(" ","")
        # Check whether the pattern is absent.
        if pattern not in sentence_pattern_without_spaces:
            return []
        else:
            return searchHelper.hellper_search_with_pattern(pattern=pattern,
                                               sentence_pattern=sentence_pattern,
                                               sentence=sentence,
                                               ratio=threshold)

def frequency_sura_level(suraNumber):
    """Compute the frequency dictionary for a sura.

    Args:
        suraNumber: 1 <= Int <= 114.

    Returns:
        [aya_frequency_dictionary]: Each key in `aya_frequency_dictionary` is a
        unique word in the aya, and its value is the word's frequency.
        The list contains one frequency dictionary for each verse of the sura.


    Note:
        * A frequency dictionary is a Python dict containing word frequencies
          for an aya.
        * Each key is a word (str), and its value is the word's frequency (int).

    Example:
    
    ```python
    >>> q.frequency_sura_level(suraNumber=1)
    [{'بسم': 1, 'الله': 1, 'الرحمن': 1, 'الرحيم': 1},
     {'الحمد': 1, 'لله': 1, 'رب': 1, 'العلمين': 1},
     {'الرحمن': 1, 'الرحيم': 1},
     {'ملك': 1, 'يوم': 1, 'الدين': 1},
     {'إياك': 1, 'نعبد': 1, 'وإياك': 1, 'نستعين': 1},
     {'اهدنا': 1, 'الصرط': 1, 'المستقيم': 1},
     {'عليهم': 2,
      'صرط': 1,
      'الذين': 1,
      'أنعمت': 1,
      'غير': 1,
      'المغضوب': 1,
      'ولا': 1,
      'الضالين': 1}]

    ```
    """
    # A list of frequency dictionaries
    frequency_ayat_list = []
    for aya in quran.get_sura(suraNumber):
        frequency_ayat_list.append(get_frequency(aya))

    return frequency_ayat_list


def get_unique_words(sura_number=None):
    """Return the distinct words of the Quran, or of one sura.

    Args:
        sura_number (int): The sura number, from 1 to 114. Omit it to get
            the words of the whole Quran.

    Returns:
        {str}: The set of distinct words.

    Example:
    ```python
    >>> len(q.get_unique_words(1))
    26
    >>> 'عليهم' in q.get_unique_words(1)
    True

    ```
    """
    return set(get_words(sura_number))


def get_words(sura_number=None):
    """Return the words of the Quran, or of one sura, in Mushaf order.

    Args:
        sura_number (int): The sura number, from 1 to 114. Omit it to get
            the words of the whole Quran.

    Returns:
        [str]: The words, repeated words included.

    Example:
    ```python
    >>> q.get_words(1)[:4]
    ['بسم', 'الله', 'الرحمن', 'الرحيم']
    >>> len(q.get_words(1))
    29

    ```
    """
    if sura_number is None:
        sura_numbers = range(1, arabic.swar_num + 1)
    else:
        sura_numbers = (sura_number,)

    return [word
            for number in sura_numbers
            for aya in quran.get_sura(number)
            for word in aya.split(' ')]


def frequency_quran_level():
    """Compute word frequencies for the Quran.

    Returns:
        [sura_level_frequency_dict]: See the output of frequency_sura_level.



    """

    # * A list of sura-level frequencies.
    # * Each element lists frequencies for the verses in that sura.
    quranWordsFrequences = []

    for suraNumber in range(1, 114 +1):
        suraWordsFrequeces = frequency_sura_level(suraNumber)
        quranWordsFrequences.append(suraWordsFrequeces)

    return quranWordsFrequences


def prettify(elem):
    """Return a pretty-printed XML string for the Element.
    """
    rough_string = etree.tostring(elem, 'utf-8')
    reparsed = minidom.parseString(rough_string)
    return reparsed.toprettyxml(indent="  ")


def quran_words_frequences_data(fileName):
    """Generate word frequencies for the entire Quran in XML or JSON.

    ToDo:
        Add support for JSON as well.
    """

    # Compute the unique words.
    unique_words = get_unique_words()
    comma_separated_unique_words = ''
    for word in unique_words:
        comma_separated_unique_words += word + ','

    # Remove the extra commas.
    comma_separated_unique_words = comma_separated_unique_words.strip(',')



    # * Create the quran_words_frequences_data root tag.
    root = Element('quran_words_frequences')
    root.set('unique_words', comma_separated_unique_words)

    # * Add the root to the tree.
    tree = ElementTree(root)


    for suraNumber in range(1, 114 +1):

        sura = quran.get_sura(suraNumber)

        # * Create the sura tag.
        suraTag = Element('sura')

        # * Set the number attribute.
        suraTag.set('number', str(suraNumber))

        # Sort the unique words to ensure a consistent order in the XML.
        sura_unique_words = sorted(get_unique_words(suraNumber))
        suraTag.set('sura_unique_words', ','.join(sura_unique_words))

        ayaCounter = 1
        for aya in sura:

            # Create the aya tag.
            ayaTag = Element('aya')
            ayaTag.set('number', str(ayaCounter))

            # * Compute word frequencies for the aya.
            ayaWordsDict = get_frequency(aya)

            words_comma_separated = ''
            occurrence_comma_separated = ''

            for word in ayaWordsDict:
                words_comma_separated += word + ','
                occurrence_comma_separated += str(ayaWordsDict[word]) + ','

            # * Keep the same order.
            words_comma_separated = words_comma_separated.strip(',')
            occurrence_comma_separated = occurrence_comma_separated.strip(',')

            # * Add the attributes for words and frequencies.
            ayaTag.set('unique_words', words_comma_separated)
            ayaTag.set('unique_words_frequencies', occurrence_comma_separated)


            # * Add the aya tag to the sura tag.
            suraTag.append(ayaTag)

            ayaCounter += 1

        # * Add suraTag to the root.
        root.append(suraTag)


    # print(prettify(root))

    file = open(fileName, 'w')
    file.write(prettify(root))
    file.close()
