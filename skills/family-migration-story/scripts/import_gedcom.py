# Convert a GEDCOM 5.5/5.5.1/7 file (exported by Ancestry, MyHeritage, FamilySearch, Gramps, RootsMagic, ...)
# into familytree.json.
#
# usage: python3 -I import_gedcom.py family.ged familytree.json [--subject @I12@ | --subject "Jordan Sample"] [--all]
#        python3 -I import_gedcom.py family.ged --find "Sample"        # list matching people and their xrefs
#
# --subject  the person the story is about (xref or part of the name). Default: the person with the most
#            recorded ancestors (usually the tree's home person); the choice is printed, so check it.
# --all      keep everyone. Default: keep the subject and their direct ancestors only (an Ancestry tree often
#            holds hundreds of cousins and in-laws that the story does not need).
#
# Kept: names, sex, birth/death/marriage date+place, parents, notes, and the facts that place a person
# somewhere: residence (Ancestry stores census records as Residence), census, immigration, emigration,
# naturalization, Ancestry's Arrival/Departure, military service.
import json, os, re, sys
from datetime import date

MONTHS = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}
# level-1 tags that put a person in a place at a time -> residence type in familytree.json
PLACE_TAGS = {"RESI": "resi", "CENS": "census", "EMIG": "emig", "IMMI": "immi", "NATU": "natu", "_MILT": "military"}
EVEN_TYPES = {"arrival": "immi", "immigration": "immi", "departure": "emig", "emigration": "emig", "residence": "resi",
              "census": "census", "military": "military", "military service": "military", "naturalization": "natu"}


def parse_date(s):
    """GEDCOM date -> 'YYYY', 'YYYY-MM-DD', '~YYYY' (ABT/EST/CAL/BEF/AFT) or 'YYYY/YYYY' (BET..AND / FROM..TO)."""
    if not s:
        return None
    s = s.upper().strip()
    m = re.match(r"(?:BET|FROM)\s+(.*?)\s+(?:AND|TO)\s+(.*)", s)
    if m:
        a, b = parse_date(m.group(1)), parse_date(m.group(2))
        return f"{(a or '').lstrip('~')[:4]}/{(b or '').lstrip('~')[:4]}"
    approx = bool(re.match(r"(ABT|EST|CAL|BEF|AFT)\b", s))
    s = re.sub(r"^(ABT|EST|CAL|BEF|AFT|FROM|TO|INT)\.?\s+", "", s)
    parts = s.split()
    y = next((p for p in reversed(parts) if re.fullmatch(r"\d{3,4}", p)), None)
    if not y:
        return None
    out = y
    if len(parts) == 3 and parts[1][:3] in MONTHS and parts[0].isdigit():
        out = f"{y}-{MONTHS[parts[1][:3]]:02d}-{int(parts[0]):02d}"
    return ("~" if approx else "") + out


def records(lines):
    """Yield the lines of each level-0 record."""
    block = []
    for ln in lines:
        if ln.startswith("0 ") and block:
            yield block
            block = []
        block.append(ln)
    if block:
        yield block


def parse(src):
    raw = open(src, encoding="utf-8-sig", errors="replace").read().splitlines()
    lines = [l.strip() for l in raw if l.strip()]
    indi, fams = {}, {}
    for blk in records(lines):
        m = re.match(r"0 (@[^@]+@) (INDI|FAM)\b", blk[0])
        if not m:
            continue
        xref, kind = m.groups()
        rec, ctx, cur = {"xref": xref, "notes": [], "residences": []}, [], None
        for ln in blk[1:]:
            mm = re.match(r"(\d+) (\S+)(?: (.*))?", ln)
            if not mm:
                continue
            lvl, tag, val = int(mm.group(1)), mm.group(2), (mm.group(3) or "").strip()
            ctx = ctx[: lvl - 1] + [tag]
            path = ".".join(ctx)
            if lvl == 1:
                cur = None
            if kind == "INDI":
                if lvl == 1 and tag in PLACE_TAGS:
                    cur = {"type": PLACE_TAGS[tag]}
                    rec["residences"].append(cur)
                elif lvl == 1 and tag == "EVEN":
                    cur = {"type": "event", "label": val or None}
                    rec["residences"].append(cur)
                elif cur is not None and lvl == 2 and tag == "TYPE":
                    cur["label"] = val
                    cur["type"] = EVEN_TYPES.get(val.lower(), cur["type"])
                elif cur is not None and lvl == 2 and tag == "DATE":
                    cur["date"] = parse_date(val)
                elif cur is not None and lvl == 2 and tag == "PLAC":
                    cur["place"] = val
                elif path == "NAME" and "name" not in rec:
                    rec["name"] = val
                elif path == "NAME.GIVN" and "given" not in rec:
                    rec["given"] = val
                elif path == "NAME.SURN" and "surname" not in rec:
                    rec["surname"] = val
                elif path == "SEX":
                    rec["sex"] = val[:1]
                elif path in ("BIRT.DATE", "DEAT.DATE", "BIRT.PLAC", "DEAT.PLAC") and path not in rec:
                    rec[path] = val
                elif tag == "DEAT" and lvl == 1:
                    rec["dead"] = val.upper() != "N"
                elif path == "FAMC":
                    rec.setdefault("famc", []).append(val)
                elif path in ("NOTE", "NOTE.CONT", "NOTE.CONC") and not val.startswith("@"):
                    if path == "NOTE.CONC" and rec["notes"]:
                        rec["notes"][-1] += val
                    elif val:
                        rec["notes"].append(val)
            else:
                if path in ("HUSB", "WIFE"):
                    rec[path.lower()] = val
                elif path == "CHIL":
                    rec.setdefault("chil", []).append(val)
                elif path in ("MARR.DATE", "MARR.PLAC"):
                    rec[path] = val
        # an event with no place says nothing about where the family was; an "event" without a known type is noise
        rec["residences"] = [r for r in rec["residences"] if r.get("place") and r["type"] != "event"]
        (indi if kind == "INDI" else fams)[xref] = rec
    return indi, fams


