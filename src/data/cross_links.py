"""Concepts from one subject that turn up in another subject's lecture notes.

The concept graph is built from syllabus headings, so it has no edge between
two subjects. These links fill that gap. Each one is a phrase that one
subject's syllabus lists (its home) and another subject's notes use. A link
says the two subjects share a concept. It does not say which to study first.

scripts/build_cross_links.py writes the file that load_links reads.
"""
import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LINKS_PATH = ROOT / "data" / "processed" / "cross_subject_links.csv"
REJECTS_PATH = ROOT / "data" / "concepts" / "cross_link_rejects.csv"
LINKS_HEADER = ["phrase", "concept", "home_subject", "home_module", "used_subject",
                "used_module", "pages", "first_file", "first_page"]

MIN_PAGE_WORDS = 10     # title slides and figure-only pages are skipped
MIN_HOME_PAGES = 2      # a phrase must really be taught in its home subject
MAX_SUBJECTS = 8        # a phrase in more subjects than this is everyday wording

_FILLER = set(
    "a an the of and or in on for to with using its their by from as at is are when how what why "
    "which that this between into over under via about other some basic simple introduction overview "
    "example examples definition types type concept concepts application applications use uses various "
    "different general part advantages disadvantages need needs importance working principle principles "
    "properties characteristics features".split())
_NOT_CONCEPTS = {
    "getting started", "self study", "case study", "case studies", "course content", "text book",
    "reference book", "e book", "real world", "real life", "real time", "an example", "first program",
    "problem solving", "further reading", "key point", "final step", "main idea"}
_BREAKS = re.compile(r"[:;,()\[\]/–—]| - |\b(?:and|using|with|of|in|for|to|from|by|on)\b", re.I)
_PUNCTUATION = re.compile(r"[:;,()\[\]–—]| - ")
_WORD = re.compile(r"[A-Za-z0-9+#*']+")


def _clean(text):
    return text.replace("\u2019", "'").replace("\ufb01", "fi").replace("\ufb02", "fl")


def _singular(word):
    word = word.lower()
    if len(word) > 3 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and re.search(r"(ss|x|ch|sh)es$", word):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def normalise(text):
    """Lower case, punctuation removed, plurals folded: the form phrases are matched in."""
    return " ".join(_singular(w) for w in _WORD.findall(_clean(text)))


def phrases(name):
    """{normalised phrase: wording as printed} for the 2 to 4 word phrases in a heading."""
    found = {}
    for part in _BREAKS.split(name) + _PUNCTUATION.split(name):
        shown = _WORD.findall(_clean(part))
        words = [_singular(w) for w in shown]
        while words and (words[0] in _FILLER or words[0].isdigit()):
            words, shown = words[1:], shown[1:]
        while words and (words[-1] in _FILLER or words[-1].isdigit()):
            words, shown = words[:-1], shown[:-1]
        if not 2 <= len(words) <= 4 or any(len(w) == 1 and w not in "cr" for w in words):
            continue
        phrase = " ".join(words)
        if phrase not in _NOT_CONCEPTS:
            found.setdefault(phrase, " ".join(shown))
    return found


def find_links(subjects, notes, rejects=frozenset()):
    """Mine the links.

    subjects  subject dicts from curriculum.json
    notes     {(module_id, file name): [page text, ...]}
    rejects   {(phrase, used subject)} a reader has ruled out
    """
    pages, per_module = {}, Counter()
    for (module, file), texts in notes.items():
        kept = [(n, f" {normalise(t)} ") for n, t in enumerate(texts, start=1)
                if len(t.split()) >= MIN_PAGE_WORDS]
        pages[(module, file)] = kept
        per_module[module] += len(kept)
    per_subject = Counter()
    for module, n in per_module.items():
        per_subject[module.rsplit("-", 1)[0]] += n

    listed_in, wording = defaultdict(set), {}
    for subject in subjects:
        if subject["code"] not in per_subject:
            continue
        for module in subject.get("modules", []):
            names = [module.get("title") or ""] + list(module.get("topics") or [])
            for section in module.get("sections") or []:
                names += [section.get("heading") or ""] + list(section.get("items") or [])
            for name in names:
                for phrase, shown in phrases(name).items():
                    listed_in[phrase].add(subject["code"])
                    wording.setdefault(phrase, shown)

    links = []
    for phrase in sorted(listed_in):
        in_module, first = Counter(), {}
        for (module, file), texts in sorted(pages.items()):
            hits = [n for n, t in texts if f" {phrase} " in t]
            if hits:
                in_module[module] += len(hits)
                first.setdefault(module, (file, hits[0]))
        in_subject = Counter()
        for module, n in in_module.items():
            in_subject[module.rsplit("-", 1)[0]] += n
        if not in_subject or len(in_subject) > MAX_SUBJECTS:
            continue
        home = max(in_subject, key=lambda s: (in_subject[s] / per_subject[s], s))
        if home not in listed_in[phrase] or in_subject[home] < MIN_HOME_PAGES:
            continue
        home_module = max((m for m in in_module if m.rsplit("-", 1)[0] == home),
                          key=lambda m: (in_module[m] / per_module[m], m))
        for module in sorted(in_module):
            used = module.rsplit("-", 1)[0]
            if used == home or (phrase, used) in rejects:
                continue
            links.append({
                "phrase": phrase, "concept": wording[phrase], "home_subject": home,
                "home_module": home_module, "used_subject": used, "used_module": module,
                "pages": in_module[module], "first_file": first[module][0],
                "first_page": first[module][1]})
    return links


def load_rejects(path=REJECTS_PATH):
    path = Path(path)
    if not path.exists():
        return frozenset()
    with open(path, newline="", encoding="utf-8-sig") as f:
        return frozenset((r["phrase"].strip(), r["used_in"].strip()) for r in csv.DictReader(f))


def load_links(path=LINKS_PATH):
    """The saved links, or [] when the file has not been built."""
    path = Path(path)
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [dict(r, pages=int(r["pages"]), first_page=int(r["first_page"]))
                for r in csv.DictReader(f)]


def shared_concepts(links, subject=None, module=None, hidden=frozenset()):
    """(borrowed, lent) for the page's side panel, most used first.

    borrowed  concepts from other subjects that this one's notes use
    lent      this subject's concepts that other subjects' notes use
    With no subject, every link is in lent and borrowed is empty.
    """
    links = [x for x in links
             if x["home_subject"] not in hidden and x["used_subject"] not in hidden]

    def merge(rows):
        merged = {}
        for x in rows:
            key = (x["phrase"], x["used_subject"])
            if key not in merged:
                merged[key] = dict(x)
            else:
                merged[key]["pages"] += x["pages"]
        return sorted(merged.values(), key=lambda x: (-x["pages"], x["concept"].lower()))

    if not subject:
        return [], merge(links)
    return (merge(x for x in links if x["used_subject"] == subject
                  and module in (None, x["used_module"])),
            merge(x for x in links if x["home_subject"] == subject
                  and module in (None, x["home_module"])))
