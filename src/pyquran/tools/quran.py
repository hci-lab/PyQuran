"""This module contains functions for retrieving text from the Quran.
"""
import unicodedata
from importlib.resources import files
from xml.etree import ElementTree

from . import arabic as ar
from . import error, filtering

# The corpus ships inside the package (pyquran/QuranCorpus/), so it is found
# the same way whether PyQuran runs from a checkout, a wheel, or a zip.
corpus_path = files('pyquran') / 'QuranCorpus' / 'quran-uthmani.xml'

# Parse the XML.
with corpus_path.open('rb') as corpus_file:
    quran_tree = ElementTree.parse(corpus_file)

# Letters that are commonly typed in place of one another in sura names.
_SPELLING_VARIANTS = str.maketrans({
    'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا',
    'ؤ': 'و', 'ئ': 'ي', 'ى': 'ي', 'ة': 'ه',
})


def _sura_name_key(name):
    """Reduce a sura name to a key that its common spellings share."""
    # Drop diacritics, Quranic marks, tatweel and extra spaces.
    name = ''.join(c for c in name
                   if not unicodedata.category(c).startswith('M')
                   and c != '\u0640')
    return ' '.join(name.split()).translate(_SPELLING_VARIANTS)


def _build_sura_lookup():
    """Map the key of each sura name, with and without ال, to its number."""
    lookup = {}
    for number, sura in enumerate(quran_tree.findall('sura'), 1):
        key = _sura_name_key(sura.attrib['name'])
        lookup[key] = number
        # The article is optional (فاتحة finds الفاتحة). The space check is
        # for آل عمران, the only such name: آل is a word, not the article.
        if key.startswith('ال') and not key.startswith('ال '):
            lookup[key[2:]] = number
    return lookup


_sura_numbers_by_key = _build_sura_lookup()


def _validate_sura_number(sura_number):
    message = "Sura number must be an integer between 1 and 114, inclusive."
    error.is_int(sura_number, message)
    if not 1 <= sura_number <= ar.swar_num:
        raise ValueError(message)


def get_sura(sura_number, with_tashkeel=False, basmalah=False):
    """Return a sura as a list of verses.

    Args:
        sura_number: The sura's position in the Mushaf, an integer from 1 to 114.
        with_tashkeel: Boolean. If true, return the sura with tashkeel.
                       Otherwise, return it without tashkeel.
        basmalah: A Boolean indicating whether to add the basmalah as an aya.
    Returns:
         [str]: A list of the sura's ayat.

    Note:
        The index starts at zero, so aya number x is at index (x-1) in the
        returned list.

    Example:
    ```python
    >>> q.quran.get_sura(108, with_tashkeel=True)
    ['إِنَّا أَعْطَيْنَكَ الْكَوْثَرَ',
     'فَصَلِّ لِرَبِّكَ وَانْحَرْ',
     'إِنَّ شَانِئَكَ هُوَ الْأَبْتَرُ']

    ```
    """
    
    _validate_sura_number(sura_number)

    message = "The second parameter must be bool, it an optional False by default"
    error.is_bool(with_tashkeel, message)
       
    
    sura_number -= 1
    sura = []
    suras_list = quran_tree.findall('sura')
    ayat = suras_list[sura_number]

    for aya in ayat:
        sura.append(aya.attrib['text'])

    if basmalah and sura_number != 1 -1 and sura_number != 9 -1:
        #suras_list[0][0].attrib['text']
        bismilah = [suras_list[0][0].attrib['text']]
        sura = bismilah + sura

    uthmanic_free_sura = []
    for aya in sura:
        # Filtering can leave a vowel before a shadda (e.g. 7:196 after removing
        # the small high yeh), so restore the shadda-first order afterwards.
        uthmanic_free_sura.append(ar.normalize_mark_order(
            filtering.recitation_symbols_filter(aya)))

    if not with_tashkeel:
       return list(map(ar.strip_tashkeel, uthmanic_free_sura)) 
    else:
       return uthmanic_free_sura


def fetch_aya(sura_number, aya_number):
    """

    Args:
        param1 (int): The sura's position in the Mus'haf.
        param2 (int): The aya's position in the Mus'haf.

    Returns:
        str: An aya as a string.

    """

    error.is_int(aya_number, "Aya number must be a positive integer.")
    sura = get_sura(sura_number)
    if not 1 <= aya_number <= len(sura):
        raise ValueError("Aya number must be between 1 and the number of ayat in the sura.")
    return sura[aya_number - 1]



def retrieve_qruan_as_one_string():
    quran_string = ''
    for i in range (1, 115):
        for aya in get_sura(i, with_tashkeel=True):
                quran_string += aya + ' '
    return quran_string

def get_sura_number(sura_name):
    """Return the number of the sura with the given name.

    The name may be spelled as get_sura_name() returns it or with common
    variants: with or without diacritics, any hamza form (أ إ آ ؤ ئ),
    ة or ه, ى or ي, and with or without the article ال.

    Args:
        sura_name (str): The sura name.

    Returns:
        int: The sura's position in the Mushaf, from 1 to 114.

    Raises:
        ValueError: If no sura has that name.

    Example:
    ```python
    >>> q.quran.get_sura_number('الملك')
    67
    >>> q.quran.get_sura_number('الفاتحه')
    1

    ```
    """
    if isinstance(sura_name, str):
        number = _sura_numbers_by_key.get(_sura_name_key(sura_name))
        if number is not None:
            return number
    raise ValueError(f'Unknown sura name: {sura_name!r}. Use the name as '
                     'get_sura_name() returns it.')

def get_sura_name(sura_number=None):
    """Return the name of the sura numbered `sura_number`. If `sura_number=None`,
    return a list of all sura names.

    Args:
        sura_number: Optional. The sura's position in the Mushaf, an integer from 1 to 114.

    Returns:
        str: The name of the sura numbered sura_number.
        [str]: A list of all sura names if the sura_number parameter is None.

    Example:
    ```python
    >>> q.quran.get_sura_name(2)
    'البقرة'

    ```
    """
    # Get all suras.
    suras_list = quran_tree.findall('sura')
    if sura_number is None :
        suraName = [(suras_list[i].attrib['name']) for i in range(0,114)]
    else:
        # Get suraName.
        _validate_sura_number(sura_number)
        suraName = suras_list[sura_number-1].attrib['name']
    # Return suraName.
    return  suraName



# Redundant:
# 
def get_verse(sura_number, verse_number, with_tashkeel=False):
    """
        Get a specific verse from a specific chapter.
        
        Args:
            sura_number: The sura's position in the Mushaf, an integer from 1 to 114.
            verse_number: The verse number, an integer greater than zero.
            with_tashkeel: Boolean. If true, return the sura with tashkeel.
                           Otherwise, return it without tashkeel.

        Returns:
            str: A verse.

        Example:
        ```python
        >>> q.quran.get_verse(sura_number=1, verse_number=2)
        'الحمد لله رب العلمين'

        ```
    """
    if type(verse_number) is not int or verse_number <= 0:
        return ""
    try:
        return get_sura(sura_number,with_tashkeel)[verse_number-1]
    except (ValueError, IndexError):
        return ""
