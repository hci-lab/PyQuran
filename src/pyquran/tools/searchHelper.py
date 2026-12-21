"""The searchHelper module contains helper functions for searching.
"""

from .arabic import *
from functools import lru_cache
import re
from pyarabic.araby import strip_tashkeel, strip_tatweel
from . import quran


def count_spaces_before_index(string, index):
    """Count the spaces before a character in a string.

    Args:
        param1 (str): The string.
        param2 (int): The index of the character in the string.
    Returns:
         int: The number of spaces before string[index].

    """
    count = 0
    for i in range(index):
        if string[i] == ' ':
            count += 1

    return count


def get_string_taskeel(string):
    """Get a list of tashkeel without letters.

    Args:
        param1 (str): The string.
        param2 (int): The index of the character in the string.
    Returns:
        list[char]: A list of diacritics found in `string`.

    """
    x = ''
    for char in string:
        if char in tashkeel or char == ' ':
            x += char
    return x



def hellper_get_sequance_positions(verse,sequance):
    '''
        this function takes verse and sequence and returns 
        the position of match word,
        and if sequence exists in verse more that one, it 
        return list of first matched the word. 
    '''
    verse = strip_tashkeel(verse)
    sequance = strip_tashkeel(sequance)
    sequance = sequance.split()
    verse = verse.split()
    positions = []
    for n,v in enumerate(verse):
        if v not in sequance:
            continue
        for en,se in enumerate(sequance):
            if n >= len(verse) or se != verse[n]:
                break
            if en == len(sequance)-1:
                positions.append(n)
            n+=1
    return positions



@lru_cache(maxsize=128)
def _bounded_word_query(query, suffix_length):
    """Let the regex backtrack until it leaves the entire verse suffix unconsumed."""
    # Global inline flags must precede a noncapturing group. The compiled query
    # already carries those flags, so skip any leading flag declarations and comments.
    prefix = re.match(r'(?:\(\?[aiLmsux]+\)|\(\?#(?:\\.|[^)\\])*\))*', query.pattern)
    body = query.pattern[prefix.end():]
    if query.flags & re.VERBOSE:
        body += '\n'  # Terminate a trailing regex comment before closing the group.
    suffix_guard = r'(?=(?s:.{%d}))' % suffix_length
    return re.compile(f'(?:{body})' + suffix_guard, query.flags)


def _phrase_source_spans(verse):
    """Map each searchable character to its original word or whitespace character."""
    spans = []
    for part in re.finditer(r'\S+|\s', verse):
        spans.extend([part.span()] * len(strip_tashkeel(part.group())))
    return spans


def hellper_search_function(verse,sequance,verseNum,chapterNum,mode3):
    location = (verseNum, chapterNum) if chapterNum else ()
    if not sequance:
        return []

    if len(sequance.split()) == 1:
        query = re.compile(sequance)
        text = strip_tashkeel(verse) if mode3 else verse
        removed_marks = 0
        match = None
        results = []
        for position, word in enumerate(re.finditer(r'\S+', verse), start=1):
            token = word.group()
            start = word.start() - removed_marks
            if mode3:
                removed_marks += len(token) - len(strip_tashkeel(token))
            end = word.end() - removed_marks

            # Search the whole verse so assertions can inspect either side of the word.
            if match is None or match.start() < start:
                match = query.search(text, start)
                if match is None:
                    break
            if match.start() > end:
                continue
            if match.end() > end:
                bounded = _bounded_word_query(query, len(text) - end)
                if not any(bounded.match(text, offset) for offset in range(match.start(), end + 1)):
                    continue
            results.append((token, position) + location)
        return results

    original_verse = verse
    if mode3:
        verse = strip_tashkeel(verse)
    tashkeel_ = "|".join([fatha,fathatan,damma,dammatan
                          ,kasra,kasratan,shadda,sukun])
    pattern = r"((\w|["+tashkeel_+"]*)*"+str(sequance)+r"(\w|["+tashkeel_+"]*)*)"
    
    # Phrase matches have position zero. In mode 3, return the original spelling.
    results = []
    source_spans = None
    for match in re.finditer(pattern, verse):
        phrase = match.group()
        if mode3:
            if not phrase:
                continue  # A zero-width match has no source words to return.
            if source_spans is None:
                source_spans = _phrase_source_spans(original_verse)
            start = source_spans[match.start()][0]
            end = source_spans[match.end() - 1][1]
            phrase = original_verse[start:end]
        results.append((phrase, 0) + location)
    return results


