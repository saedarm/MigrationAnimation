---
name: family-migration-story
description: Turn family tree data (a GEDCOM export from Ancestry, FamilySearch, MyHeritage or desktop software, a typed list of ancestors, or a Turkish e-Devlet Alt-Üst Soy Belgesi PDF) into a deeply researched family history. Every place the family lived is researched in its own time from archives, censuses, newspapers and academic papers, the findings go into a cited HTML report, and the result becomes a narrated documentary video on an animated map (Remotion, local open-source TTS). Use this skill whenever someone shares a family tree, GEDCOM, Ancestry export or genealogy data and wants to know where their family came from, what their ancestors' towns were like, why they moved (immigration, emigration, Ellis Island, the Great Migration, the Hillbilly Highway, exile, population exchange), or wants a family history report, story, map animation or video, even if they only say "research my family tree".
model: claude-opus-5-5
effort: xhigh
---

# Family migration story

From a family tree to (1) a research dossier with sources, (2) an HTML report, (3) a narrated map video. Each phase produces files the next one reads, so the work can stop and resume at any phase.

```
<work>/
  familytree.json            phase 0: the family, normalised
  research/targets.json      phase 1: places x years to research
  research/dossier.json      phase 1: places, claims, world events, sources
  research/images.tsv        phase 1: Commons images for the video
  report.html                phase 2
  video/                     phases 3-4: Remotion project (story.json + data + narration)
  video/out/<name>.mp4       phase 4: 1080p and 720p deliverables
```

`$SKILL` means this skill's directory. Scripts are plain Python 3 (standard library), Node and bash. They run on macOS, Linux and Windows (bash scripts in Git Bash, which Claude Code on Windows already uses). Run Python with `-I`; on Windows the interpreter is usually `python` or `py -3` rather than `python3`.

## Privacy: names stay on this machine

Family trees hold names, dates and places of real, partly living people.
- Research queries, API calls, page fetches and image searches contain **places, years and topics only**, never a person's name. The research scripts are built that way; keep your WebSearch/WebFetch queries the same.
- Speech synthesis and speech recognition run locally (Piper, macOS `say`, yazgi-tts, faster-whisper). Don't send narration to a cloud TTS.
- The report and the video contain family names. Keep them as local files; publish or upload only if the user asks.
- Name-based record searches (passenger lists, census indexes, Find a Grave, FamilySearch or Ancestry record search) need the user's explicit OK first. See the end of `references/archives-by-region.md`.

## Phase 0: Intake

1. Get the tree into `familytree.json` (format: `references/data-formats.md` §1):
   - GEDCOM (Ancestry, FamilySearch, MyHeritage, Family Tree Maker, RootsMagic, Gramps, ...): `python3 -I $SKILL/scripts/import_gedcom.py tree.ged familytree.json`. Ancestry downloads a `.zip`; unzip it first (`unzip`, or `Expand-Archive` in PowerShell).
     - It keeps the subject and their direct ancestors (an Ancestry tree is often full of cousins and in-laws); `--all` keeps everyone.
     - It prints which person it chose as the subject (the one with the most recorded ancestors). Confirm with the user; if it is wrong, find the right one with `--find "<name>"` and rerun with `--subject @I123@`.
     - Ancestry stores census entries as Residence facts and ship passages as Arrival/Departure; the importer keeps them as `residences`, which become research targets.
   - Typed list, spreadsheet, photo of a handwritten tree: write the JSON by hand, one person per entry with `father`/`mother` links.
   - Turkish e-Devlet PDF: `uv run --with pypdf python -I $SKILL/scripts/import_edevlet.py soyagaci.pdf familytree.json`.
2. `python3 -I $SKILL/scripts/tree_tool.py validate familytree.json`, then `summary` to see the generations. Resolve `review` items and ERRORs with the user; WARNs about implausible parent ages are usually data-entry slips worth mentioning.
3. Ask for what isn't in the data and only the family knows: stories about origins, a ship, a job, why they moved. Record them in `oral_history`. One short question is enough; don't block on it.
4. Settle the deliverables and language. The default is the report plus the video, in the user's language. English and ~40 other languages narrate with Piper; Turkish with yazgi-tts.

## Phase 1: Deep research (the heart of it)

Read `references/research-playbook.md` before starting, and `references/archives-by-region.md` for the regions involved.

1. `python3 -I $SKILL/scripts/tree_tool.py targets familytree.json research/targets.json` lists each place with the years the family was there. Merge spellings of one place ("Dayton Ward 3, Montgomery, Ohio, USA" and "Dayton, Ohio") into one dossier place through its `raw` list.
2. For each place, in the order the family lived in them:
   - `python3 -I $SKILL/scripts/research/places.py "<place>" --near <lon,lat>`: identity, coordinates, names in every language, admin history. `--near` picks the right namesake (there are many Daytons and Kettering is also in England).
   - `python3 -I $SKILL/scripts/research/papers.py "<place> <topic>" "<old name> <period>" …`: journal articles and theses (OpenAlex, Crossref).
   - `python3 -I $SKILL/scripts/research/archives.py "<query>" --links us,ie`: digitised books, county histories and city directories (Internet Archive, Europeana), plus search links into archives without APIs (Chronicling America, Library of Congress, NARA, Irish, UK, European and Ottoman archives). Regions: `us`, `ie`, `uk`, `eu`, `tr`; omit them for all.
   - WebSearch and WebFetch for what the APIs miss. Read the local sources and the PDFs, and cite pages.
   - Answer the playbook's ten questions and write each finding as a claim with sources and a confidence grade in `research/dossier.json`.
