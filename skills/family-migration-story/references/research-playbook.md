# Deep research playbook: places in their time

Contents: 1. Ground rules · 2. The loop for one place · 3. The ten questions · 4. Search order and tools · 5. Writing queries · 6. Judging sources · 7. Reading the tree for clues · 8. The world-events spine · 9. Splitting work across subagents · 10. Done when

The goal is not a Wikipedia summary of each town. It is: *what was this place like in the years this person lived there, why did the family live there, and what pushed or pulled them away?* Every sentence that reaches the story must trace back to a source, and the confidence must survive the trip.

## 1. Ground rules

- **Search places and periods, never people.** External searches, APIs and page fetches contain place names, years, events and topics only. A family member's name never goes into a query, URL or form. Names stay in local files. The scripts in `scripts/research/` are built around this rule.
- **One claim, one source, one confidence.** Write each finding as a claim in `research/dossier.json` with its source and `documented / probable / tradition / speculative`. If you cannot cite it, it is `speculative` and the story says so.
- **Primary beats secondary beats tertiary.** A census table, a city directory, a newspaper of the day or an archival file beats a journal article, which beats Wikipedia, which beats a local-history website. Wikipedia is for orientation and for its references; follow the references.
- **Read the local-language sources.** The best material about a Polish village is in Polish, about a Greek town in Greek, about a Kars village in Russian or Turkish. Fetch it and read it; translate in your head. Quote briefly; don't reproduce long passages.
- **Keep the dead ends.** A question you could not answer goes to `open_questions` with the archive that probably holds the answer. That is useful to the family and honest in the report.

## 2. The loop for one place

Run `python3 -I scripts/tree_tool.py targets familytree.json research/targets.json` first. Each target is a place string with the years the family was there (`window`) and its role (birthplace, residence/census, arrival, departure, register place). Then, for each target:

1. **Resolve it.** `python3 -I scripts/research/places.py "<place as written>" --lang <ui language> [--near lon,lat]`. Pick the candidate that fits the context (the Dayton in Ohio, not the one in Kentucky or Tennessee). Record the QID, coordinates, names in every language and the admin chain. If nothing matches, the place was probably renamed, merged, annexed or spelt in an older form; see §7.
2. **Fix the period.** The window from `targets.json`, widened to one generation before the earliest birth there. That is when the family arrived or was already rooted.
3. **Answer the ten questions** (§3), using the search order in §4.
4. **Write claims** into `dossier.json` as you go, not at the end: `place`, `when`, `topic`, `text`, `confidence`, `sources`, `people` (ids, local only).
5. **Collect images**: a period photo, map or engraving of the place, the ship, the event (`commons_search.py`). Note the license.
6. **Note open questions.**

Do the places in the order the family lived in them: it makes the migrations visible early.

## 3. The ten questions

For each place × period, aim to answer most of these. They are what turn a list of birthplaces into a story:

1. **Name and jurisdiction.** What was the place called then, and which country, state or province, county and township, parish or district was it in? (US county, township and ward; Irish county, barony, civil parish and townland; English registration district; German Kreis; Ottoman vilayet/sancak/kaza; Habsburg Bezirk; Russian guberniya/uyezd.) When did that change, and how?
2. **Who lived there.** Size and make-up of the population in the period: immigrant groups, religions, languages, Black and white, town and farm. Use censuses, city directories, county histories, travellers' counts.
3. **What people did.** The local economy: coal, steel, cars, tobacco, farming, fishing, a railroad shop, a textile mill, a port. It tells you what a family member likely did, and it often matches an occupation in the census.
4. **Wars and violence** within the person's lifetime: who was drafted, front lines, occupations, riots, massacres, deportations, internment.
5. **Migrations.** Did people arrive (a European immigrant wave, the Great Migration north, Appalachians on the "Hillbilly Highway", Dust Bowl families west, refugees after a war) or leave (famine emigration, a pogrom, a mine closing)? Who organised it, by land or sea, along which route?
6. **Push and pull, and the other side.** Why did people leave this place (famine, land, jobs lost to machines, persecution, a border change) and why did they go where they went (a relative, a factory hiring, a railroad, a church)? For forced moves, who left the place the family came to, and who took their place? This is often the most moving part of the story and is well documented.
7. **Disasters and disease**: floods, fires, earthquakes, mine explosions, cholera, the 1918 flu, the Depression.
8. **Laws and institutions** that touched the family: immigration acts (1882, 1917, 1924 quotas), naturalization, the draft, Prohibition, the New Deal and the GI Bill, segregation laws, land acts, conscription, surname laws (Turkey 1934), new borders and citizenship rules.
9. **What is still there**: buildings, a church or synagogue, a cemetery, a museum or heritage centre, a flood wall, the old name on a map, a festival, a dish, an accent.
10. **What the tree implies.** Residence and census years, a different state for each child's birthplace, marriage partners' origins, naturalization dates, rounded or estimated dates. See §7.

