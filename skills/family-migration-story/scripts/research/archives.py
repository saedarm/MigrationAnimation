# Search digitised archives and libraries that offer free, keyless APIs, and print ready-made search
# links for the important archives that have no API (read those with WebFetch or the browser).
#
# usage: python3 -I archives.py "Dayton flood 1913" ["Perry County coal 1950" ...] [--n 8] [--only ia,europeana] [--links [us,ie,uk,eu,tr]]
#
#   ia         Internet Archive: digitised books, county histories, city directories, old periodicals
#   europeana  Europeana aggregate of European libraries, archives, museums (public demo key)
#   --links    also print search URLs for archives that block scripts or have no API: Chronicling America,
#              Library of Congress, NARA, Irish and UK archives, Gallica, Ottoman archives, HathiTrust, ...
#              Optionally only some regions: --links us,ie. Open them with WebFetch or the browser; do not
#              try to get around a site that refuses automated clients.
#
# Query with place + period + topic words. Never include a family member's name.
import json, re, sys, time, urllib.parse, urllib.request

UA = {"User-Agent": "family-history-research/1.0 (personal, non-commercial)"}


def fetch(url, as_json=True):
    for wait in (0, 5, 15):
        time.sleep(wait)
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40)
            return json.load(r) if as_json else r.read()
        except Exception as e:  # noqa: BLE001
            err = e
    print(f"   (request failed: {err})")
    return None


def ia(q, n):
    d = fetch("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(
        {"q": q, "fl[]": ["identifier", "title", "date", "mediatype", "language", "creator"], "rows": n, "output": "json"}, doseq=True))
    for doc in ((d or {}).get("response") or {}).get("docs", []):
        yield (str(doc.get("date", ""))[:4], doc.get("title"), doc.get("mediatype"), doc.get("language"),
               "https://archive.org/details/" + doc["identifier"])



def europeana(q, n):
    d = fetch("https://api.europeana.eu/record/v2/search.json?" + urllib.parse.urlencode(
        {"wskey": "api2demo", "query": q, "rows": n, "profile": "minimal"}))
    for it in (d or {}).get("items", []):
        yield ((it.get("year") or [""])[0], (it.get("title") or [""])[0], it.get("type"), ",".join(it.get("language", [])[:2]),
               it.get("guid", "").split("?")[0])


# (region, name): search URL. --links prints all of them; --links us,ie prints only those regions.
LINKS = {
    ("all", "Google Books"): "https://www.google.com/search?tbm=bks&q={q}",
    ("all", "HathiTrust full-text search"): "https://babel.hathitrust.org/cgi/ls?q1={q};anyall1=phrase;lmt=ft",
    ("all", "JSTOR (open content filter)"): "https://www.jstor.org/action/doBasicSearch?Query={q}",
    ("all", "Wikimedia Commons"): "https://commons.wikimedia.org/w/index.php?search={q}&title=Special:MediaSearch&type=image",
    ("all", "FamilySearch Catalog (search by PLACE: which records exist for a county or parish)"): "https://www.familysearch.org/search/catalog/results?keywords={q}",
    ("us", "Chronicling America (US newspapers 1770-1963)"): "https://www.loc.gov/collections/chronicling-america/?q={q}",
    ("us", "Library of Congress photos and maps (FSA/OWI, Detroit Publishing, Sanborn fire maps)"): "https://www.loc.gov/photos/?q={q}",
    ("us", "National Archives Catalog (NARA)"): "https://catalog.archives.gov/search?q={q}",
    ("us", "Digital Public Library of America (state and local collections)"): "https://dp.la/search?q={q}",
    ("us", "US Census Bureau historical publications (county and city tables 1790-2000)"): "https://www.census.gov/library/publications.html?q={q}",
    ("us", "Ohio Memory (Ohio History Connection)"): "https://ohiomemory.org/digital/search/searchterm/{q}",
    ("us", "ExploreUK (University of Kentucky digital library)"): "https://exploreuk.uky.edu/?q={q}",
    ("ie", "National Library of Ireland catalogue (Lawrence/French photos, maps, newspapers)"): "https://catalogue.nli.ie/Search/Results?lookfor={q}",
    ("ie", "Irish census 1901/1911 (browse by place: county, DED, townland)"): "https://www.census.nationalarchives.ie/",
    ("ie", "Placenames Database of Ireland (logainm.ie: townlands, old spellings)"): "https://www.logainm.ie/en/s?txt={q}",
    ("ie", "Irish Historical Census statistics (Vision of Britain/Ireland)"): "https://www.visionofbritain.org.uk/search?q={q}",
    ("uk", "UK National Archives, Discovery"): "https://discovery.nationalarchives.gov.uk/results/r?_q={q}",
    ("uk", "British Newspaper Archive (search free, reading paid)"): "https://www.britishnewspaperarchive.co.uk/search/results?basicsearch={q}",
    ("eu", "Europeana"): "https://www.europeana.eu/en/search?query={q}",
    ("eu", "Gallica, BnF (French press and books)"): "https://gallica.bnf.fr/services/engine/search/sru?operation=searchRetrieve&query=gallica%20all%20%22{q}%22",
    ("eu", "ANNO, Austrian newspapers (Habsburg lands)"): "https://anno.onb.ac.at/anno-suche#searchMode=simple&query={q}",
    ("eu", "Delpher (Dutch newspapers and books)"): "https://www.delpher.nl/nl/results?query={q}",
    ("eu", "Deutsche Digitale Bibliothek (German archives and newspapers)"): "https://www.deutsche-digitale-bibliothek.de/searchresults?query={q}",
    ("eu", "Polona (Polish National Library)"): "https://polona.pl/search/?query={q}",
    ("eu", "Greek press archive, National Library of Greece"): "https://efimeris.nlg.gr/",
    ("tr", "Ottoman State Archives catalogue (BOA, Devlet Arşivleri)"): "https://katalog.devletarsivleri.gov.tr/",
    ("tr", "DergiPark (Turkish journals)"): "https://dergipark.org.tr/tr/search?q={q}",
    ("tr", "YÖK Ulusal Tez Merkezi (Turkish theses)"): "https://tez.yok.gov.tr/UlusalTezMerkezi/",
    ("tr", "Nişanyan Map / Index Anatolicus (old & new village names)"): "https://www.nisanyanmap.com/?q={q}",
    ("tr", "SALT Research (Ottoman photos, maps, postcards)"): "https://archives.saltresearch.org/discover?query={q}",
}


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    n = int(opt("--n", "8"))
    only = (opt("--only") or "ia,europeana").split(",")
    skip = {opt("--n"), opt("--only"), opt("--links")}
    qs = [x for x in a if not x.startswith("--") and x not in skip]
    srcs = {"ia": ia, "europeana": europeana}
    for q in qs:
        print(f"=== {q}")
        for name in only:
            print(f" [{name}]")
            for date_, title, kind, lang, url in srcs[name](q, n) or []:
                title = re.sub(r"\s+", " ", str(title or ""))[:110]
                print(f"  - {date_ or '????'} | {title} | {kind or ''} | {lang or ''} | {url}")
            time.sleep(1)
        if "--links" in a:
            regions = opt("--links", "")
            want = set(regions.split(",")) if regions and not regions.startswith("--") and regions not in qs else None
            print(" [no-API archives: open with WebFetch or the browser]")
            for (reg, k), v in LINKS.items():
                if want is None or reg in want or reg == "all":
                    print(f"  - {k}: {v.format(q=urllib.parse.quote(q))}")


if __name__ == "__main__":
    main()
