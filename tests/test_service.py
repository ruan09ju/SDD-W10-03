"""0B 負責：商業規則層（service.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：service 的每個函式都回傳 {"ok": ..., "message": ..., "data": ...}，大多只要檢查 ["ok"]。
"""
import pytest

import service


# ---------------- 範例（老師提供）----------------
def test_report_found_normal(db):
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "王小明", True),      # 正常：認領 1 號
    (99, "王小明", False),    # 錯誤：沒有 99 號
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_report_found_missing_location_rejected(db):
    # AI 回「未知」時，handle_message 會把地點轉成 None 傳進來
    assert service.report_found(db, "雨傘", None)["ok"] is False


def test_search_without_any_condition_rejected(sample_db):
    assert service.search(sample_db, category=None, location=None)["ok"] is False


def test_search_by_category_only_returns_matching_items(sample_db):
    result = service.search(sample_db, category="雨傘", location=None)

    assert result["ok"] is True
    ids = [item["id"] for item in result["data"]["items"]]
    assert sorted(ids) == [1, 3]  # 兩把雨傘，不含 2 號水壺


def test_claim_same_item_twice_second_time_rejected(sample_db):
    first = service.claim(sample_db, 1, "王小明")
    second = service.claim(sample_db, 1, "王小明")

    assert first["ok"] is True
    assert second["ok"] is False


@pytest.mark.parametrize("claimer", [
    None,      # 沒有提供姓名
    "",        # 空字串
    "   ",     # 全空白
])
def test_claim_blank_claimer_rejected(sample_db, claimer):
    assert service.claim(sample_db, 1, claimer)["ok"] is False


@pytest.mark.parametrize("claimer", [None, "", "   "])
def test_claim_blank_claimer_keeps_item_claimable(sample_db, claimer):
    service.claim(sample_db, 1, claimer)  # 被擋下，不應改變 1 號的狀態

    # 之後用正確姓名認領，仍應成功，代表 1 號還是「待認領」
    assert service.claim(sample_db, 1, "王小明")["ok"] is True


# ---------------- 第二輪：邊界與錯誤情況 ----------------
def test_w12_count_waiting(sample_db):
    assert service.count_waiting(sample_db) == 3