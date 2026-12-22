from sqlstudy.task_ids import OLD_TO_NEW, ORDER, base_id, normalize_task_filter, task_sort_key


def test_mapping_is_a_bijection_onto_the_article_order():
    assert sorted(OLD_TO_NEW) == [f"T{n:02}" for n in range(1, 13)]
    # C1-C4 (control queries) were added after the renaming and have no T identifier
    assert sorted(OLD_TO_NEW.values()) == sorted(o for o in ORDER if not o.startswith("C"))
    assert len(set(ORDER)) == 16


def test_sort_key_follows_the_article_order():
    names = ["H1_high", "E2_low", "M4_low", "E1_high", "E1_low", "H1_low"]
    assert sorted(names, key=task_sort_key) == ["E1_low", "E1_high", "E2_low", "M4_low", "H1_low", "H1_high"]
    assert base_id("M2_high") == "M2"


def test_filter_accepts_new_and_old_identifiers():
    assert normalize_task_filter("m2") == "M2"
    assert normalize_task_filter("m2_HIGH") == "M2_high"
    assert normalize_task_filter("T10") == normalize_task_filter("10") == normalize_task_filter("t10") == "M2"
    assert normalize_task_filter("T05_low") == "H1_low"
