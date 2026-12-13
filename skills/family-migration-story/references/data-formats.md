# Data formats

Contents: 1. familytree.json (input) · 2. research/dossier.json · 3. video project data (src/data/*.json) · 4. story.json scenes

All files are UTF-8 JSON. Coordinates are always `[longitude, latitude]`.

## 1. familytree.json (the required input)

Produced by `import_gedcom.py` (Ancestry or any other genealogy app) or `import_edevlet.py` (Turkish e-Devlet PDF), or written by hand from whatever the user gives (a spreadsheet, a photo of a handwritten tree, a chat message).

```json
{
  "subject": "p0",
  "source": {"type": "GEDCOM | e-Devlet Alt-Üst Soy Belgesi | user notes", "file": "tree.ged", "imported": "2026-12-13"},
  "people": [
    {
      "id": "pI6",
      "given": "Patrick", "surname": "Sample", "sex": "M",
      "birth": {"date": "1888-03-03", "place": "Castlebar, Mayo, Ireland"},
      "death": {"date": "1961", "place": "Dayton, Montgomery, Ohio, USA"}, "living": false,
      "father": null, "mother": null,
      "residences": [
        {"type": "emig", "label": "Departure", "place": "Queenstown, Cork, Ireland", "date": "1907"},
        {"type": "immi", "label": "Arrival", "place": "New York, New York, USA", "date": "1907"},
        {"type": "resi", "place": "Dayton Ward 3, Montgomery, Ohio, USA", "date": "1910"}
      ],
      "notes": null
    }
  ],
  "events": [{"type": "marriage", "people": ["pI6", "pI7"], "date": "1911", "place": "Dayton, Montgomery, Ohio, USA"}],
  "oral_history": [{"about": ["pI6"], "text": "Left from Queenstown with a cousin's address in Dayton.", "from": "the user's aunt, 2026"}],
  "review": []
}
```

Rules that matter downstream:
- `id` is any unique string; `father`/`mother` point to ids. Unknown parents are `null`.
- Dates: `"1903-04-12"` exact, `"1903"` year only, `"~1849"` approximate (GEDCOM ABT/EST/BEF/AFT), `"1849/1851"` range. The Turkish register writes `01/07/YYYY` when only the year was known; the importer turns that into `"YYYY"`.
- `residences` types: `resi` (residence; Ancestry stores census entries this way), `census`, `emig`/`immi` (including Ancestry's Departure/Arrival), `natu` (naturalization), `military`. Each has a place and usually a date; `tree_tool.py targets` turns them into research targets.
- Optional fields some importers add: `relation` (kinship to the subject), `father_name`/`mother_name`.
- `registry` (Turkish e-Devlet imports only; *nüfus kaydı*) is where the household is entered in the civil register, not necessarily where anyone lived. For migrants it is often the settlement place assigned on arrival, so it is a research clue, not a residence.
- `oral_history` is family tradition. It goes into the story only with hedged wording.
- `review` lists things the importer could not read cleanly; resolve them with the user before research.

## 2. research/dossier.json (the research output)

One file collects every place, every claim and every source. `render_report.py` turns it into the HTML report, and the story is written from it.

```json
{
  "title": "From Mayo and Hazard to Dayton: the Sample family",
  "lang": "en",
  "summary": "One paragraph: what the research found, in plain words.",
  "places": {
    "dayton": {
      "name": "Dayton", "qid": "Q34739",
      "names": {"en": "Dayton"},
      "raw": ["Dayton, Montgomery, Ohio, USA", "Dayton Ward 3, Montgomery, Ohio, USA"],
      "c": [-84.1916, 39.7589],
      "then": "Industrial city on the Great Miami River, Montgomery County, Ohio",
      "now": "Dayton, Ohio, USA",
      "people": ["pI6", "pI7"],
      "summary": "Two or three sentences on the place in the family's years."
    }
  },
  "claims": [
    {
      "id": "c6", "place": "dayton", "when": "1913-03-25", "topic": "disaster",
      "text": "On 25 March 1913 the Great Miami River broke Dayton's levees; downtown was flooded up to 20 feet deep.",
      "confidence": "documented",
      "sources": ["s5"],
      "people": ["pI6"]
    }
  ],
  "world": [
    {"date": "1915-06-28", "scope": "region", "text": "The Miami Conservancy District is created.", "sources": ["s8"]}
  ],
  "sources": {
    "s5": {"kind": "paper", "author": "…", "title": "…", "where": "Journal, vol(issue), pages", "year": "2019",
           "doi": "10.xxxx/…", "url": "https://…", "accessed": "2026-12-13", "note": "p. 14: the date and the depth downtown"}
  },
  "open_questions": ["Which ship did Patrick sail on? The Ellis Island lists are searchable by name, with the family's OK."]
}
```

- `raw` lists every spelling used in familytree.json for this place; the report and `tree_tool.py` merge them through it.
- `confidence`: `documented` (a primary source or solid scholarship says so), `probable` (strong inference from documented facts, e.g. a register place plus a known settlement scheme), `tradition` (family or local oral history, or a non-scholarly site without sources), `speculative` (a reasonable guess you label as such).
- `kind`: `archive` (give the call number in `where`), `paper`, `thesis`, `book`, `newspaper`, `census`, `map`, `image`, `dataset`, `web`, `oral`.
- `note`: the page or the exact passage, so a reader can check it.

## 3. Video project data (`<project>/src/data/`)

| file | what it holds |
|---|---|
| `meta.json` | `{"lang": "en", "title": "...", "ui": {"route": "representative route", "sources": "Sources", "publicDomain": "public domain", "noRestrictions": "no known restrictions", "commons": "Wikimedia Commons"}, "sourcesText": "Family data: …\nNarration: …"}`. `lang` also picks the default voice engine (`tr` → yazgi, else Piper). For Turkish: `"route": "temsili güzergâh", "sources": "Kaynaklar", "publicDomain": "kamu malı", "noRestrictions": "kısıtlama yok"`. |
| `branches.json` | lineages and their colours: `{"mayo": {"label": "Father's side · Mayo", "color": "#7fb1e6"}, …}`. Colour is optional; a palette fills it in. |
| `places.json` | family places: `{"castlebar": {"n": "Castlebar", "c": [-9.2988, 53.8558], "b": "mayo", "dx": 14, "dy": 10, "anchor": "start", "minor": false, "onlyFar": false, "zoomName": "…", "farName": "…"}}` |
| `context.json` | `{"labels": [{"n": "Cincinnati", "c": [-84.51, 39.10], "dx": -12, "dy": 12, "anchor": "end", "minor": false, "onlyIn": ["scene-id"], "hideIn": []}], "seas": [{"n": "Atlantic Ocean", "c": [-40.0, 46.0]}]}`: neighbouring cities for orientation, never family places |
| `routes.json` | `[{"id": "que-ny", "b": "mayo", "pts": [[lon,lat], …], "dotted": true, "boat": true, "bend": 0.2}]`. 2 points become an arc (`bend` sets the curvature); 3+ points become a smooth curve through them. `dotted` = representative route (the exact path is unknown); `boat` = a ship icon moves along it. |
| `zones.json` | optional highlighted areas: `[{"id": "exempt", "fill": [[lon,lat]…], "line": [[lon,lat]…], "fillColor": "#e9a25a", "lineColor": "#6fa8dc", "labels": [["Flooded area", [-84.2, 39.76], 30]]}]` |
| `credits.json` | written by `commons_fetch.py`: `{"key": {"file": "key.jpg", "title": "File:…", "author": "…", "license": "CC BY-SA 4.0", "page": "https://commons…", "w": 1800, "h": 1200}}` |
| `geo.json` | written by `npm run geo` |
| `timeline.json` | written by `npm run vo` |

Label offsets `dx`/`dy` are screen pixels from the dot; `anchor: "end"` puts the label left of the dot. When two family places are close (two neighbourhoods of one city), give one `minor: true` (shown only zoomed in) and add the city with `onlyFar: true`.

## 4. story.json scenes

An array of scenes in screen order. Each scene is one camera position and two to five narrated lines.

```json
{
  "id": "crossing",
  "part": "Father's side · Mayo",
  "b": "mayo",
  "years": "1907",
  "title": "Across the Atlantic",
  "cam": [-80.0, 36.0, -3.0, 59.5],
  "cardKick": "Part I", "card": "Mayo", "cardSub": "1888 – 1907",
  "places": ["newyork"],
  "focus": ["queenstown", "newyork"],
  "routes": [["que-ny", 0.08, 0.9]],
  "zone": "flooded",
  "facts": ["#Queenstown → New York", "Patrick · 19 years old", "W|17 April 1907 · 11,747 arrivals in one day"],
  "say": ["Line one of narration.", "Line two."],
  "imgs": [[1, "ellis", "Immigrants at Ellis Island, 1907", 2]],
  "origins": [["Hazard", 50, "hazard"], ["Castlebar", 25, "mayo"]],
  "dur": 6,
  "credits": false
}
```

- `b`: branch key for the colour of the chip, the focus dots and the facts; `"all"` for scenes about everyone.
- `cam`: `[west, south, east, north]` of what must be visible. Facts push the view right automatically, so frame the places, not the text.
- `places`: places that appear for the first time in this scene; they stay on the map afterwards. `focus`: places that pulse in this scene.
- `routes`: `[id, start, end]` with start/end as fractions of the scene's length; a route stays drawn after its scene.
- `facts`: short chips on the right. `#Heading`, plain text for family facts, `W|…` for a world/country event (white pill with a globe).
- `say`: narration lines; each becomes one audio file and one subtitle. Keep each under ~200 characters.
- `imgs`: `[lineIndex, creditsKey, caption, spanLines?]`: the photo card appears with that line and stays for `spanLines` lines.
- `card*`: a chapter card at the start of the scene (adds ~2 s before the first line).
- `origins`: ancestry bar (percent values), usually on the closing scene.
- `dur`: length in seconds of a scene without narration. The last scene is normally `{"id": "end", "credits": true, "dur": 9, "say": [], …}`.
