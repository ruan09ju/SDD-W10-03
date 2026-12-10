"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第一輪：請從這裡開始加 ----------------
# 注意：你的檔案實際叫 test_ai_parser.py（不是 test_repository.py），請貼在「第一輪」標記下方。
# 「外星飛船」「火星」是刻意放的「不在允許清單」的值，用來測「找不到」。

# 案例 1：正常情況
@pytest.mark.parametrize("field, expected", [
    ("action", "登記"),
    ("category", "雨傘"),
    ("location", "圖書館"),
    ("item_id", None),          # 原話沒有數字 → 沒有編號
])
def test_parse_reply_standard_all_fields(field, expected):
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result[field] == expected


# 案例 2：編號只從使用者原話抓，不採用 AI 給的數字
def test_parse_reply_item_id_comes_from_user_text_not_ai():
    result = ai_parser.parse_reply("認領|雨傘|圖書館|99", "我要認領 2 號")
    assert result["item_id"] == 2


# 案例 3：AI 沒回覆（空字串或 None）→ 三個欄位都是「未知」
@pytest.mark.parametrize("reply", ["", None])
@pytest.mark.parametrize("field", ["action", "category", "location"])
def test_parse_reply_empty_reply_gives_unknown(reply, field):
    assert ai_parser.parse_reply(reply, "隨便說說")[field] == "未知"


@pytest.mark.parametrize("reply", ["", None])
def test_parse_reply_empty_reply_and_no_number_gives_no_item_id(reply):
    assert ai_parser.parse_reply(reply, "隨便說說")["item_id"] is None


# 案例 4：AI 回了不在允許清單的值 → 降成「未知」，合法的欄位不受影響
@pytest.mark.parametrize("field, expected", [
    ("action", "登記"),
    ("category", "未知"),
    ("location", "未知"),
])
def test_parse_reply_value_not_in_allowed_list(field, expected):
    result = ai_parser.parse_reply("登記|外星飛船|火星", "我撿到東西")
    assert result[field] == expected


# 案例 5：AI 只回 1 欄 → 缺的欄位補「未知」，不能出錯
@pytest.mark.parametrize("field, expected", [
    ("action", "登記"),
    ("category", "未知"),
    ("location", "未知"),
])
def test_parse_reply_missing_fields_filled_with_unknown(field, expected):
    result = ai_parser.parse_reply("登記", "我撿到東西")
    assert result[field] == expected

# ---------------- 第二輪：邊界與錯誤情況 ----------------
# W12 第一輪
@pytest.mark.parametrize("text, expected", [
    ("我要認領3號", "我要認領3號"),
    ("認領12號", "認領12號"),
    ("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected