# Research brief (common to every cluster)

You are researching one cluster of places for a family-history report and narrated map documentary
(the family-migration-story skill). The family's places are researched *in their own time*: what the
place was like in the years the family lived there, why they lived there, and what pushed or pulled them away.

SKILL = /c/Users/searm/.claude/plugins/cache/family-migration-story/family-migration-story/2.0.0/skills/family-migration-story
Work dir (Git Bash): /c/Users/searm/migration-movie  (Windows: C:\Users\searm\migration-movie)

Before starting, read:
- $SKILL/references/research-playbook.md  (sections 1-8: the ten questions, search order, queries, grading)
- $SKILL/references/archives-by-region.md (the regions for your cluster)
- $SKILL/references/data-formats.md §2   (dossier format)

## Rules
- PRIVACY: every query, API call, URL and form contains places, years, events and topics only. Never a
  person's name or a family surname. You were given no names; do not open familytree.json or the .ged file.
- Tools (run from the work dir, Python with -I):
  - `python -I $SKILL/scripts/research/places.py "<place>" --near <lon,lat>` (identity, coords, names, admin)
  - `python -I $SKILL/scripts/research/papers.py "<query>" "<query>" …` (OpenAlex/Crossref)
  - `python -I $SKILL/scripts/research/archives.py "<query>" --links us` (Internet Archive, Europeana, archive links; regions us, ie, uk, eu, tr)
  - `python -I $SKILL/scripts/research/commons_search.py 6 "<query>" …` (Wikimedia Commons images with licenses)
  - WebSearch (load it with ToolSearch "select:WebSearch" if deferred) and WebFetch. Read local-language sources (Polish, Hungarian, Slovak, Croatian) where they are better.
- If a site refuses automated access (Library of Congress, Chronicling America often do), record the link and move on. Never work around a block.
- Grade each claim documented / probable / tradition / speculative (playbook §6). Put the page or exact passage
  in the source's `note`. Check numbers and dates that a scene would lean on against a second source.
- Run 5-15 queries for each important place; fewer for places only passed through.

## Output
Write ONE file: research/parts/<key>.json  (key given in your task), UTF-8:
```json
{
  "places": { "<placekey>": {"name": "...", "qid": "Q...", "names": {"en": "...", "pl": "..."},
              "raw": ["<exact place strings from the task that belong here>"], "c": [lon, lat],
              "then": "what/where it was in the family's years (country, county/governorate…)",
              "now": "what it is now", "people": ["<ids>"], "summary": "2-3 sentences, the place in the family's years"} },
  "claims": [ {"id": "<key>-c1", "place": "<placekey>", "when": "1905" , "topic": "economy|population|migration|war|disaster|law|religion|culture|admin|heritage|family-context",
               "text": "One precise sentence.", "confidence": "documented", "sources": ["<key>-s1"], "people": ["<ids, when about them>"]} ],
  "world": [ {"date": "1913-03-25", "scope": "world|country|region", "text": "...", "sources": ["<key>-s3"]} ],
  "sources": { "<key>-s1": {"kind": "paper|book|thesis|archive|newspaper|census|map|web|dataset|image", "author": "...", "title": "...",
               "where": "journal/publisher/site", "year": "...", "url": "...", "doi": "...", "accessed": "2026-12-17", "note": "p. 14: the passage"} },
  "open_questions": ["What we could not answer, and which archive probably holds it."],
  "images": [ ["<imgkey>", "File:<exact Commons title>", "<license>", "what it shows, year"] ]
}
```
- `raw` strings must be copied exactly from the task (they are matched against the family file).
- Every claim cites at least one source id present in `sources`. Claims about a family member carry their ids in `people`.
- Aim: key places 6-12 claims, minor places 3+; the push and the pull for every move; 3-6 world/regional events with exact dates;
  4-8 Commons image candidates (free license; period images that really show the place, the ship, the event).

## Your final reply
At most 250 words: the 5 most striking, story-worthy findings (with confidence), the main open questions, and the file path.
No dumps of the JSON.
