'''shapeHelper contains helper functions for shape.
'''


from .arabic import *
from itertools import chain

def searcher(system, ch):
    for i in range(0, len(system), 1):
        if ch in system[i]:
            return i 


def convert_text_to_numbers(text,alphabetMap):
    """
         convert_text_to_numbers converts text (a surah or an ayah) to a list of numbers
         using the alphabetMap dictionary. Pass the text to count as a list or a list of lists
         and provide a dictionary mapping each character to its number. The function returns a list of numbers.

         What it does:
         It converts each letter to its corresponding number in the supplied dictionary.

         Args:
             param1 ([str]): A list of strings, with each inner list representing an ayah.
             param2 (dict): A dictionary mapping each letter to its corresponding number.
         Returns:
             List: A list of numbers, with each character in the text converted to a number.

    """
    i=0
    textToNumber=[]
    for char in text:
        textToNumber.insert(i, alphabetMap[char])
        i = i + 1
    return textToNumber


def check_repetation(system):
    diff = len(list(chain(*system)))-len(list(set(chain(*system))))
    if diff > 0:
        return True
    else:
        return False