def hellper_pre_search_sequance(sequance,verse=None,chapterNum=0,
                                verseNum=0,with_tashkeel=False,mode3=False):
    """
        Search for a sequence in a verse, a chapter, or the Quran.
        Return the matched sequence and its position if the sequence is a token
        or sub-token. For a sentence, return the matched sequence and position 0.

        Cases:
          * If a verse is supplied as a string, search that verse.
          * If no chapterNum, verseNum, or verse is supplied, search the entire Quran.

          * If chapterNum is supplied without a verse number or a verse,
            search that chapter.

          * If chapterNum and verseNum are supplied without a verse, search
            the specified verse.

          * If only verseNum is supplied, search that verse in every chapter
            that contains it.
          
        Args:
            verse (str): The verse to search.
            sequances (str): The sequence to match.
            chapterNum (int): The chapter number.
            verseNum (int): The verse number.
            with_tashkeel (int): Whether to search with tashkeel.
            mode3 (bool): If true, use mode 3 for the search.
            
        Returns:
            A list of tuples: (matched_sequance,
                               his_position,
                               verse number,
                               chapter number).

            Note: The position is 0 if matched_sequance is part of a sentence.
                  For a token or sub-token, it is the position number.
    """
    if verseNum<0 or chapterNum <0 :
        return []
    # Remove extra spaces.
    sequance = re.sub(r" +"," ",sequance)
    sequance = sequance.strip()
    
    # Strip tashkeel if the with_tashkeel flag is false.
    if not with_tashkeel:
        sequance = strip_tashkeel(sequance)
    
    if verse is not None:
        return hellper_search_function(verse,sequance,verseNum,chapterNum,mode3)

    chapters = [chapterNum] if chapterNum else range(1, swar_num + 1)
    matches = []
    for chapter in chapters:
        verses = quran.get_sura(chapter, with_tashkeel)
        if verseNum:
            verses = verses[verseNum - 1:verseNum]
        for number, text in enumerate(verses, start=verseNum or 1):
            matches.extend(hellper_search_function(text, sequance, number, chapter, mode3))
    return matches
    

def hellper_frequency_of_chars_in_verse(verse,charaters):
    """
        Count the occurrences of characters in a verse.
            
        Args:
            verse (str): The verse in which to count characters. The default is None.
            chracter (list): The list of characters to count.
    
        Returns:
            {dic}: A dictionary whose keys are characters and whose values
                   are their counts.
    """
    # Dictionary of frequencies.
    frequency = dict()
    # Count the frequency of each character.
    for char in charaters:
        frequency[char] = verse.count(char)
    return frequency
    




def hamming_distance(s1, s2):
    '''
        Get the number of characters that differ between s1 and s2.
    '''
    return sum(el1 != el2 for el1, el2 in zip(s1, s2))


def get_word_num(char_num,sentece):
    '''
       Given the position of a letter, return the position of the word
       containing it.
    '''
    lis = [len(i) for i in sentece.split()]
    coun = 0
    for i,l in enumerate(lis):
        coun +=l
        if char_num <= coun:
            return i

def hellper_search_with_pattern(pattern,sentence_pattern,sentence,ratio=1):
    '''
       Given a pattern of zeros and ones, return matching words from the
       sentence pattern using the ratio as the threshold.
       
       Args:
           pattern (str): The pattern of zeros and ones to search for.
           sentence_pattern (str): The sentence's pattern of zeros and ones in which to search.
           sentence (str): The sentence as text.
           ratio (float): The similarity threshold. A value of 1 requires an exact
                          match. Other values determine the required similarity.
                          
       Returns:
           [[list]]: A list of lists containing matched words or sentences.
                     If no matches are found, return an empty list.
    '''
    sentence_pattern_sequance = sentence_pattern.replace(" ","")
    pattern_len = len(pattern)
    if pattern_len >len(sentence):
        return  []
    lis = []
    s=0
    e=pattern_len
    i=0
    while i <= len(sentence_pattern_sequance)-pattern_len: 
        sen = sentence_pattern_sequance[s:e]
        dif = hamming_distance(sen,pattern)/pattern_len
        if 1-dif >= ratio:
            matched =sentence.split()[get_word_num(s+1,sentence_pattern):get_word_num(e,sentence_pattern)+1]
            matched = " ".join(matched)
            if matched not in lis:
                lis.append(matched)
        s +=1
        e +=1
        i+=1
    return lis