def full_name(r):
    given, surname = r.get("given"), r.get("surname")
    if not given and r.get("name"):
        nm = re.match(r"([^/]*)/?([^/]*)/?", r["name"])
        given, surname = nm.group(1).strip() or None, nm.group(2).strip() or None
    return given, surname


def main(a):
    src = a[0]
    indi, fams = parse(src)
    names = {x: " ".join(p for p in full_name(r) if p) for x, r in indi.items()}
    born = {x: (parse_date(r.get("BIRT.DATE")) or "").lstrip("~") for x, r in indi.items()}
    if "--find" in a:
        q = a[a.index("--find") + 1].lower()
        for x, n in names.items():
            if q in n.lower():
                print(f"{x:12s} {born[x][:4] or '?':>4s}  {n}")
        return
    out = a[1]
    parents = {}
    for x, r in indi.items():
        f = m = None
        for fc in r.get("famc", []):
            fam = fams.get(fc, {})
            f, m = f or fam.get("husb"), m or fam.get("wife")
        parents[x] = (f if f in indi else None, m if m in indi else None)

    want = a[a.index("--subject") + 1] if "--subject" in a else None
    if want and want in indi:
        subj = want
    elif want:
        hits = [x for x, n in names.items() if want.lower() in n.lower()]
        if len(hits) != 1:
            print(f"--subject {want!r} matches {len(hits)} people; use an xref:" if hits else f"--subject {want!r}: no match")
            for x in hits[:30]:
                print(f"  {x:12s} {born[x][:4] or '?':>4s}  {names[x]}")
            sys.exit(2)
        subj = hits[0]
    else:  # the person with the most recorded ancestors (usually the tree's home person); ties: the youngest
        def n_anc(x):
            seen, todo = set(), [x]
            while todo:
                for q in parents[todo.pop()]:
                    if q and q not in seen:
                        seen.add(q)
                        todo.append(q)
            return len(seen)
        depth = {x: n_anc(x) for x in indi}
        subj = max(indi, key=lambda x: (depth[x], born[x]))

    keep = set(indi)
    if "--all" not in a:
        keep, todo = {subj}, [subj]
        while todo:
            for q in parents[todo.pop()]:
                if q and q not in keep:
                    keep.add(q)
                    todo.append(q)

    ids = {x: "p" + re.sub(r"\W", "", x) for x in indi}
    people = []
    for x, r in indi.items():
        if x not in keep:
            continue
        given, surname = full_name(r)
        f, m = parents[x]
        dead = r.get("dead") or r.get("DEAT.DATE")
        people.append({
            "id": ids[x], "given": given, "surname": surname, "sex": {"M": "M", "F": "F"}.get(r.get("sex")),
            "birth": {"date": parse_date(r.get("BIRT.DATE")), "place": r.get("BIRT.PLAC")},
            "death": {"date": parse_date(r.get("DEAT.DATE")), "place": r.get("DEAT.PLAC")} if dead else None,
            "living": not dead,
            "father": ids[f] if f in keep else None, "mother": ids[m] if m in keep else None,
            "residences": r["residences"],
            "notes": " ".join(r["notes"]) or None,
        })
    events = []
    for fam in fams.values():
        pair = [k for k in (fam.get("husb"), fam.get("wife")) if k in keep]
        if pair and (fam.get("MARR.DATE") or fam.get("MARR.PLAC")) and (len(pair) == 2 or "--all" in a):
            events.append({"type": "marriage", "people": [ids[k] for k in pair],
                           "date": parse_date(fam.get("MARR.DATE")), "place": fam.get("MARR.PLAC")})
    tree = {"subject": ids[subj], "source": {"type": "GEDCOM", "file": os.path.basename(src), "imported": date.today().isoformat()},
            "people": people, "events": events, "oral_history": [], "review": []}
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(tree, fh, ensure_ascii=False, indent=1)
    nres = sum(len(p["residences"]) for p in people)
    scope = "everyone" if "--all" in a else f"subject + direct ancestors, {len(indi) - len(people)} others left out"
    print(f"subject: {names[subj]} ({subj}, born {born[subj] or '?'})  <- check this is the right person")
    print(f"{len(people)} people ({scope}), {len(events)} marriages, {nres} residence/census/migration facts -> {out}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("usage: import_gedcom.py family.ged familytree.json [--subject @I1@|NAME] [--all]\n"
                 "       import_gedcom.py family.ged --find NAME")
    main(sys.argv[1:])
