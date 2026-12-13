# Family Migration Story

**Give Claude your family tree. It researches every place your ancestors lived, in the years they lived there, writes a report with real sources, and makes a narrated map video of how your family got from there to here.**

`family-migration-story` is a skill and plugin for [Claude Code](https://code.claude.com). It reads a GEDCOM file exported from **Ancestry** (or FamilySearch, MyHeritage, Family Tree Maker, RootsMagic, Gramps), a typed list of names and places, or a Turkish e-Devlet PDF.

This is an English-first fork of [f/family-migration-story](https://github.com/f/family-migration-story), which was built for Turkish family trees. What changed is listed [at the end](#what-this-fork-changed).

![From the example video: Patrick's crossing from Queenstown to New York, 1907](docs/example-route.gif)

<sub>Everything on this page comes from the made-up "Sample family" that ships with the skill. The people are invented; the places, dates, photos and sources are real.</sub>

---

## Contents

- [What you get](#what-you-get)
- [Before you start: what you need](#before-you-start-what-you-need)
- [Step 1: Install the tools](#step-1-install-the-tools)
- [Step 2: Install the plugin](#step-2-install-the-plugin)
- [Step 3: Export your tree from Ancestry](#step-3-export-your-tree-from-ancestry)
- [Step 4: Set up a folder for your family](#step-4-set-up-a-folder-for-your-family)
- [Step 5: Ask Claude](#step-5-ask-claude)
- [Step 6: What happens next](#step-6-what-happens-next)
- [Step 7: Find your files](#step-7-find-your-files)
- [Optional: test your setup with the example family](#optional-test-your-setup-with-the-example-family)
- [Exporting from other sites](#exporting-from-other-sites)
- [Troubleshooting](#troubleshooting)
- [Privacy](#privacy) · [Limits](#limits) · [What this fork changed](#what-this-fork-changed) · [License](#license)

---

## What you get

1. **A research file** (`research/dossier.json`). Every place in your tree is researched for the years your family was there: censuses, old newspapers, government reports, county histories, academic papers, digitised books. Every finding is written down with its source and a confidence grade.
2. **A report** (`report.html`) you open in any browser:
   - where your ancestry comes from, by place (for example 50% Hazard, Kentucky; 25% Castlebar, Ireland; 25% Dayton, Ohio)
   - everyone in the tree, generation by generation
   - each place then and now, with what was happening there
   - one timeline that mixes family events with world events
   - open questions, and where the answers probably are
   - a bibliography with links
3. **A narrated map video** (`video/out/*.mp4`), made with [Remotion](https://www.remotion.dev):
   - your father's and mother's sides told together in time order, cutting between them ("Meanwhile, in coal country…")
   - journeys drawn on the map, with period photos from Wikimedia Commons
   - the world events that moved your family: wars, floods, laws, factories opening and mines closing
   - narration generated **on your own computer** with [Piper](https://github.com/OHF-Voice/piper1-gpl), a free, open-source voice

![Example report: ancestry mix, people and places](docs/example-report.jpg)

### How sure is each fact?

Every finding gets a grade, and the narration's wording follows it, so the video never passes off a family story as documented fact:

| Grade | What it means | How the video says it |
|---|---|---|
| documented | A record or solid scholarship says so | Plainly |
| probable | Strong evidence points to it | "most likely", "the records point to" |
| tradition | The family or local memory says so, no record found | "the family says" |
| speculative | A reasonable guess | "perhaps", "it may have been" |

---

## Before you start: what you need

| What | Why | Cost |
|---|---|---|
| A Claude **Pro, Max, Team or Enterprise** plan (or an Anthropic API account) | Claude Code needs one; the free plan does not include it | Paid |
| A Windows 10/11, macOS or Linux computer with about **5 GB free** disk | Voice models, the map renderer and the video | Free |
| Your tree on Ancestry (or another site) | Only the tree's **owner** can export it from Ancestry; an Ancestry subscription is **not** needed to export | Free |
| 30 minutes to a couple of hours | Research on a big tree takes a while; Claude works on its own and checks in with you | |

You do **not** need to know how to code. You type requests in plain English; Claude runs the commands.

---

## Step 1: Install the tools

You need six things: Claude Code, Git, Node.js, Python, ffmpeg and uv. Install them once.

### On Windows

1. Open **PowerShell** (press the Windows key, type `PowerShell`, press Enter).
2. Paste these lines one at a time and press Enter after each. Say yes to any prompts.

   ```powershell
   winget install --id Git.Git -e
   winget install --id OpenJS.NodeJS.LTS -e
   winget install --id Python.Python.3.12 -e
   winget install --id Gyan.FFmpeg -e
   winget install --id astral-sh.uv -e
   irm https://claude.ai/install.ps1 | iex
   ```

   Git for Windows matters: it installs **Git Bash**, which Claude Code and this skill's scripts use.
3. **Close PowerShell and open a new one** so it picks up the new programs.
4. Check that everything is there. Each line should print a version number:

   ```powershell
   claude --version
   git --version
   node --version
   python --version
   ffmpeg -version
   uv --version
   ```

   If `claude` is "not recognized", see [Claude Code's install troubleshooting](https://code.claude.com/docs/en/troubleshoot-install.md).

### On a Mac

1. Open **Terminal** (Cmd+Space, type `Terminal`, Enter).
2. If you don't have [Homebrew](https://brew.sh), install it first by following the one-line command on brew.sh.
3. Then:

   ```bash
   brew install git node python ffmpeg uv
   curl -fsSL https://claude.ai/install.sh | bash
   ```
4. Open a new Terminal window and check: `claude --version`, `node --version`, `python3 --version`, `ffmpeg -version`, `uv --version`.

### On Linux

Install `git`, `nodejs` (20 or newer), `python3`, `ffmpeg` with your package manager, `uv` from [docs.astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/), and Claude Code with `curl -fsSL https://claude.ai/install.sh | bash`.

### Sign in to Claude Code

Type `claude` and press Enter. The first time, it opens your browser to sign in with your Claude account. When it shows a prompt box, you're in. Type `/exit` to leave for now.

---

## Step 2: Install the plugin

In PowerShell or Terminal, run these two commands:

```bash
claude plugin marketplace add saedarm/fms
```

```bash
claude plugin install family-migration-story@family-migration-story
```

That's it. To get updates later:

```bash
claude plugin update family-migration-story@family-migration-story
```

(Alternative if you prefer not to use the plugin system: `git clone https://github.com/saedarm/fms.git` and copy the folder `fms/skills/family-migration-story` into `~/.claude/skills/`, which is `C:\Users\<you>\.claude\skills\` on Windows.)

---

## Step 3: Export your tree from Ancestry

Ancestry calls the export a **GEDCOM file**. It's a plain-text copy of your tree: names, dates, places and facts. Photos are not included, and exporting does not change or delete anything on Ancestry.

1. Go to [ancestry.com](https://www.ancestry.com) **on a computer** (not the phone app) and sign in.
2. Click the **Trees** tab at the top and pick your tree.
3. In the toolbar on the left of the tree, click **More** (the three dots) and choose **Tree Settings**.
   (On some layouts the tree name at the top left has a small arrow; click it and choose **Tree Settings**.)
4. On the right side of the Tree Settings page, under **Manage your tree**, click **Export tree**.
5. Click **Export**. The button spins and says **Generating a GEDCOM file**. This can take a few minutes for a big tree.
6. When it stops, click **Download Your GEDCOM File**. It saves to your **Downloads** folder.
7. The download is a **.zip** file. Unzip it:
   - **Windows:** right-click the zip → **Extract All…** → **Extract**.
   - **Mac:** double-click the zip.

   Inside is a file ending in **`.ged`** (for example `Sample Family Tree.ged`). That's the one you need.

**Important:** don't press **Delete tree** on that page. Export makes a copy; delete throws the tree away.

If the export stays on "Generating" for more than ten minutes, refresh the page and click the button again; if it keeps happening, clear your browser's cache and cookies. If you get "This site can't be reached", rename the tree to remove special characters (like `&` or `/`) and try again. Only the tree's owner can export it; if someone shared their tree with you, ask them to export it and send you the file.

Source: [Ancestry Support: Uploading and Downloading Trees](https://help-redir.ancestry.com/hc/en-ca/articles/53933352542867-Uploading-and-Downloading-Trees).

---

## Step 4: Set up a folder for your family

1. Make a new folder, for example `Documents\family-story` (Windows) or `~/Documents/family-story` (Mac).
2. Put your **`.ged`** file in it. Renaming it to `family.ged` makes typing easier, but isn't required.
3. Open a terminal **in that folder**:
   - **Windows:** open the folder in File Explorer, click the address bar, type `powershell`, press Enter.
   - **Mac:** in Terminal, type `cd ` (with a space), drag the folder onto the Terminal window, press Enter.
4. Start Claude Code. For the best research, use the strongest model and effort setting your plan offers:

   ```bash
   claude --model claude-opus-5-5 --effort xhigh
   ```

   Plain `claude` also works; it will just do shallower research. The skill asks for Opus 5.5 at xhigh effort by itself when it runs, and falls back to your session's model if your plan doesn't have it.

---

## Step 5: Ask Claude

Type what you want in plain English. Some examples:

- *"Here's my Ancestry export, family.ged. I'm Jordan Sample. Research where my family came from and make a report with real sources and a narrated map video."*
- *"Research my tree in family.ged and write the report. No video for now."*
- *"My mom's side came from somewhere in eastern Kentucky in the 50s and my dad's side from Ireland. Make a video that tells both sides together, in time order, and mentions what was happening in the world."*
- *"I don't have a GEDCOM. My great-grandparents were Patrick (born 1888, Castlebar, Ireland) and Bridget (born about 1890, same town); they came to Dayton, Ohio around 1910…"* (a typed list works too)

**Tell Claude who you are in the tree** ("I'm Jordan Sample"). Ancestry trees often contain hundreds of cousins and in-laws; the skill keeps you and your direct ancestors and leaves the rest out. If you don't say, it guesses the person with the most recorded ancestors and asks you to confirm.

**Share the family stories.** Claude will ask once whether there are stories the records won't have: who came on which ship, why someone left, the flood grandma talked about. Those make the best scenes. They're always narrated as "the family says…" unless a record backs them up.

You can also start the skill directly by typing `/family-migration-story`.

---

## Step 6: What happens next

Claude works through five stages. Each stage saves files, so if you stop (or your laptop sleeps) you can say "pick up where we left off" later.

| Stage | What happens | What Claude asks you |
|---|---|---|
| 0. Intake | Reads your GEDCOM, keeps you and your direct ancestors, checks the dates. Census and Arrival/Departure facts from Ancestry become places to research. | "Is this you?" and "Any family stories?" |
| 1. Research | For every place, in the years your family lived there: who lived there, what the work was, what disasters, wars and laws hit it, why people left and where they went. 10-20 world events go on the timeline. | Nothing, usually; it works on its own for a while |
| 2. Report | Builds `report.html` and shows you the most surprising findings. | "Is anything wrong or missing?" |
| 3. Story | Writes the video script: one timeline, both sides of the family, chapter cards. | Shows you the scene outline before recording |
| 4. Video | Records the narration on your computer, listens back to every line with speech recognition to catch garbled words, draws the map, renders the video. | Nothing; then it sends you the video |

**How long?** Research is the slow part: roughly 10-40 minutes for a tree of 10-30 people. Rendering a 3-4 minute video takes a few minutes on a recent laptop. The first video run also downloads the voice and the renderer (about 1 GB).

**Nothing gets sent anywhere with your family's names in it.** See [Privacy](#privacy).

---

## Step 7: Find your files

Everything ends up in the folder you made:

```text
family-story/
  family.ged                 your export (unchanged)
  familytree.json            your tree, cleaned up
  research/dossier.json      every finding, with sources
  report.html                <- open this in your browser
  video/out/<name>.mp4       <- the video, 1080p (for a TV or computer)
  video/out/<name>-720p.mp4  <- smaller copy, good for texting or email
```

Want changes? Just ask: "make it shorter", "use a female voice", "add more about the 1913 flood", "my great-grandmother's name is spelled Brigid". Claude re-records only the lines that changed.

---

## Optional: test your setup with the example family

The skill ships with a made-up family (Castlebar, Ireland → Queenstown → Ellis Island → Dayton, Ohio; and Hazard, Kentucky → Dayton). The easiest test is to ask Claude:

> *"Render the family-migration-story example video so I can check my setup."*

Or run it yourself in Git Bash (Windows) or Terminal (Mac), where `SKILL` is the skill folder (ask Claude "where is the family-migration-story skill folder?" if you installed the plugin):

```bash
SKILL=~/.claude/skills/family-migration-story
bash $SKILL/scripts/new_project.sh ~/fms-demo/video && cd ~/fms-demo/video
cp $SKILL/assets/example/video-data/*.json src/data/
python3 -I $SKILL/scripts/research/commons_fetch.py $SKILL/assets/example/images.tsv public/img src/data/credits.json
bash $SKILL/scripts/setup_tts.sh
npm run geo && npm run vo && npm run check && npm run render
```

(On Windows use `python` instead of `python3` if `python3` isn't found.) The result is `~/fms-demo/video/out/master.mp4`, about 3 minutes 45 seconds.

| | |
|---|---|
| ![1888, Castlebar](docs/example-castlebar.jpg) | ![1913, the Dayton flood](docs/example-flood.jpg) |
| **1888 · A county emptying out.** The story opens in Castlebar, County Mayo, with a Robert French photograph and the county's population collapse. | **1913 · The water comes.** The Great Miami River breaks Dayton's levees two years after Patrick and Bridget marry there. |
| ![1950-1956, north on the highway](docs/example-highway.jpg) | ![1888-today, the whole family](docs/example-all.jpg) |
| **1950-1956 · North on the highway.** The mother's side follows US 23 and US 27 out of the Kentucky coalfields. | **1888-today · One map, one family.** Every route and the ancestry mix together. |

Watch the full example: [example-720p.mp4](docs/example-720p.mp4) (with sound).

The example's files are a good model of what Claude produces: [`family.ged`](skills/family-migration-story/assets/example/family.ged) (an Ancestry-style export), [`dossier.json`](skills/family-migration-story/assets/example/dossier.json) (the research, with 15 real sources) and [`story.json`](skills/family-migration-story/assets/example/video-data/story.json) (the script).

---

## Exporting from other sites

| Site or program | How to get a GEDCOM |
|---|---|
| **FamilySearch** | FamilySearch's [Download your family tree](https://www.familysearch.org/innovate/export) page exports up to 8 generations as GEDCOM 7, which this skill reads. |
| **MyHeritage** | Use **Export to GEDCOM** from the tree management page (MyHeritage's help centre, search "export GEDCOM", has the current steps). |
| **Family Tree Maker, RootsMagic, Legacy, Gramps** | File → Export → GEDCOM. |
| **No digital tree** | Type the names, years and places into the chat, or attach a photo of a handwritten tree or a spreadsheet. Claude builds the file for you. |
| **Turkish e-Devlet** | turkiye.gov.tr → "Alt-Üst Soy Bilgisi Sorgulama" → download the PDF and attach it. Turkish narration needs `setup_tts.sh --turkish`. |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Ancestry export stuck on "Generating" | Refresh and click again after 10 minutes; clear cache and cookies if it repeats. |
| Claude picked the wrong person as "you" | Tell it: "I'm the Jordan born in 1995". It re-imports with the right person. |
| A lot of people are missing | By design the skill keeps only you and your direct ancestors. Say "include everyone in the tree" to keep all. |
| `claude` not recognized (Windows) | Close and reopen PowerShell. Still broken: [install troubleshooting](https://code.claude.com/docs/en/troubleshoot-install.md). |
| "bash not found" or scripts fail on Windows | Install Git for Windows (`winget install --id Git.Git -e`) and restart Claude Code. |
| `python3` not found on Windows | Windows calls it `python` (or `py -3`). Claude adapts; if you're typing commands yourself, use `python`. |
| "no speech venv" | Run the voice setup once: ask Claude to "run setup_tts.sh", or `bash <skill folder>/scripts/setup_tts.sh` in Git Bash/Terminal. |
| A name is mispronounced | Tell Claude: "it's pronounced KASS-ul-bar". It respells the line for the voice and keeps the real spelling on screen. |
| Not enough disk space | Keep about 5 GB free. The voice model, Whisper and the renderer download on first use. |
| Some archive "refused access" | Some sites (Library of Congress, Chronicling America) block automated tools. Claude gives you the links to open in your browser instead. |

---

## Privacy

Family trees hold names, birthdays and places of real people, some still living. The skill handles them like this:

- **No names in searches.** Every web search, archive query and image search contains only places, years and topics ("Dayton flood 1913"), never a person's name.
- **The voice is made on your computer.** Narration (Piper, or macOS voices) and the listening check (faster-whisper) run locally. Your family's story is not sent to a voice service.
- **Your files stay on your computer.** The report and video are local files. Nothing is uploaded unless you ask.
- **Searching records by name is opt-in.** Census sheets, passenger lists, Find a Grave and similar searches need a person's name. Claude only does them if you explicitly say yes, one search at a time.

Your tree is processed by Claude as part of your conversation with it. The rules above keep it from going anywhere else (search engines, archives, voice services).

---

## Limits

- This is a research assistant, not a certified genealogy. Check important findings against the sources listed in the report.
- Some archives (Library of Congress, Chronicling America, Gallica) block automated access. The skill gives you links to open in your browser.
- Map borders are today's borders, and US state lines aren't drawn (country borders, coasts and labels are). Dotted routes are representative: if the family's exact route isn't documented, the narration says so.
- The research is as good as the places in your tree. "USA" alone gives Claude little to work with; "Dayton, Montgomery, Ohio, USA" gives it a lot.

---

## What this fork changed

Compared with [f/family-migration-story](https://github.com/f/family-migration-story):

- **English first.** This README, the plugin description, the example family, the default video language and the research guides are written for English speakers and American, Irish, British and European family history. Turkish still works (e-Devlet PDFs, yazgi-tts voice).
- **Ancestry-ready GEDCOM import.** Keeps census Residence facts and Ancestry's Arrival/Departure and military facts; fixes facts whose date came before their place (they were being attached to the wrong record); picks the right subject and trims cousins and in-laws; `--find` and `--subject "<name>"` to choose who the story is about.
- **Windows support.** Scripts converted from zsh to bash (they run in Git Bash), and the speech tools are found in Windows' venv layout.
- **Piper voice.** A free local voice for English and about 40 other languages on Windows, Mac and Linux (the original used macOS-only `say` for non-Turkish narration). `npm run asr` checks the narration.
- **US, Irish and European archives** added to the research guide and to `archives.py --links us,ie,uk,eu`: Chronicling America, NARA, IPUMS NHGIS, the Irish 1901/1911 census, Griffith's Valuation, Antenati, Polish State Archives, and more.
- **New example family** (fictional) from County Mayo and eastern Kentucky to Dayton, Ohio, with an Ancestry-style GEDCOM, 15 real sources and a rendered video.

---

## Folder layout

```text
.claude-plugin/          plugin and marketplace definition
skills/family-migration-story/
  SKILL.md               the workflow (instructions Claude reads)
  references/            research playbook, archives by region, story and video guides, data formats
  scripts/               GEDCOM and e-Devlet import, tree tools, research tools, report, setup, delivery
  assets/template/       Remotion video project template (Piper/yazgi/say voices, Whisper check)
  assets/example/        the fictional Sample family
evals/                   two test scenarios for `claude plugin eval`
docs/                    images and the example video on this page
```

## Contributing

Issues and pull requests are welcome, especially archive sources for more regions (`references/archives-by-region.md`) and GEDCOM quirks from other genealogy sites. Never add real family data; examples must be made up.

## License

The code is [MIT](LICENSE), originally by Fatih Kadir Akın. Third-party pieces have their own licenses:

- **Remotion** is free for individuals and small teams; larger companies need a company license ([remotion.dev/license](https://www.remotion.dev/license)).
- **Piper** (piper-tts) is GPL-3.0 and its voices have their own licenses (listed on each voice's model card); it runs as a separate program and isn't bundled here. **yazgi-tts-1** is Apache-2.0, **faster-whisper** is MIT. **Natural Earth** map data is public domain.
- **Wikimedia Commons images** keep their own licenses; every video shows each image's author and license on screen and in the closing credits. The example images on this page are public domain or "no known restrictions": Robert French / National Library of Ireland (Castlebar, Queenstown), George Grantham Bain Collection (Ellis Island), William F. Cappel (Dayton, 1913), Marion Post Wolcott / FSA (Hazard, 1940).
