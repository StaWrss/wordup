# External vocabulary source register (reviewed 2027-01-01)

| Source | Available scale / fields | License and reuse | Import suitability / limitations |
|---|---|---|---|
| CEFR-J Wordlist 1.6 | 7,801 POS-tagged items; 6,868 distinct headwords A1-B2; word, POS, CEFR and noun topic tags; no Russian translations/examples stated | TUFS/Tono Laboratory copyright; research and commercial use permitted with attribution; commercial use may incur separately consulted expenses | Strong level/POS anchor. Official page says list has incomplete parts and possible errors. Not a complete A1-C2 source. |
| Open English WordNet 2026 | Large lexical-semantic database; synsets, lemmas, POS, glosses and relations; downloadable JSON/XML/RDF; no Russian translations or CEFR | Princeton WordNet license for underlying data plus CC BY 4.0 for OEWN contributions; attribution required | Excellent definition/POS/sense source; not a CEFR or translation source. Exclude proper-name-heavy 2026+ unless specifically wanted. |
| FreeDict English-Russian | Download page reports 64,670 headwords for 2026-12-07; bilingual headwords/translations | Exact per-dictionary license must be read from archive metadata before redistribution; not established from download index alone | High potential for translation candidates. Download endpoint was inaccessible from this execution environment; not imported. Does not provide a reliable CEFR scale or learner examples. |
| OpenRussian | Public database dump; translations, declensions, inflections; frequency rankings based on >1 billion words from subtitles, Russian Wikipedia and examples | CC BY-SA; attribution and share-alike for modifications | Useful secondary translation/frequency cross-check, but dataset mixes user contributions and third-party data; check source attribution and per-record quality. |
| Wiktionary | Very large multilingual dictionary; definitions, POS, etymology, quotations/examples, translations | CC BY-SA 4.0 and GFDL; attribution/share-alike obligations | Broad sense and POS source; parsing complexity and variable quality; avoid bulk copying without maintaining attribution and license compliance. |
| Princeton WordNet 3.0 | Synsets, glosses, POS and semantic relations | Princeton WordNet license; retain copyright/license notice | Useful but prefer current OEWN for refreshed data and explicit CC-BY contributions. |

## Official references

- CEFR-J: https://www.cefr-j.org/download_eng
- Open English WordNet downloads: https://en-word.net/downloads
- Open English WordNet license: https://github.com/globalwordnet/english-wordnet/blob/main/LICENSE.md
- FreeDict downloads: https://freedict.org/downloads/
- OpenRussian data and license: https://en.openrussian.org/dictionary-data
- Wiktionary copyright: https://en.wiktionary.org/wiki/Wiktionary:Copyrights
- Princeton WordNet license: https://wordnet.princeton.edu/license-and-commercial-use

## Acquisition note

On 2027-01-01 the execution environment could not resolve external download hosts via the container runtime, and direct downloads of CEFR-J 1.6 and FreeDict English-Russian failed. No source dump was fabricated or represented as imported. These sources are registered for the next ingestion run when the files can be acquired and their archive-level licenses verified.

## Batch28 editorial additions

The 145 Batch28 active cards use the provenance value `WordUp editorial — Batch28 curated entry`. Their English examples and Russian translations were authored for this project; they are not bulk-copied from CEFR-J, OEWN, FreeDict or Wiktionary. CEFR levels for these additions are editorial estimates, not official source labels. No external dictionary dump was successfully acquired and license-checked during this batch, so no external database rows were promoted. Fifteen candidates with an existing active headword but another POS were held out because the current app stores learning state by headword.
