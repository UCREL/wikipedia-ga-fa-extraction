---
{{ card_data }}
---
# {{ title }}

Contains the Wikipedia Article IDs and page titles for Good and Featured articles on Wikipedia for a given timestamped data dump, whereby the data was extracted from [Wikipedia/Wikimedia SQL table dumps](https://dumps.wikimedia.org/). This dataset covers {{ number_languages }} Language Wikipedia sites. For more information on how the dataset was generated see [https://github.com/UCREL/wikipedia-ga-fa-extraction](https://github.com/UCREL/wikipedia-ga-fa-extraction).

The data is specific to a given data dump timestamp, the main tag of the repository relates to the most up to date timestamp that has been tagged (versioned). Each timestamp of data that is uploaded will also be uploaded to it's Git tagged specific timestamp (version). This upload relates to timestamp: {{ wikipedia_timestamp }}


- **Curated by:** [University Centre for Computer Corpus Research on Language (UCREL) group](https://ucrel.lancs.ac.uk/) at [Lancaster University](https://www.lancaster.ac.uk/)
- **Multi-lingual**
- **Repository:** [https://github.com/UCREL/wikipedia-ga-fa-extraction](https://github.com/UCREL/wikipedia-ga-fa-extraction)


## Uses

It can be used to filter a Wikipedia dataset to contain only Good or Featured Articles for a given language.

## Dataset Structure

Each JSONL line contains the following information for each article, each line is unique, a `page_id` value only occurs once in the file, and each article has either `ga` or `fa` as True;

* `page_id` - The unique per Wikipedia language site article ID. (INT).
* `page_title` - The 255 byte text string of the article title. This is a string but it can be truncated if the original title was longer than 255 bytes, of which a character can be up to 4 bytes. (STRING).
* `ga` - False if the article is not a Good Article (GA), otherwise True. (BOOL).
* `fa` - False if the article is not a Featured Article (FA), otherwise True. (BOOL).

Example of a JSONL file;

``` JSON
{"page_id": 130, "page_title": "Norge", "ga": true, "fa": false}
{"page_id": 167, "page_title": "Sverige", "ga": true, "fa": false}
```

## Dataset Statistics

The table below shows per language the number of entries/articles that are either Good or Featured (Total), Good, or Featured:

{{ dataset_table }}

## License

This dataset contains text from Wikipedia, licensed under [Creative Commons Attribution-ShareAlike 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.en) (CC BY-SA 4.0) and also available under [GFDL](https://www.gnu.org/licenses/fdl-1.3.html). See Wikipedia’s licensing and Terms of Use: [https://dumps.wikimedia.org/legal.html](https://dumps.wikimedia.org/legal.html)

We release this data under the same license;  [Creative Commons Attribution-ShareAlike 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.en) (CC BY-SA 4.0) and also available under [GFDL](https://www.gnu.org/licenses/fdl-1.3.html).


## Dataset Card Authors

* UCREL (ucrel@lancaster.ac.uk)
* Andrew Moore / apmoore1 (a.p.moore@lancaster.ac.uk / andrew.p.moore94@gmail.com)
* Paul Rayson (p.rayson@lancaster.ac.uk)

## Dataset Card Contact

* UCREL (ucrel@lancaster.ac.uk)
* Andrew Moore / apmoore1 (a.p.moore@lancaster.ac.uk / andrew.p.moore94@gmail.com)
* Paul Rayson (p.rayson@lancaster.ac.uk)