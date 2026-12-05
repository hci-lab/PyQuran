"""Encoding tools for applying machine learning and deep learning algorithms
to the Quran and to Arabic text in general."""

from . import arabic


def get_alphabet_tashkeel_combination(tashkeel=arabic.shortharakat):
    '''Create combinations of letters and diacritics (fatha, damma, kasra, sukun).
    Args:
        tashkeel: Optional, [char], a list of diacritics.

    Example:
    ```python
    for i in get_alphabet_tashkeel_combination():
        print(i)
    for i  in arabic.alphabet:
        print(i)
    print(len(arabic.alphabet))
    print(arabic.alphabet)
    ```
    '''
    arabic_alphabet_tashkeel = []
    for haraka in arabic.shortharakat:
        for letter in arabic.alphabet:
                arabic_alphabet_tashkeel.append(letter + haraka)

    '''
        * Add the alphabet without tashkeel before the combinations
          of letters and tashkeel.
        * [] => alphabet without tashkeel, then alphabet with fatha, ...
    '''
    alphabet = [] + arabic.alphabet
    alphabet += ' '
    arabic_alphabet_tashkeel = [''] + alphabet + arabic_alphabet_tashkeel
        
    return arabic_alphabet_tashkeel


def one_hot(string, padding_length=0):
    '''
        * Optimized for memory use.
        * Encodes each letter in the string as a one-hot vector.
        * Returns a list of one-hot vectors, each of size (1*182).
        * letter -> 1*182 vector
    '''
    cleanedString = factor_shadda_tanwin(string)
    charCleanedString = separate_token_with_dicrites(cleanedString)

    # Initialize a matrix.
    encodedString = np.zeros( (padding_length, len(lettersTashkeelCombination)) )

    letter = 0
    for char in charCleanedString:
        one_index = lettersTashkeelCombination.index(char)
        # * Add 1 for the current letter at one_index.
        encodedString[letter][one_index] = 1
        letter +=1

    return encodedString
