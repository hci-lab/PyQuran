# Documentation

* [Features](#features)
* [Important information](#important-information)
* [Usage](#usage)
* [Functions](#functions)
    * [Access functions](#access-functions)
        * [get_sura](#get_sura)
        * [get_verse](#get_verse)
        * [get_token](#get_token)
        * [get_sura_number](#get_sura_number)
        * [get_sura_name](#get_sura_name)
        * [get_verse_count](#get_verse_count)
    * [Manipulation functions](#manipulation-functions)
        * [separate_token_with_diacritics](#separate_token_with_diacritics)
        * [get_tashkeel_binary](#get_tashkeel_binary)
        * [unpack_alef_mad](#unpack_alef_mad)
        * [shape](#shape)
        * [check_system](#check_system)
        * [check_all_alphabet](#check_all_alphabet)
        * [buckwalter_transliteration](#buckwalter_transliteration)
        * [extract_tashkeel](#extract_tashkeel)
    * [Analysis functions](#analysis-functions)
        * [count_rasm](#count_rasm)
        * [count_token](#count_token)
        * [frequency_of_character](#frequency_of_character) 
        * [generate_frequency_dictionary](#generate_frequency_dictionary)
        * [sort_dictionary_by_similarity](#sort_dictionary_by_similarity)
        * [check_sura_with_frequency](#check_sura_with_frequency)
        * [generate_latex_table](#generate_latex_table)
    * [Search functions](#search-functions)
        * [search_sequence](#search_sequence)
        * [search_string_with_tashkeel](#search_string_with_tashkeel)
        * [search_with_pattern](#search_with_pattern)



# Features

* Access the Holy Quran:
    - Get a **chapter** with or without diacritics.
    - Get a **verse** with or without diacritics.
    - Get a **token** (word).
    - Get a **chapter name** and **chapter number**.
    - Get the **verse count**.
* Manipulate the text of the Holy Quran:
    - Separate the text into **letters** with or without diacritics.
    - Apply your **system** to the Quran.
    - Get a **binary representation** of the Holy Quran as 0s and 1s.
    - Extract **tashkeel** from a sentence.
    - Apply linguistic rules such as the following:
        - Convert alef-mad **"آ"** to "أَأْ".
    - Convert **Arabic text in Unicode** to **Buckwalter encoding** and vice versa.
    - Convert the Quran to **Buckwalter representation** and vice versa.
* Analyze the Holy Quran:
    - Get a **frequency matrix** of letters based on the selected _alphabet system_.
    - Get a **frequency dictionary** of tokens.
    - Sort a **frequency dictionary** using a similarity threshold.
* Search the Holy Quran using:
    - **Text** with a variety of options.
    - A **pattern of diacritics**.
    - A **binary pattern** with a threshold.





# Important information

* Numbering for verses, chapters, and tokens starts at **1** rather than **0**.

#### AlphaSystem
An AlphaSystem is a collection of letters you can apply to the Quran to treat multiple characters as one. For example:
```python
system = [['أ','آ','إ'],['ت','ب']]
```
Here, **['أ','آ','إ']** counts as one character and **['ت','ب']** counts as another. Each **remaining character** counts separately. This system applies to all **PyQuran** functions for counting, searching, filtering, and so on.

The library's default system treats each character separately. Import **systems** to use the **predefined** groups when defining your own system.

* Predefined groups:
    * withoutDotSystem (treats all characters with dots as one)
    * hamazatSystem (treats all characters with hamza as one)

```python
from pyquran import systems
system = [['ت','ب'], systems.hamazatSystem]
```



# Usage

```python
   import PyQuran as pq
```



# Functions


## Access functions:

#### get_sura
**get_sura(chapter_num,with_tashkeil)**
- Takes **chapter_num**, the surah number, and returns a **list of verses in the chapter**. The optional **with_tashkeil** argument includes diacritics when **True** and omits them when **False** (the default).

```python
  sura = pq.get_sura(108,True)
  print(sura)

  >>> ['إِنَّا أَعْطَيْنَكَ الْكَوْثَرَ', 'فَصَلِّ لِرَبِّكَ وَانْحَرْ', 'إِنَّ شَانِئَكَ هُوَ الْأَبْتَرُ']
```

#### get_verse
**get_verse(chapter_num,verse_num,with_tashkeel)** 
- Takes **chapter_num** and **verse_num** and returns the **verse content**. The optional **with_tashkeil** argument includes diacritics when **True** and omits them when **False** (the default).

```python
  ayahText=pq.get_verse(110,1,True)
  print(ayahText)

  >>> إِذَا جَاءَ نَصْرُ اللَّهِ وَالْفَتْحُ
```

#### get_token
**get_token(token_num , verse_num , chapter_num , with_tashkeel)** 
- Takes **token_num** (the token’s position), **verse_num**, and **chapter_num** and returns the **token**. The optional **with_tashkeil** argument includes diacritics when **True** and omits them when **False** (the default).


```python
  tokenText = pq.get_token(4,1,114,True)
  print(tokenText)

  >>> النَّاسِ
```

#### get_sura_number
**get_sura_number(chapter_name)**
- Takes a chapter name and returns its number.

```python
  suraNumber = pq.get_sura_number('الملك')
  print(suraNumber)

  >>> 67
```

#### get_sura_name
**get_sura_name(chapter_num)** 
- Takes a chapter number and returns its name.

```python
  suraName = pq.get_sura_name(67)
  print(suraName)

  >>> الملك
```

#### get_verse_count
**get_verse_count(chapter)**
- Takes a **chapter** and returns its number of verses.

```python
  numberOfAyat = pd.get_verse_count(pq.get_sura(110,True))
  print(numberOfAyat)

  >>> 3
```


## Manipulation functions:

#### separate_token_with_diacritics

**separate_token_with_diacritics(sentence)**
- Splits **sentence** into characters, each with its diacritics.

```python
  wordSeparated = pq.separate_token_with_dicrites('إِنَّا أَعْطَيْنَكَ الْكَوْثَرَ')
  print(wordSeparated)

  >>> ['إِ', 'نَّ', 'ا', ' ', 'أَ', 'عْ', 'طَ', 'يْ', 'نَ', 'كَ', ' ', 'ا', 'لْ', 'كَ', 'وْ', 'ثَ', 'رَ']
```

#### get_tashkeel_binary
**get_tashkeel_binary(verse)**
- Takes verse text or chapters with diacritics and returns a tuple containing the mapping of **characters with diacritics** to **0s and 1s** and a list of the diacritics. A **harakah** is represented by **1** and a **sukun** by **0**.

```python
  pattern = pq.get_tashkeel_binary('إِنَّا أَعْطَيْنَكَ الْكَوْثَرَ')
  print(pattern)

  >>> ('1010 101011 001011', ['ِ', 'ْ', 'َ', '', '', 'َ', 'ْ', 'َ', 'ْ', 'َ', 'َ', '', '', 'ْ', 'َ', 'ْ', 'َ', 'َ'])

```

#### unpack_alef_mad
**unpack_alef_mad(ayahWithAlefMad)**
- Takes **ayahWithAlefMad** (a sentence containing Alef-Mad) and returns the sentence with **Alef-mad** replaced by **Alef-hamza-above + fatha** and **alef-hamza-above + sukun**.

```python
  unpackAlefMad = pq.unpack_alef_mad('آ')
  print(unpackAlefMad)

  >>> 'أْأَ'
```

#### shape
**shape(system)**
- Takes **system**, a new system for the alphabet. The system is **a list of lists**, with each **inner list** treated as one character. The returned dictionary assigns the same value to the letters in each set and distinct values to the remaining letters. See [here](#important-information) for more details.

```python
  newSystem = [[pq.beh, pq.teh], [pq.jeem, pq.hah, pq.khah]]
  updatedSystem = pq.shape(newSystem)
  print(updatedSystem)

  >>> {'ب': 0, 'ت': 0, 'ث': 0, 'ج': 1, 'ح': 1, 'خ': 1, 'ء': 2, 'آ': 3, 'أ': 4, 'ؤ': 5, 'إ': 6, 'ئ': 7, 'ا': 8, 'ة': 9, 'د': 10, 'ذ': 11, 'ر': 12, 'ز': 13, 'س': 14, 'ش': 15, 'ص': 16, 'ض': 17, 'ط': 18, 'ظ': 19, 'ع': 20, 'غ': 21, 'ف': 22, 'ق': 23, 'ك': 24, 'ل': 25, 'م': 26, 'ن': 27, 'ه': 28, 'و': 29, 'ى': 30, 'ي': 31, ' ': 70}
```


#### check_all_alphabet
**check_all_alphabet(system)**
- Takes **system** and returns the characters from the default alphabet that **system** does not include.

```python
  system = [[pq.beh, pq.teh], [pq.jeem, pq.hah, pq.khah]]
  rest = pq.check_all_alphabet(system)
  print(rest)

  >>> ['ء', 'آ', 'أ', 'ؤ', 'إ', 'ئ', 'ا', 'ة', 'ث', 'د', 'ذ', 'ر', 'ز', 'س', 'ش', 'ص', 'ض', 'ط', 'ظ', 'ع', 'غ', 'ف', 'ق', 'ك', 'ل', 'م', 'ن', 'ه', 'و', 'ى', 'ي']
```


#### check_system
**def check_system(system, indx=None)**
- Takes **system** and returns the main system after applying the new system. Supply the optional **index** to return a specific collection from the main system.

```python
  # without index
  system = [[pq.beh, pq.teh], [pq.jeem, pq.hah, pq.khah]]
  rest = pq.check_system(system)
  print(rest)

  >>> [['ب', 'ت'], ['ج', 'ح', 'خ'], ['ء'], ['آ'], ['أ'], ['ؤ'], ['إ'], ['ئ'], ['ا'], ['ة'], ['ث'], ['د'], ['ذ'], ['ر'], ['ز'], ['س'], ['ش'], ['ص'], ['ض'], ['ط'], ['ظ'], ['ع'], ['غ'], ['ف'], ['ق'], ['ك'], ['ل'], ['م'], ['ن'], ['ه'], ['و'], ['ى'], ['ي']]

  
  # with index
  system = [[pq.beh, pq.teh], [pq.jeem, pq.hah, pq.khah]]
  rest = pq.check_system(system,index=1)
  print(rest)
  
  >>> ['ج', 'ح', 'خ']
 ```


#### buckwalter_transliteration
**buckwalter_transliteration(sentence, reverse)**
- Takes a **sentence** and an optional **reverse** argument. If **True**, it converts the **sentence** from Arabic to Buckwalter. If **False** (the default), it converts the **sentence** from Buckwalter to Arabic.

##### Note: The encoding **with diacritics** differs from the encoding **without diacritics**.

```python
  buckwalterEncode = pq.buckwalter_transliteration('إِنَّا أَعْطَيْنَكَ الْكَوْثَرَ')
  print(buckwalterEncode)

  >>> <in~aA >aEoTayonaka Alokawovara
```


#### extract_tashkeel
**extract_tashkeel(sentence)**
- Takes a **sentence** and returns only its tashkeel, without the characters.
**Coming soon =D … (Taha Magedy’s note)**




## Analysis functions:

#### count_rasm

`count_rasm(text, system=None)` returns a matrix with one row per verse and
one column per letter group. By default, each letter has its own column.

```python
verses = pq.quran.get_sura(108)
counts = pq.count_rasm(verses)
kaf_column = pq.check_system([]).index(["ك"])
print(counts[:, kaf_column].tolist())  # [2, 1, 1]
```

#### count_token
**count_token(text)** 
- Takes **text** (a chapter or verse) and returns the number of tokens.
###### ***Note***: The harf ('و') is not counted as a separate token.

```python
  numberOfToken=pq.count_token(tools.get_sura(110))
  print(numberOfToken)

  >>> 19
```


#### frequency_of_character 
**frequency_of_character(characters,verse=None,chapterNum=0,verseNum=0,with_tashkeel=False)**
- Takes the **characters** to count in verses, a chapter, or the entire Quran. The returned dictionary maps each character to its number of occurrences.
- Optional arguments:
    - **verse** (str): If supplied, count only in this string.
    - **chapterNum** (int): If supplied alone, count only in this chapter.
    - **verseNum** (int):
        - If supplied alone, count in verse **verseNum** of **every chapter**.
        - If supplied with **chapterNum**, count in verse **verseNum** of chapter **chapterNum**.
    - **with_tashkeel** (bool):
        - If **True**, count in the Quran **with** tashkeel.
        - If **False**, count in the Quran **without** tashkeel.
- Note: If you omit all **optional arguments**, the count covers the entire **Quran**.

```python
  frequencyOfChar =tools.frequency_of_character(['أ','ب'],'قل أعوذ برب الناس',114,1)
  print(frequencyOfChar)

  >>> {أ:1,ب:2}
```


#### generate_frequency_dictionary
**generate_frequency_dictionary(suraNumber=None)** 
- Takes an optional **suraNumber**, the chapter number, and returns a dictionary with each **word** as a key and its **frequency** as the value. If you omit **suraNumber**, the count covers the **entire Quran**.

```python
  dictionaryFrequency = pq.generate_frequency_dictionary(114)
  print(dictionaryFrequency)

  >>> {'الناس': 4, 'من': 2, 'قل': 1, 'أعوذ': 1, 'برب': 1, 'ملك': 1, 'إله': 1, 'شر': 1, 'الوسواس': 1, 'الخناس': 1, 'الذى': 1, 'يوسوس': 1, 'فى': 1, 'صدور': 1, 'الجنة': 1, 'والناس': 1}
```


#### sort_dictionary_by_similarity
**sort_dictionary_by_similarity(frequency_dictionary,threshold=0.8)**
- Takes the frequency dictionary generated by [generate_frequency_dictionary](#generate_frequency_dictionary). It **groups words by similarity**, sorts the words in each group by frequency (most common first), and sorts the groups in descending order. The optional **threshold** specifies **the degree of similarity**.
 
```python
  sortedDictionary = pq.sort_dictionary_by_similarity(dictionaryFrequency)
  print(sortedDictionary)

  >>> {'الناس': 4, 'الخناس': 1, 'والناس': 1, 'من': 2, 'قل': 1, 'أعوذ': 1, 'برب': 1, 'ملك': 1, 'إله': 1, 'شر': 1, 'الوسواس': 1, 'الذى': 1, 'يوسوس': 1, 'فى': 1, 'صدور': 1, 'الجنة': 1}
```

#### check_sura_with_frequency
**check_sura_with_frequency(sura_num,freq_dec)**
Returns `True` when the dictionary contains exactly the words returned by
`generate_frequency_dictionary(sura_num)` with their correct counts.

```python
  dictionaryFrequency = pq.generate_frequency_dictionary(111)
  matched = pq.check_sura_with_frequency(110,dictionaryFrequency)
  print(matched)

  >>> False
```

#### generate_latex_table
**generate_latex_table(dictionary,filename,location=".")**
- Generates LaTeX code for a frequency table. It takes a frequency **dictionary**, a **filename**, and a **location** where the file will be saved. The default location is the current directory ('.'). It returns **True** if the table was generated successfully and **False** if something went wrong.

```python
  latexTable = pq.generate_latex_table(dictionaryFrequency,'any_file_name')
  print(latexTable)

  >>> True
```

 
## Search functions

#### search_sequence
**search_sequence(sequancesList,verse=None,chapterNum=0,verseNum=0,mode=3)**
- Takes a list of sequences and returns the matches found in a verse, a chapter, or the entire Quran.
    - For each match, it returns:
         - The matched sequence.
         - The number of the chapter in which it occurs.
         - The token number for a word, or 0 for a sentence.
        
    - Note:
         - If verse != None, search that verse.
         - If verse is omitted and chapterNum and verseNum are supplied, search the specified verse.
         - If verse and verseNum are omitted and chapterNum is supplied, search that chapter.
         - If verse, chapterNum, and verseNum are all omitted, search the entire Quran.
        
    - Search modes:
        1. Search for a sequence with tashkeel and return the match with tashkeel.
        2. Search for a sequence without tashkeel and return the match without tashkeel.
        3. Search for a sequence without tashkeel and return the match with tashkeel.
            
        
    - Optional arguments:
        - **verse** (str): If supplied, search only this string.
        - **chapterNum** (int): If supplied alone, search only this chapter.
        - **verseNum** (int):
            - If supplied alone, search verse **verseNum** in **every chapter**.
            - If supplied with **chapterNum**, search verse **verseNum** in chapter **chapterNum**.
        - **with_tashkeel** (bool):
            - If **True**, search the Quran **with** tashkeel.
            - If **False**, search the Quran **without** tashkeel.
            - mode (int): The search mode. Defaults to 3.
            
    - Note: If you omit all **optional arguments**, the search covers the entire **Quran**.
    - Returns a dict() in which each key is a sequence and its value is a list of matched sequences and their positions.

```python
  matchedKeyword = pq.search_sequence(['قل أعوذ برب'])
  print(matchedKeyword)

  >>> {'قل أعوذ برب': [('قُلْ أَعُوذُ بِرَبِّ', 0, 1, 113), ('قُلْ أَعُوذُ بِرَبِّ', 0, 1, 114)]}

```

#### search_string_with_tashkeel
**search_string_with_tashkeel(sentence,tashkeel_pattern)**
- Takes a **sentence** and a **tashkeel_pattern** (composed of 0s and 1s) and returns the positions that match the diacritic pattern. The start index is **inclusive** and the end index is **exclusive**. It returns an empty list if there are no matches.

```python

  sentence = 'صِفْ ذَاْ ثَنَاْ كَمْ جَاْدَ شَخْصٌ'
  tashkeel_pattern = ar.fatha + ar.sukun
  results = pq.search_string_with_tashkeel(sentence,tashkeel_pattern)
  print(results)

  >>> [(3, 5), (7, 9), (10, 12), (13, 15), (17, 19)]
```


#### search_with_pattern 
**search_with_pattern(pattern,sentence=None,verseNum=None,chapterNum=None,threshold=1)**
- Searches the sentence’s pattern of 0s and 1s using the given threshold and returns the words covered by each match. It takes the **pattern** to look for, the optional **sentence** to search, and the optional **chapterNum** and **verseNum**. It returns a list of matching words and sentences.

    - Cases:
        1. If you supply sentence, either alone or with other arguments,
           the function searches only that sentence.
        2. If you omit sentence and supply verseNum and chapterNum,
           the function searches only verse verseNum in chapter chapterNum.
        3. If you omit sentence and verseNum and supply only chapterNum,
           the function searches only that chapter.
    
      * Note: Search time depends on the threshold and the size of the chapter. Searching the entire Quran is unsupported because it takes more than 11 minutes.

```python

  result = pq.search_with_pattern(pattern="01111",chapterNum=1,threshold=0.9)
  print(result)
  
  >>>['الرَّحِيمِ مَلِكِ', 'نَعْبُدُ وَإِيَّاكَ', 'الْمُسْتَقِيمَ صِرَطَ']
```