## 4. Search order and tools

| step | what | how |
|---|---|---|
| 1 | Orientation | Wikipedia in the local language and English (links from `places.py`). Read with WebFetch. Harvest its references. |
| 2 | Scholarship | `scripts/research/papers.py` (OpenAlex + Crossref). Run several phrasings in several languages. Open the PDFs that matter (`oa_url`) and read the relevant pages; cite page numbers. Theses: ProQuest open access, university repositories, national repositories. |
| 3 | Digitised primary sources | `scripts/research/archives.py` (Internet Archive, Europeana) plus `--links` for archives without an API: Chronicling America, Library of Congress, NARA, HathiTrust, Google Books, national libraries. County histories, city directories, state reports and census volumes are often on Internet Archive or HathiTrust. |
| 4 | Statistics | Census tables by place: see `archives-by-region.md`. Even one number ("Perry County lost a quarter of its people between 1950 and 1960") anchors a scene. |
| 5 | Press | Newspapers of the day (Chronicling America, state newspaper projects, Irish and British newspaper archives, Gallica, ANNO, Delpher) for the event as it was reported. |
| 6 | Images | `scripts/research/commons_search.py`, then Library of Congress (FSA/OWI, Detroit Publishing), NARA, national libraries, Europeana. Only reuse images with a clear free license; record author and license. |
| 7 | Local and oral | Historical societies, county and city websites, heritage centres, local histories, community blogs. Useful leads, but usually `tradition` until confirmed. |

Use WebSearch (mode `extended` for niche or non-English topics) to find what the APIs miss, then WebFetch the pages. When a site refuses automated access, use the built-in browser if the user is watching, or move on. Never try to get around a block.

When a PDF is downloaded, read it locally (`uv run --with pypdf python -I -c "…"`) and cite the page.

## 5. Writing queries

A query has a **place form**, a **period marker** and a **topic**. Rotate all three.

- **Place forms**: the modern name, the old name, the name in each language and script from `places.py` (`names`, `aliases`, `official_names`), the county or old admin unit, and the region (the Miami Valley, eastern Kentucky, Connacht, Galicia, the Pale, Western Thrace).
- **Period markers**: a year or decade, a war, a law or treaty (Immigration Act of 1924, Lausanne 1923), an era (the Famine, Reconstruction, the Depression, the postwar boom).
- **Topic words in the local language**: migration (emigration, immigrants, boarding house, Auswanderung, emigracja, göç, πρόσφυγες), population (census, Volkszählung, spis ludności, nüfus), economy (coal, mill, tobacco, Bergbau), records (directory, register, parish).

Examples (place and period only, never a name):
- `"Castlebar emigration 1900s"`, `"County Mayo population 1891 census"`, `"Queenstown emigrants 1907"`
- `"Dayton flood 1913 levees"`, `"Dayton Appalachian migrants 1950s"`, `"Montgomery County Ohio 1910 census wards"`
- `"Perry County Kentucky coal 1950 unemployment"`, `"Hazard Kentucky out-migration"`
- `"Urla mübadil iskân 1924"`, `"Βέροια πρόσφυγες 1923"`, `"Kars oblast 1897 census"`

