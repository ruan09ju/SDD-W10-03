"""0A 負責：資料存取層（repository.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：sample_db 裡有 1 號雨傘（圖書館）、2 號水壺（餐廳）、3 號雨傘（教室）。
"""
import pytest

import repository


# ---------------- 範例（老師提供）----------------
def test_add_item_returns_new_id(db):
    assert repository.add_item(db, "雨傘", "圖書館", "黑傘") == 1


def test_get_item_not_found_returns_none(db):
    assert repository.get_item(db, 99) is None


# ---------------- 第一輪：請從這裡開始加 ----------------
@pytest.mark.parametrize(
    "category, location, expected_ids",
    [
        (None, None, [1, 2, 3]),        # 不限條件：全部待認領，依編號排序
        ("雨傘", "教室", [3]),            # 兩個條件同時成立（AND）
        ("學生證", None, []),             # 沒有這類物品：空 list
    ],
    ids=["no_filter", "category_and_location", "no_match"],
)
def test_find_items_filter_combinations(sample_db, category, location, expected_ids):
    items = repository.find_items(sample_db, category=category, location=location)
    assert [it["id"] for it in items] == expected_ids


def test_find_items_no_match_returns_empty_list(sample_db):
    assert repository.find_items(sample_db, category="學生證") == []


def test_find_items_excludes_claimed_items(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    items = repository.find_items(sample_db, category="雨傘")
    assert [it["id"] for it in items] == [3]


def test_mark_claimed_nonexistent_item_returns_false(sample_db):
    assert repository.mark_claimed(sample_db, 99, "王小明") is False


def test_mark_claimed_nonexistent_item_changes_nothing(sample_db):
    repository.mark_claimed(sample_db, 99, "王小明")
    items = repository.find_items(sample_db)
    assert [it["id"] for it in items] == [1, 2, 3]
    assert repository.get_item(sample_db, 99) is None

# ---------------- 第二輪：邊界與錯誤情況 ----------------
def test_w12_category_stats_after_claim(sample_db):
    repository.mark_claimed(sample_db, 1, "小明")
    stats = {s["類別"]: s for s in repository.category_stats(sample_db)}
    assert stats["雨傘"]["總件數"] == 2
    assert stats["雨傘"]["已認領"] == 1
    assert stats["雨傘"]["待認領"] == 2