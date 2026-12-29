## Importing PyQuran
Import PyQuran using its **lowercase name**.

```python
import pyquran as q
```

- Tools for retrieving Quran text are in `q.quran`.

### get_sura


```python
get_sura(sura_number, with_tashkeel=False, basmalah=False)
```


Return a sura as a list of verses.


__Args__

 
- __sura_number__: The sura's position in the Mushaf, an integer from 1 to 114.
 
- __with_tashkeel__: Boolean. If true, return the sura with tashkeel. Otherwise, return it without tashkeel.
 
- __basmalah__: A Boolean indicating whether to add the basmalah as an aya.

__Returns__

  
- __[str]__: A list of the sura's ayat.


__Note__

The index starts at zero, so aya number x is at index (x-1) in the
returned list.


__Example__

```python
   q.quran.get_sura(108, with_tashkeel=True)

   >>> ['إِنَّا أَعْطَيْنَكَ الْكَوْثَرَ', 'فَصَلِّ لِرَبِّكَ وَانْحَرْ', 'إِنَّ شَانِئَكَ هُوَ الْأَبْتَرُ']
```

----

### get_verse


```python
get_verse(sura_number, verse_number, with_tashkeel=False)
```



Get a specific verse from a specific chapter.


__Args__

 
- __sura_number__: The sura's position in the Mushaf, an integer from 1 to 114.
 
- __verse_number__: The verse number, an integer greater than zero.
 
- __with_tashkeel__: Boolean. If true, return the sura with tashkeel. Otherwise, return it without tashkeel.


__Returns__

 
- __str__: A verse.


__Example__

```python
q.quran.get_verse(sura_number=1, verse_number=2)

>>> 'الحمد لله رب العلمين'
```

----

### get_sura_number


```python
get_sura_number(sura_name)
```


Return the number of the sura with the given name.

The name may be spelled as get_sura_name() returns it or with common
variants: with or without diacritics, any hamza form (أ إ آ ؤ ئ),
ة or ه, ى or ي, and with or without the article ال.


__Args__

sura_name (str): The sura name.

__Returns__

 
- __int__: The sura's position in the Mushaf, from 1 to 114.

__Raises__

- __ValueError__: If no sura has that name.


__Example__

```python
q.quran.get_sura_number('الملك')

>>> 67

q.quran.get_sura_number('الفاتحه')

>>> 1
```

----

### get_sura_name


```python
get_sura_name(sura_number=None)
```


Return the name of the sura numbered `sura_number`. If `sura_number=None`,
return a list of all sura names.


__Args__

 
- __sura_number__: Optional. The sura's position in the Mushaf, an integer from 1 to 114.


__Returns__

 
- __str__: The name of the sura numbered sura_number.
 
- __[str]__: A list of all sura names if the sura_number parameter is None.


__Example__

```python
q.quran.get_sura_name(2)

>>> 'البقرة'
```

