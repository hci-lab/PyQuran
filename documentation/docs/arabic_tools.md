## Alphabets
We use [PyArabic](https://pypi.python.org/pypi/PyArabic/0.6.2) constants to represent
letters instead of writing Arabic in the code.

```python
hamza            = u'\u0621'
alef_mad         = u'\u0622'
alef_hamza_above = u'\u0623'
waw_hamza        = u'\u0624'
alef_hamza_below = u'\u0625'
yeh_hamza        = u'\u0626'
alef             = u'\u0627'
beh              = u'\u0628'
teh_marbuta      = u'\u0629'
teh              = u'\u062a'
theh             = u'\u062b'
jeem             = u'\u062c'
hah              = u'\u062d'
khah             = u'\u062e'
dal              = u'\u062f'
thal             = u'\u0630'
reh              = u'\u0631'
zain             = u'\u0632'
seen             = u'\u0633'
sheen            = u'\u0634'
sad              = u'\u0635'
dad              = u'\u0636'
tah              = u'\u0637'
zah              = u'\u0638'
ain              = u'\u0639'
ghain            = u'\u063a'
feh              = u'\u0641'
qaf              = u'\u0642'
kaf              = u'\u0643'
lam              = u'\u0644'
meem             = u'\u0645'
noon             = u'\u0646'
heh              = u'\u0647'
waw              = u'\u0648'
alef_maksura     = u'\u0649'
yeh              = u'\u064a'
madda_above      = u'\u0653'
hamza_above      = u'\u0654'
hamza_below      = u'\u0655'
alef_wasl        = u'\u0671'
```


## Alphabetical Systems (Definitions)
[**Rasm**](https://en.wikipedia.org/wiki/Rasm) is any set of letters with the
same written form. Context distinguishes letters that are indistinguishable
in writing. For example, the letters ت ث ن ى can all be written with a
single rasm ىـ, without dots.

An **Alphabetical System** is a set of rasm constructed dynamically by
specifying which letters to treat as one rasm. The default Arabic alphabet
is a special case of the **Alphabetical System** in which each letter is
treated as one rasm.


**Predefined systems** are stored in the `systems` object.

1. **Default**: Each letter is treated as a unique rasm.
2. **Without Dots**: Removing the dots makes some letters indistinguishable.
    These letters are treated as one rasm. The following example shows the
    Without Dots system as a list of lists. Each sublist contains letters
    that share a rasm.
3. **Hamazat**: Treat any letter accompanied by hamza ء as one rasm.

**Note**: You can construct your own system by specifying which letters
to treat as one rasm. You can then perform statistical analyses, such as
calculating counts, variances, and averages.

Example:
```python
q.systems.withoutDots
Out: 
[['ب', 'ت', 'ث', 'ن'], # Rasm 1
 ['ح', 'خ', 'ج'], # Rasm 2
 ['د', 'ذ'], # Rasm 3
 ['ر', 'ز'], # Rasm 4
 ['س', 'ش'], # Rasm 5
 ['ص', 'ض'], # Rasm 6
 ['ط', 'ظ'], # Rasm 7
 ['ع', 'غ'], # Rasm 8
 ['ف', 'ق']] # Rasm 9
```


### Constructing a user-defined system:
```python
system = [[alef_hamza_above, alef],
          [beh, teh]]
```
This code treats *alef_hamza_above* and *alef* as one letter. It also
treats *beh* and *teh* as one letter.

The remaining letters can be constructed dynamically using `check_system()`.

The system can then be used with text analysis functions such as counting
and filtering.




### check_system


```python
check_system(system, index=None)
```


Return the alphabet, including groups of letters treated as one letter.
If you pass an index as the optional second argument, return only the letter
at that index in the alphabet.


 
__Args__

 
- __system__: [[char]], a list of letters. Each sublist contains letters to be
treated as one letter. See [Alphabetical Systems](#alphabetical-systems).
 
- __index__: Optional integer giving the index of a letter in the new system.

 
__Returns__

  
- __list__: The full sorted system or a specific index.


__Example__

```python
q.check_system([['alef', 'beh']])

>>> [['ء'],
['آ'],
['أ', 'ب'],
['ؤ'],
['إ'],
['ئ'],
['ا'],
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
The example prints each letter as one element in a new alphabet list.
The letters alef and beh are treated as one letter.

----

### factor_alef_mad


```python
factor_alef_mad(sentance)
```


Return `sentance` with alef_mad factored into alef_hamza and alef_wasel.

 
__Args__

  
- __sentance__: str, a string or list.

 
__Returns__

  
- __str__: The sentence with alef_mad factored.

 
__Example__

```python
q.factor_alef_mad('آ')

>>> 'أْأَ'
```
  
----

### grouping_letter_diacritics


```python
grouping_letter_diacritics(sentence)
```


Group each letter with its diacritics.


__Args__

 
- __sentence__ (str): The text to group.


__Returns__

 
- __[str]__: A list of _x_, where _x_ is a letter accompanied by its
diacritics.


__Example__

```python
q.grouping_letter_diacritics('إِنَّا أَعْطَيْنَكَ الْكَوْثَرَ')

>>> ['إِ', 'نَّ', 'ا', ' ', 'أَ', 'عْ', 'طَ', 'يْ', 'نَ', 'كَ', ' ', 'ا', 'لْ', 'كَ', 'وْ', 'ثَ', 'رَ']
```

----

### alphabet_excluding


```python
alphabet_excluding(excludedLetters)
```


Return the alphabet excluding `excludedLetters`.


__Args__

 
- __excludedLetters__: list[Char], letters to exclude from the alphabet.


__Returns__

 
- __str__: The alphabet excluding `excludedLetters`.


__Example__

```python
 q.alphabet_excluding([q.alef, q.beh, q.qaf, q.teh, q.dal, q.yeh, q.alef_mad])
 >>>
 ['ء',
 'ٔ',
 'أ',
 'ؤ',
 'إ',
 'ئ',
 'ة',
 'ث',
 'ج',
 'ح',
 'خ',
 'ذ',
 'ر',
 'ز',
 'س',
 'ش',
 'ص',
 'ض',
 'ط',
 'ظ',
 'ع',
 'غ',
 'ف',
 'ك',
 'ل',
 'م',
 'ن',
 'ه',
 'و',
 'ى']
```

----

### strip_tashkeel


```python
strip_tashkeel(string)
```


Convert any letter in `listOfLetter` to `letter` in the given text.


__Args__

 
- __string__: str, the string from which to remove tashkeel.



__Example__

```python
x = q.quran.get_verse(12, 2, with_tashkeel=True)
x
>>> 'إِنَّا أَنزَلْنَهُ قُرْءَنًا عَرَبِيًّا لَّعَلَّكُمْ تَعْقِلُونَ'

q.strip_tashkeel(x)
>>> 'إنا أنزلنه قرءنا عربيا لعلكم تعقلون'
```



----

### buckwalter_transliteration


```python
buckwalter_transliteration(string, reverse=False)
```


Transliterate between Arabic and Buckwalter in either direction.
See [Buckwalter](https://en.wikipedia.org/wiki/Buckwalter_transliteration).

 
__Args__

  
- __string__: The string to transliterate.
  
- __reverse__: Optional boolean. `False` transliterates from Arabic to
 Buckwalter. `True` transliterates from Buckwalter to Arabic.

 
__Returns__

  
- __str__: The transliterated string.




__Example__

```python
q.buckwalter_transliteration('إِنَّا أَعْطَيْنَكَ الْكَوْثَرَ')

>>> <in~aA >aEoTayonaka Alokawovara
```

