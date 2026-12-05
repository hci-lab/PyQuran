'''Contains Uthmanic symbols and related functions.
    Reference: en.wikipedia.org/wiki/Arabic_script_in_Unicode
'''

import re

from . import arabic, error

hamza_above     = '\u0654' # u'\u0654'
small_high_meem = '\u06e2'
small_low_meem  = '\u06ed'
small_high_seen = '\u06dc'
small_low_seen  = '\u06e3'
small_alef      = '\u0670'
small_waw       = '\u06e5'
small_yeh       = '\u06e6'
small_high_yeh  = '\u06e7'
small_high_noon = '\u06e8'
mad_lazim_mark  = '\u0653'
tatweel         = '\u0640'
alef_wasl_with_saad_above   = '\u0671'
empty_centre_high_stop      = '\u06eb'
small_high_rounded_zero     = '\u06df'
empty_center_low_stop       = '\u06ea'
small_high_upright_rectangular_zero  = '\u06e0'
rounded_high_stop_with_filled_centre = '\u06ec'

# Pause signs U+06D6 through U+06DC and the place-of-sajdah sign.
pause_and_sajdah_marks = ('ۖ', 'ۗ', 'ۘ', 'ۙ', 'ۚ', 'ۛ', small_high_seen, '۩')
small_letters = (small_yeh, small_waw, small_high_yeh)

# Tanzil 1.1 draws the standalone hamza in lām–hamza–alef on a tatweel.
# Other tatweel/hamza combinations already used a combining hamza in 1.0.2.
lam_hamza_alef = re.compile(r'(ل[َُِّْ]*)ـٔ(?=َا)')

recitationSymbols = [ 
    alef_wasl_with_saad_above, # Replace with alef
    hamza_above, # Keep
    small_high_meem, # Remove
    small_low_meem, # Remove
    *pause_and_sajdah_marks,
    small_low_seen, # Remove
    small_alef, # Remove
    small_waw, # Remove
    small_yeh, # Remove
    small_high_yeh, # Remove
    small_high_noon, # Remove
    mad_lazim_mark, # Remove
    tatweel, # Remove
    empty_centre_high_stop, # Remove
    small_high_rounded_zero, # Remove
    empty_center_low_stop, # Remove
    small_high_upright_rectangular_zero, # Remove
    rounded_high_stop_with_filled_centre # Remove
]

'my_user_name'
'''
# Cannot find hamza_above.
import tools
import arabic
x = tools.search_sequence([hamza_above])
print(x)


quran = open('QuranCorpus/quran-uthmani.txt', 'r')
quran = quran.read()
#print(quran)
print(len(quran))
print(hamza_above in quran)
import re
p = re.compile(quran)
print(p.search(hamza_above))
print(p.findall(hamza_above))
'''

"""
    Problems:
        * 'ء' (u'\u0621') is removed from AlNsaa 92.
        * hamza_above     = '\u0654' # u'\u0654'
        * What is the hamza in الأخر in 1:126? Is it أ or alef + hamza above?

    In [1]: u'\u0621'
    Out[1]: 'ء'

    In [2]: '\u0654'
    Out[2]: 'ٔ'
"""

def get_patterns():
    patterns = []
    for x in small_letters:
        for y in arabic.shortharakat:
            patterns.append(x + y)

    return patterns + list(small_letters)

patterns_list = get_patterns()

remove_no_tashkeel_after = [
        small_high_meem, # Remove
        small_low_meem, # Remove
        small_high_seen, # Remove
        small_low_seen, # Remove
        small_alef, # Remove
        small_high_noon, # Remove
        mad_lazim_mark, # Remove
        tatweel, # Remove
        empty_centre_high_stop, # Remove
        small_high_rounded_zero, # Remove
        empty_center_low_stop, # Remove
        small_high_upright_rectangular_zero, # Remove
        rounded_high_stop_with_filled_centre # Remove
]

def _separator_at_mark(match):
    # Keep a word boundary when a mark has spaces beside it, except at an edge.
    if match.start() == 0 or match.end() == len(match.string):
        return ''
    if match.string[match.start() - 1].isspace() or match.string[match.end()].isspace():
        return ''
    return ' ' if ' ' in match.group() else ''


def recitation_symbols_filter(string, symbols=recitationSymbols):
    '''Filter selected Uthmani recitation signs while retaining letters and tashkeel.'''
    error.is_string(string, 'You must pass an string')
    symbols = tuple(symbols)
    if tatweel in symbols and hamza_above in symbols:
        string = lam_hamza_alef.sub(r'\1ء', string)

    marks = ''.join(mark for mark in pause_and_sajdah_marks if mark in symbols)
    if marks:
        string = re.sub(' *(?:[' + marks + '] *)+', _separator_at_mark, string)

    for symbol in symbols:
        if symbol == alef_wasl_with_saad_above:
            string = string.replace(alef_wasl_with_saad_above, arabic.alef)
        elif symbol in small_letters:
            string = re.sub(symbol + '[' + ''.join(arabic.shortharakat) + ']?', '', string)
        elif symbol in remove_no_tashkeel_after:
            if symbol == small_high_seen and string.endswith(symbol):
                # Tanzil separates a verse-final saktah from the last word with a space.
                string = string.rstrip(' ' + symbol)
            string = string.replace(symbol, '')

    return string

'''
for x in recitationSymbols :
    print("> " + x + '\n')
'''