3. Build the world-events spine (10-20 dated events touching the family's places) and, for every move, the push and the pull: why people left that place, and why they went where they went.
4. Images: `python3 -I $SKILL/scripts/research/commons_search.py 6 "<place> 1900" …` → choose free-licensed period images that really show the place, then list them in `research/images.tsv`.
5. With more than ~6 places, research place clusters in parallel subagents (brief in playbook §9), then merge the results and check them.

## Phase 2: Report

`python3 -I $SKILL/scripts/render_report.py familytree.json research/dossier.json report.html`

It shows the ancestry mix, people by generation, each place then and now with graded and cited claims, a merged family and world timeline, open questions, and the bibliography. Fix every "claims without a source" warning. Show the user the report and the most surprising findings, and ask whether anything is wrong or missing before writing the story.

## Phase 3: Story

Read `references/story-guide.md`. Write the scenes into `video/src/data/story.json` (schema: `data-formats.md` §4): one interleaved timeline across all branches, life events, the world in the room, hedged wording for anything below `documented`, chapter cards, a closing scene with `origins` (`tree_tool.py origins`), and a credits scene. Show the user the outline (year, title, one line per scene) before synthesis.

## Phase 4: Video

Read `references/video-pipeline.md`. In short:
```bash
bash $SKILL/scripts/new_project.sh <work>/video
bash $SKILL/scripts/setup_tts.sh                 # once per machine (add --turkish for yazgi-tts)
cd <work>/video
# fill src/data/*.json, fetch images with commons_fetch.py
npm run geo && npm run check
npm run vo                                       # Piper, en_US-ryan-high; --voice en_US-lessac-high, --engine say|yazgi
npm run asr                                      # local Whisper listens to every line and flags garbled ones
npx remotion still FamilyStory out/check/a.jpg --frame=<n> --scale=0.5   # look before rendering
npm run render
bash $SKILL/scripts/deliver.sh out/master.mp4 out/<name>
bash $SKILL/scripts/qa_video.sh out/<name>.mp4
```

Look at stills from the busiest scenes (photo card plus facts, the origins bar, the credits) before the full render. Afterwards, send the 720p file (phone-sized), mention the 1080p one, and say what was not verified, such as how natural the voice sounds, which is the user's call.

## Example

`assets/example/` is a small fictional family (two lineages: Castlebar, County Mayo → Queenstown → Ellis Island → Dayton, Ohio; and Hazard, Kentucky → Dayton; the people are invented, the history and sources are real) with an Ancestry-style `family.ged`, the familytree.json imported from it, dossier.json, images.tsv and video data. Use it as the pattern for the JSON files, or run it to check a machine's setup (about 3.5 minutes of video):
```bash
bash $SKILL/scripts/new_project.sh /tmp/fms-demo/video && cd /tmp/fms-demo/video
cp $SKILL/assets/example/video-data/*.json src/data/
python3 -I $SKILL/scripts/research/commons_fetch.py $SKILL/assets/example/images.tsv public/img src/data/credits.json
bash $SKILL/scripts/setup_tts.sh
npm run geo && npm run vo && npm run check && npm run render
```

## Lessons from real runs

- Users want the branches **interleaved in time**, with "meanwhile…" cross-cuts and life events (marriages, births), not one lineage after another.
- A static screen feels dead. Every scene should move: camera drift, a route drawing, a photo slowly zooming. The template does this; keep scenes from being all text.
- Text must not jitter. Labels live in an HTML layer moved with sub-pixel transforms; don't move them into the SVG.
- Concrete details (a ship's year, a county's population drop, a flood's depth downtown) are what people remember. Find them in the research and hedge them honestly.
- Residence and census facts reveal moves the birthplaces hide: a grandfather born and died in different states moved at some point, and the census years bracket when.
- Photo cards hid a family place in test runs. `npm run check` flags it; fix the `cam` (or take the place out of `focus` while the photo shows) before rendering instead of finding it in stills.
- Don't assume the route of a migration. Draw the documented or typical route, mark it representative (`dotted`), and say in the narration when the family's own route is unknown.
- Some archives (Library of Congress, Chronicling America, Gallica) refuse scripted access from some networks. Use their links in a browser instead of working around the block.
- Piper's English voices read years and numbers from digits well; if a name or abbreviation comes out wrong, respell it in `say` (keep the real spelling in facts and captions) and re-run `npm run vo -- --only <id>`.
- In Turkish runs the most natural local voice was yazgi-tts male-01; check disk space before installing large TTS models.
