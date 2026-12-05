### count_rasm


```python
count_rasm(text, system=None)
```


Count the occurrences of each letter (as defined by `system`) in a sura.


__Args__

 
- __text__: [str], a list of strings, with each inner list representing an ayah.
 
- __system__: Optional, [[char]]. See [Alphabetical Systems](#alphabetical-systems).
If you omit `system`, the function uses the normal alphabet.


__Returns__

(N * P) ndarray (Matrix A): N is the number of verses, and P is the alphabet (as defined in `system`).

`A[i][j]` is the number of occurrences of letter `j` in verse `i`.


__Example__

```python
newSystem = [[q.beh, q.teh, q.theh], [q.jeem, q.hah, q.khah]]
q.count_rasm(q.quran.get_sura(110), newSystem)

>>>[[1 2 1 0 0 0 1 0 4 0 0 1 1 0 0 0 1 0 0 0 0 0 1 0 0 3 0 1 1 1 0 0]
[1 2 0 0 2 0 0 0 5 0 2 0 1 0 1 0 0 0 0 0 0 0 2 0 0 4 0 3 1 3 1 3]
[6 2 0 0 0 0 1 0 4 0 1 0 2 0 2 0 0 0 0 0 0 1 2 0 2 0 1 2 2 2 0 0]]
```

----

### search_string_with_tashkeel


```python
search_string_with_tashkeel(string, key)
```



  
__Args__

  
- __string__: str, the sentence in which to search for the key.
  
- __key__: str, the tashkeel pattern.


  
__Assumption__

 Searches for tashkeel explicitly included in the string.

  
__Returns__

  
- __If matches are found__: A list of pairs (x, y), where x and y are the start and end indices of each match.
  
- __If no matches are found__: []

  
__Example__

```python
string = 'صِفْ ذَاْ ثَنَاْ كَمْ جَاْدَ شَخْصٌ'
q.search_string_with_tashkeel(string, 'َْ')

>>> [(3, 5), (7, 9), (10, 12), (13, 15), (17, 19)]
```


----

### frequency_of_character


```python
frequency_of_character(characters, verse=None, chapterNum=0, verseNum=0, with_tashkeel=False)
```


Count the number of characters in a specific verse, a sura, or the entire Quran.


__Note__

 If you omit both verse and chapterNum, the function counts characters in the entire Quran.


__Args__

  
- __verse__: str, the verse in which to count characters. Defaults to None.
- __chapterNum__: int, the number of the sura in which to count characters. Defaults to 0.
  
- __verseNum__: int, the verse number in the sura.
  
- __characters__: [], the list of characters to count.
  
- __with_tashkeel__: Bool, whether to search with tashkeel.


__Returns__

 {dict}: {str: int}, a dictionary whose keys are characters and whose values are their counts.


__Example__

```python
q.frequency_of_character(['أ',"ب","تُ"],verseNum=2,with_tashkeel=False)
# Count characters in verse **2** of every sura.
>>> {'أ': 101, 'ب': 133, 'تُ': 0}

q.frequency_of_character(['أ',"ب","تُ"],chapterNum=1,verseNum=2,with_tashkeel=False)
# Count characters in verse **2** of chapter **1**.
>>> {'أ': 0, 'ب': 1, 'تُ': 0}

q.frequency_of_character(['أ',"ب","تُ"],chapterNum=1,verseNum=2,with_tashkeel=False)
# Count characters in **the entire Quran**.
>>> {'أ': 8900, 'ب': 11491, 'تُ': 2149}

```

----

### frequency_sura_level


```python
frequency_sura_level(suraNumber)
```


Compute the frequency dictionary for a sura.


__Args__

 
- __suraNumber__: 1 <= Int <= 114.

 
__Returns__
 
- __[aya_frequency_dictionary]__: Each key in `aya_frequency_dictionary` is a
unique word in the aya, and its value is the word's frequency.
The list contains one frequency dictionary for each verse of the sura.



__Note__

* A frequency dictionary is a Python dict containing word frequencies
  for an aya.
* Each key is a word (str), and its value is the word's frequency (int).


__Example__


```python
q.frequency_sura_level(suraNumber=1)

>>> [{بسم': 1, 'الله': 1, 'الرحمن': 1, 'الرحيم': 1'},
{الحمد': 1, 'لله': 1, 'رب': 1, 'العلمين': 1'},
{الرحمن': 1, 'الرحيم': 1'},
{ملك': 1, 'يوم': 1, 'الدين': 1'},
{إياك': 1, 'نعبد': 1, 'وإياك': 1, 'نستعين': 1'},
{اهدنا': 1, 'الصرط': 1, 'المستقيم': 1'},
{عليهم': 2',
 صرط': 1',
 الذين': 1',
 أنعمت': 1',
 غير': 1',
 المغضوب': 1',
 ولا': 1',
 الضالين': 1'}]
```

----

### frequency_quran_level


```python
frequency_quran_level()
```


Compute word frequencies for the Quran.


__Returns__

 
- __[sura_level_frequency_dict]__: See the output of frequency_sura_level.




----

### sort_dictionary_by_similarity


```python
sort_dictionary_by_similarity(frequency_dictionary, threshold=0.8)
```


Group words by similarity. Sort the words in each group from most to least
frequent, and sort the groups in descending order as well.


__Args__

 
- __frequency_dictionary__: dict, frequency dictionary to be sorted.

__Returns__

dict: A sorted dictionary of the form {str: int}.


__Example__

```python
frequency_dic = q.generate_frequency_dictionary(114)
q.sort_dictionary_by_similarity(frequency_dic)
# This dictionary is sorted using a similarity threshold of 0.8.
>>> {'أعوذ': 1, 'إذا': 2, 'العقد': 1, 'الفلق': 1, 'النفثت': 1, 'برب': 1, 'حاسد': 1, 'حسد': 1, 'خلق': 1, 'شر': 4, 'غاسق': 1, 'فى': 1, 'قل': 1, 'ما': 1, 'من': 1, 'وقب': 1, 'ومن': 3}
```

----

### check_sura_with_frequency


```python
check_sura_with_frequency(sura_num, freq_dec)
```


Returns `True` when the dictionary contains exactly the words returned by
`generate_frequency_dictionary(sura_num)` with their correct counts.

__Example__

```python
frequency_dic = q.generate_frequency_dictionary(114)
q.check_sura_with_frequency(114, frequency_dic)
>>> True
```

----

### search_sequence


```python
search_sequence(sequancesList, verse=None, chapterNum=0, verseNum=0, mode=3)
```


Take a list of sequences and return the matches found in a verse, a chapter,
or the entire Quran.

For each match, the function returns the following:

1. The matched sequence.
2. The number of the chapter where the match occurs.
3. The token number for a word, or 0 for a sentence.

Note:

- If verse != None, the function searches that verse.

- If you omit verse and supply chapterNum and verseNum, the function searches the specified verse.

- If you omit verse and verseNum and supply chapterNum, the function searches that chapter.

- If you omit verse, chapterNum, and verseNum, the function searches the entire Quran.

The function supports several modes:

- Search for a sequence with diacritics (tashkeel) and return the match with diacritics.

- Search for a sequence without diacritics (tashkeel) and return the match without diacritics.

- Search for a sequence without diacritics (tashkeel) and return the match with diacritics.



__Args__

 
- __chapterNum__: int, the number of the chapter to search.
 
- __verseNum__: int, the number of the verse to search.
 
- __sequancesList__: [], a list of sequences to match.
 
- __mode__: int, the mode to use. Defaults to 3.


__Returns__

 
- __dict__: Each key is a sequence, and its value is a list of matches and their positions.


__Example__

```python
# Search only chapter 1 using mode 3 (the default).
q.search_sequence(sequancesList=['ملك يوم الدين'],chapterNum=1)
# The function returns:
#{'sequance-1' : [ (matched_sequance , position , vers_num , chapter_num) , (....) ],
# 'sequance-2' : [ (matched_sequance , position , vers_num , chapter_num) , (....) ] }
# The position is 0 for a sentence and the word's position for a word.
>>> {'ملك يوم الدين': [('مَلِكِ يَوْمِ الدِّينِ', 0, 4, 1)]}

# Search the entire Quran using mode 3 (the default).
q.search_sequence(sequancesList=['ملك يوم'])
>>> {'ملك يوم': [('مَلِكِ يَوْمِ', 0, 4, 1),  ('الْمُلْكُ يَوْمَ', 0, 73, 6),  ('الْمُلْكُ يَوْمَئِذٍ', 0, 56, 22),  ('الْمُلْكُ يَوْمَئِذٍ', 0, 26, 25)]}
```

