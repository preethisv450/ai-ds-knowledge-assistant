from src.data.cross_links import (LINKS_PATH, find_links, load_links, normalise, phrases,
                                  shared_concepts)

PAD = " filler words to make this page long enough to count here"
SUBJECTS = [
    {"code": "OS1", "modules": [{"id": "OS1-M1", "title": "Deadlocks",
                                 "topics": ["Deadlock Prevention", "Page Tables"]}]},
    {"code": "DB1", "modules": [{"id": "DB1-M1", "title": "Transactions", "topics": ["Lock Based Protocols"]}]},
]
NOTES = {
    ("OS1-M1", "os.pdf"): ["Deadlock prevention" + PAD, "deadlock prevention again" + PAD,
                           "a page table" + PAD, "page tables" + PAD],
    ("DB1-M1", "db.pdf"): ["short", "locking" + PAD, "Deadlock prevention protocols" + PAD,
                           "the new page table" + PAD],
}


def test_plurals_and_case_are_folded():
    assert normalise("Page Tables") == normalise("page table") == "page table"
    assert normalise("Binary Search Process") == "binary search process"


def test_phrases_drop_filler_and_single_words():
    assert phrases("Introduction to Deadlock Prevention") == {"deadlock prevention": "Deadlock Prevention"}
    assert phrases("Normalization") == {}


def test_a_concept_used_in_another_subjects_notes_is_linked_to_its_page():
    links = find_links(SUBJECTS, NOTES)
    found = {x["phrase"]: x for x in links}
    assert set(found) == {"deadlock prevention", "page table"}
    link = found["deadlock prevention"]
    assert (link["home_subject"], link["used_subject"]) == ("OS1", "DB1")
    assert (link["first_file"], link["first_page"], link["pages"]) == ("db.pdf", 3, 1)


def test_rejected_pairs_are_left_out():
    links = find_links(SUBJECTS, NOTES, {("page table", "DB1")})
    assert [x["phrase"] for x in links] == ["deadlock prevention"]


def test_shared_concepts_splits_by_direction_and_respects_filters():
    links = find_links(SUBJECTS, NOTES)
    borrowed, lent = shared_concepts(links, subject="DB1")
    assert len(borrowed) == 2 and lent == []
    borrowed, lent = shared_concepts(links, subject="OS1")
    assert borrowed == [] and len(lent) == 2
    assert shared_concepts(links, subject="DB1", module="DB1-M9") == ([], [])
    assert shared_concepts(links, hidden={"OS1"}) == ([], [])
    assert len(shared_concepts(links)[1]) == 2


def test_missing_file_gives_no_links(tmp_path):
    assert load_links(tmp_path / "nope.csv") == []


def test_saved_links_always_join_two_different_subjects():
    links = load_links(LINKS_PATH)
    assert links
    assert all(x["home_subject"] != x["used_subject"] and x["pages"] > 0 for x in links)
