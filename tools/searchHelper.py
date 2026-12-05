"""searchHelper: contains helper functions for searching.
"""

from arabic import *
from functools import lru_cache
import re
from pyarabic.araby import strip_tashkeel, strip_tatweel
import quran


def count_spaces_before_index(string, index):
    """counts spaces before a char in string.

    Args: 
        param1 (str): string
        param2 (int): char index inside string
    Returns:
         int: number of spaces before string[index]

    """
    count = 0
    for i in range(index):
        if string[i] == ' ':
            count += 1

    return count


def get_string_taskeel(string):
    """get list of tashkeel without letters

    Args: 
        param1 (str): string
        param2 (int): char index inside string
    Returns:
        list[char]: a list of diacritics found in `straing`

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
            if se != verse[n]:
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
    pattern = r"((\w|["+tashkeel_+"]*)*"+str(sequance)+"(\w|["+tashkeel_+"]*)*)"
    
    # Phrase matches have position zero. In mode 3 return the original spelling.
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
        search about sequance in verse or chapter or Quran 
        and return matched seqance and his position if sequance
        was token or sub-token ,and 0 if sequance was sentence.
        
        -cases:
          * if found verse as string it will search in verse that entered
          * if no chapterNum and no verseNum and  no verse it will search
            in All Quran.

          * if no verseNumber and no verse and found chapterNum it will
            search in chapter.

          * if found chapterNum and verseNum and no verse it will search
            in verse.
          
        Args:
            verse (str): it's a verse where function search
            sequances (str): a sequance that you want to match it
            chapterNum (int) : number of chapter 
            verseNum (int) : number of verse
            with_tashkeel (int) : to check if search with taskeel or not
            mode3 (bool) : if true it will us mode 3 to search
            
        Returns:
            list of tuble :  (matched_sequance ,
                              his_position ,
                              verse number ,
                              chapter number )

            Note: position will 0 if matched_sequance was part of sentence,
                  and will number if  matched_sequance was token or sub-token
    """
    if verseNum<0 or chapterNum <0 :
        return []
    #remove extra spaces
    sequance = re.sub(r" +"," ",sequance)
    sequance = sequance.strip()
    
    #strip tashkeel if with_tashkeel flage is false
    if not with_tashkeel:
        sequance = strip_tashkeel(sequance)
    
    #search in verse that enterd 
    if verse != None:
        return hellper_search_function(verse,sequance,verseNum,chapterNum,mode3)
    else:
        #chech if specific chapter  
        if chapterNum!=0:
            #check if specific verse
            if verseNum!=0:
                verse = quran.get_verse(chapterNum,verseNum,with_tashkeel)
                return hellper_search_function(verse,sequance,
                                               verseNum,
                                               chapterNum,
                                               mode3)
            else:
                #search in Chapter
                verses = quran.get_sura(chapterNum,with_tashkeel)
                return sum([hellper_search_function(v,sequance,
                                                    num+1,chapterNum,
                                                    mode3) 
                            for num,v in enumerate(verses)], [])
        else:
            #search in all Quran
            final_list = []
            for i in range(swar_num):
                verses = quran.get_sura(i+1,with_tashkeel)
                final_list += sum([hellper_search_function(v,sequance,
                                                           num+1,i+1,
                                                           mode3) 
                                   for num,v in enumerate(verses)], [])
            return final_list
    

def hellper_frequency_of_chars_in_verse(verse,charaters):
    """
        this function count number of characters occurrence in verse
            
        Args:
            verse (str): this verse that you need to 
                         count it and default is None.
            chracter (list) : list of characters that you want to count them 
    
        Returns:
            {dic} : a dictionary and keys is a characters and value is count of 
                    every chracter.
    """
    #dectionary that have frequency 
    frequency = dict()
    #count frequency of chars
    for char in charaters:
        frequency[char] = verse.count(char)
    return frequency
    




def hamming_distance(s1, s2):
    '''
        get number of different character in s1 and s2
    '''
    return sum(el1 != el2 for el1, el2 in zip(s1, s2))


def get_word_num(char_num,sentece):
    '''
       take's the position of letter and return the position 
       of word that has this letter
    '''
    lis = [len(i) for i in sentece.split()]
    coun = 0
    for i,l in enumerate(lis):
        coun +=l
        if char_num <= coun:
            return i

def hellper_search_with_pattern(pattern,sentence_pattern,sentence,ratio=1):
    '''
       this function takes 0's,1's pattern and retuen matched words 
       from sentence pattern dependent on the ratio to adopt threshold.
       
       Args:
           pattern (str): 0's,1's pattern that you need to search.
           sentence_pattern (str): 0's,1's pattern of sentence to search inside it.
           sentence (str): the real sentence in text format.
           ratio (float): threshold of similarity , if 1 it will get the similar exactly,
                          and if not ,it will get dependant on ratio number.
                          
       Return:
           [[list]] : it will return list of listes that have matched word, or 
                      matched senteces and return empty list if not found.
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