Run 5-15 queries per important place; fewer for places only passed through.

## 6. Judging sources

| grade | examples | confidence it can carry |
|---|---|---|
| A | archival document with a call number; census table; government report; law or treaty text; peer-reviewed paper or thesis citing archives | `documented` |
| B | scholarly book without archival detail; reference work; museum or heritage-centre label; reputable newspaper of the time | `documented` if two agree, else `probable` |
| C | Wikipedia; county or city history page; historical-society site | `probable` at best; follow its sources |
| D | blog, forum, Facebook group, family memory | `tradition` |

Check every precise number and date against a second source when it is central to a scene. When sources disagree, keep both and say so (the 1913 Dayton flood's death toll is "about 360" in one source and "123 in the city" in another: they count different areas).

## 7. Reading the tree for clues

Trees hide a lot of history. Patterns worth checking:

- **Birthplace in one country, residence in another**: an emigration. The first residence or census year after the move brackets when it happened. Look up the push in the old place and the pull in the new one for that decade.
- **Children born in different states or counties**: the family moved between births. Each child's birthplace and year is a dated stop on the route.
- **Census residences** (Ancestry exports them as Residence facts): wards, townships and enumeration districts locate the household inside a city; the census year gives a firm date for that address.
- **Arrival and Departure facts** (Ancestry) and immigration/naturalization: ports and years. A port of departure says something about the route (Queenstown, Liverpool, Hamburg, Bremen, Naples, Rotterdam).
- **Odd place strings.** Clerks wrote what they heard: "Castlebarr", "Mayo Co Ireland", a German village spelt three ways. Test each reading against the period and the migration patterns, then write the reasoning with `probable` or `speculative`.
- **Estimated dates** (`~1890`, ABT/EST) and round numbers: often a later guess from an age in a census. A 90-year gap between parent and child is a data-entry slip, not a fact.
- **Renamed and changed places.** Towns renamed, villages absorbed into cities, counties split, whole countries redrawn (Austria-Hungary, the Russian Empire, Poland, the Ottoman Empire). Look up old/new pairs (logainm.ie for Irish townlands; Meyers Gazetteer for German places; Nişanyan Map for Turkey; the Greek Pandektis database).
- **Turkish e-Devlet imports**: register places, volume/household numbers and dates on 1 July have their own meaning: a person born abroad and registered in a Turkish village points to that village's settlement history; surnames date from the 1934 Surname Law; `01/07/YYYY` means only the year was known.

## 8. The world-events spine

The story cross-cuts family moments with what was happening in the country and the world. Build a list of 10-20 events inside the family's years in `dossier.world`, each with a date, a scope (`world`, `country`, `region`) and a source. Prefer events that touched the family's places (a flood reaching the town, a factory opening or closing, a war that drafted the sons, a law that changed who could come in) over generic headlines. Check exact dates; they appear on screen.

## 9. Splitting work across subagents

For more than about six places, give each cluster of nearby places to a subagent so the research runs in parallel and the main context stays small. Brief each one with:

- the places (as written), their coordinates or QIDs if known, and the year windows (no personal names);
- the ten questions, the search order and the query advice from this file (point it to this file's path);
- the output: claims, places and sources in the dossier format from `data-formats.md`, plus open questions and image candidates (Commons titles with licenses);
- the rules: places and periods only in queries, cite pages, grade confidence, don't evade blocks.

Merge the results into one `dossier.json`, de-duplicate sources, and re-check the claims the story will lean on.

## 10. Done when

- every target place is resolved (or explained as unresolvable);
- every family place has at least three claims, and every move has its why, when and how;
- 10-20 dated world/country events are on the spine;
- each claim the story will use has a source, and anything weaker than `documented` is phrased as such in the narration;
- there are image candidates for most scenes;
- `render_report.py` runs without "claims without a source" warnings.
