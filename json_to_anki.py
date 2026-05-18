"""
JSON 卡片导入器
将 JSON 格式的卡片批量导入到 Anki 的 Kevin 模板中

JSON 格式：
[
  {
    "type": "qa" | "cloze" | "choice",
    "fields": {
      "question": "...",
      "answer": "...",
      "options": "...",
      "hint": "...",
      "remark": "..."
    },
    "tags": ["tag1", "tag2"]
  }
]
"""

import json
import re
import sys
from typing import List, Dict, Any, Optional

from anki_connect import (
    invoke,
    model_exists,
    create_model,
    add_note,
    add_notes,
    create_deck,
    get_deck_names,
)
from kevin_templates import get_model_config, list_models


# ============================================================
# 字段映射与转换
# ============================================================

def convert_cloze_syntax(text: str) -> str:
    """
    将 JSON 中的 [[c1::xxx]] 语法转换为 Anki 的 {{c1::xxx}} 语法
    同时处理 [[c1::text::hint]] 带提示的格式
    """
    if not text:
        return ""

    # 先处理带 hint 的格式 [[c1::text::hint]]
    # 内容部分不能包含 ]]
    pattern_hint = r"\[\[c(\d+)::((?:(?!\]\]).)+?)::((?:(?!\]\]).)+?)\]\]"
    text = re.sub(
        pattern_hint,
        lambda m: f"{{{{c{m.group(1)}::{m.group(2)}::{m.group(3)}}}}}",
        text,
    )

    # 再处理普通格式 [[c1::text]]
    # 内容部分不能包含 ]]
    pattern = r"\[\[c(\d+)::((?:(?!\]\]).)+?)\]\]"
    text = re.sub(
        pattern,
        lambda m: f"{{{{c{m.group(1)}::{m.group(2)}}}}}",
        text,
    )

    return text


def convert_cloze_to_html(text: str) -> str:
    """
    将 JSON 中的 [[c1::xxx]] 语法转换为 HTML 高亮标签
    用于 QA 类型的 Answer 字段（QA 模板不支持 Cloze 语法）
    同时处理 [[c1::text::hint]] 带提示的格式
    """
    if not text:
        return ""

    # 带 hint 的格式：显示内容 + hint 提示
    pattern_hint = r"\[\[c(\d+)::((?:(?!\]\]).)+?)::((?:(?!\]\]).)+?)\]\]"
    def replace_hint(m):
        content = m.group(2)
        hint = m.group(3)
        return f'<span class="cloze-highlight" title="提示: {hint}">{content}</span>'
    text = re.sub(pattern_hint, replace_hint, text)

    # 普通格式
    pattern = r"\[\[c(\d+)::((?:(?!\]\]).)+?)\]\]"
    text = re.sub(
        pattern,
        lambda m: f'<span class="cloze-highlight">{m.group(2)}</span>',
        text,
    )

    return text


def format_choice_options(options_str: str) -> str:
    """
    将 "选项1||选项2||选项3" 转换为 Anki 格式：
    A. 选项1
    B. 选项2
    C. 选项3
    """
    if not options_str:
        return ""
    options = [opt.strip() for opt in options_str.split("||") if opt.strip()]
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    lines = []
    for i, opt in enumerate(options):
        letter = letters[i] if i < len(letters) else str(i + 1)
        lines.append(f"{letter}. {opt}")
    return "\n".join(lines)


def answer_index_to_letter(answer: str, options_str: str) -> str:
    """
    将答案序号（1-based）转换为字母
    例如：answer="1", options="a||b||c" → "A"
    """
    try:
        idx = int(answer.strip()) - 1  # 转为 0-based
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        if 0 <= idx < len(letters):
            return letters[idx]
    except (ValueError, AttributeError):
        pass
    return answer.strip().upper()


# ============================================================
# 卡片转换器
# ============================================================

def convert_qa_card(card: Dict[str, Any]) -> Dict[str, Any]:
    """
    QA 类型卡片 → Kevin Text QA Card v3
    已有字段: ['Front', 'Back', 'Hint', 'Notes', 'Source']
    """
    fields = card.get("fields", {})
    question = fields.get("question", "")
    answer = fields.get("answer", "")
    hint = fields.get("hint", "")
    remark = fields.get("remark", "")

    # 转换 answer 中的 [[cN::]] 为 HTML 高亮标签（QA 模板不支持 Cloze 语法）
    answer_converted = convert_cloze_to_html(answer)

    return {
        "model": "Kevin Text QA Card v3",
        "fields": {
            "Front": question,
            "Back": answer_converted,
            "Hint": hint,
            "Notes": remark,
            "Source": "",
        },
        "tags": card.get("tags", []),
    }


def convert_cloze_card(card: Dict[str, Any]) -> Dict[str, Any]:
    """
    Cloze 类型卡片 → Kevin Text Cloze v5
    已有字段: ['ID', 'Front', 'Back', 'Mode', 'Index', 'Source', 'Note']

    注意：此模板使用 JS 驱动挖空，非 Anki 原生 Cloze。
    正面模板直接引用 {{Front}}，所以我们需要将 {{cN::text}} 格式的
    内容放入 Front 字段，由模板 JS 在运行时解析。
    """
    fields = card.get("fields", {})
    question = fields.get("question", "")
    remark = fields.get("remark", "")

    # 转换 [[cN::]] 为 Anki 的 {{cN::}} 语法
    # Kevin Cloze v5 模板会在 JS 中解析 {{cN::text}} 格式
    text = convert_cloze_syntax(question)

    return {
        "model": "Kevin Text Cloze v5",
        "fields": {
            "Front": text,
            "Note": remark,
            "Source": "",
            "ID": "",
            "Back": "",
            "Mode": "",
            "Index": "",
        },
        "tags": card.get("tags", []),
    }


def convert_choice_card(card: Dict[str, Any]) -> Dict[str, Any]:
    """
    Choice 类型卡片 → Kevin Choice Card v3
    已有字段: ['Question', 'Options', 'Answers', 'Remarks', 'Notes', 'Source', 'Extra']

    注意：Options 字段保持 || 分隔的原始格式，模板 JS 会自行 split("||")
          并自动添加 A/B/C/D 前缀。Answers 字段传序号（如 "3"）。
    """
    fields = card.get("fields", {})
    question = fields.get("question", "")
    answer = fields.get("answer", "")
    options = fields.get("options", "")
    remark = fields.get("remark", "")

    # 清理选项格式：去除多余空格，但保持 || 分隔
    options_cleaned = "||".join(opt.strip() for opt in options.split("||") if opt.strip())

    # 答案保持原始序号（模板 JS 会自动 split("||") 并解析）
    correct_answer = answer.strip()

    return {
        "model": "Kevin Choice Card v3",
        "fields": {
            "Question": question,
            "Options": options_cleaned,
            "Answers": correct_answer,
            "Remarks": remark,
            "Notes": "",
            "Source": "",
            "Extra": "",
        },
        "tags": card.get("tags", []),
    }


def convert_card(card: Dict[str, Any]) -> Dict[str, Any]:
    """根据 type 字段分发到对应的转换器"""
    card_type = card.get("type", "").lower()

    if card_type == "qa":
        return convert_qa_card(card)
    elif card_type == "cloze":
        return convert_cloze_card(card)
    elif card_type == "choice":
        return convert_choice_card(card)
    else:
        raise ValueError(f"未知的卡片类型: {card_type}。支持: qa, cloze, choice")


# ============================================================
# Anki 导入
# ============================================================

def ensure_model_exists(model_name: str) -> None:
    """确保模型已存在，若不存在则创建"""
    if model_exists(model_name):
        print(f"  ✓ 模型已存在: {model_name}")
        return

    print(f"  → 创建模型: {model_name}")
    config = get_model_config(model_name)
    create_model(
        model_name=model_name,
        fields=config["fields"],
        templates=config["templates"],
        css=config["css"],
        model_type=config["model_type"],
    )
    print(f"  ✓ 模型创建成功")


def import_cards(
    json_path: str,
    deck_name: str,
    batch_size: int = 50,
) -> Dict[str, Any]:
    """
    从 JSON 文件导入卡片到 Anki

    Args:
        json_path: JSON 文件路径
        deck_name: 目标牌组名称
        batch_size: 每批导入数量

    Returns:
        导入统计信息
    """
    # 读取 JSON
    with open(json_path, "r", encoding="utf-8") as f:
        cards = json.load(f)

    if not isinstance(cards, list):
        raise ValueError("JSON 根元素必须是数组")

    print(f"共读取 {len(cards)} 张卡片")
    print(f"目标牌组: {deck_name}")

    # 确保牌组存在
    create_deck(deck_name)
    print(f"✓ 牌组就绪")

    # 确保所有需要的模型都存在
    needed_models = set()
    converted_cards = []
    errors = []

    print("\n转换卡片...")
    for i, card in enumerate(cards):
        try:
            converted = convert_card(card)
            needed_models.add(converted["model"])
            converted_cards.append(converted)
        except Exception as e:
            errors.append({"index": i, "error": str(e), "card": card})
            print(f"  ✗ 卡片 #{i+1} 转换失败: {e}")

    print(f"✓ 成功转换 {len(converted_cards)} 张")
    if errors:
        print(f"✗ 失败 {len(errors)} 张")

    # 创建模型
    print("\n检查模型...")
    for model_name in needed_models:
        ensure_model_exists(model_name)

    # 按模型分组批量导入
    print("\n导入卡片...")
    from collections import defaultdict
    by_model = defaultdict(list)
    for c in converted_cards:
        by_model[c["model"]].append(c)

    imported = 0
    failed = 0

    for model_name, model_cards in by_model.items():
        print(f"\n  [{model_name}] {len(model_cards)} 张")

        # 批量导入
        for i in range(0, len(model_cards), batch_size):
            batch = model_cards[i : i + batch_size]
            notes_data = [
                {
                    "fields": c["fields"],
                    "tags": c["tags"],
                }
                for c in batch
            ]

            try:
                results = add_notes(deck_name, model_name, notes_data)
                success = sum(1 for r in results if r is not None)
                imported += success
                failed += len(results) - success
                print(f"    批次 {i//batch_size + 1}: {success}/{len(results)} 成功")
            except Exception as e:
                print(f"    批次 {i//batch_size + 1}: 失败 - {e}")
                failed += len(batch)

    # 统计
    stats = {
        "total": len(cards),
        "converted": len(converted_cards),
        "imported": imported,
        "failed": failed + len(errors),
        "errors": errors,
    }

    print("\n" + "=" * 40)
    print(f"总计: {stats['total']}")
    print(f"转换成功: {stats['converted']}")
    print(f"导入成功: {stats['imported']}")
    print(f"失败: {stats['failed']}")
    print("=" * 40)

    return stats


# ============================================================
# CLI 入口
# ============================================================

def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="将 JSON 卡片导入到 Anki Kevin 模板"
    )
    parser.add_argument("json_file", help="JSON 卡片文件路径")
    parser.add_argument("--deck", "-d", default="JSON导入", help="目标牌组名称")
    parser.add_argument("--batch", "-b", type=int, default=50, help="每批导入数量")
    parser.add_argument(
        "--preview", "-p", action="store_true", help="仅预览转换结果，不导入"
    )

    args = parser.parse_args()

    # 读取并转换
    with open(args.json_file, "r", encoding="utf-8") as f:
        cards = json.load(f)

    print(f"读取到 {len(cards)} 张卡片\n")

    if args.preview:
        print("=" * 50)
        print("预览模式（不导入）")
        print("=" * 50)
        for i, card in enumerate(cards[:5]):  # 只显示前5张
            try:
                converted = convert_card(card)
                print(f"\n--- 卡片 #{i+1} [{converted['model']}] ---")
                for k, v in converted["fields"].items():
                    if v:
                        # 截断过长的内容
                        display = v[:200] + "..." if len(v) > 200 else v
                        print(f"  {k}: {display}")
                print(f"  tags: {converted['tags']}")
            except Exception as e:
                print(f"\n--- 卡片 #{i+1} [ERROR] ---")
                print(f"  错误: {e}")
        if len(cards) > 5:
            print(f"\n... 还有 {len(cards)-5} 张卡片未显示")
        return

    # 执行导入
    stats = import_cards(args.json_file, args.deck, args.batch)

    # 保存错误日志
    if stats["errors"]:
        error_path = args.json_file.replace(".json", "_errors.json")
        with open(error_path, "w", encoding="utf-8") as f:
            json.dump(stats["errors"], f, ensure_ascii=False, indent=2)
        print(f"\n错误日志已保存: {error_path}")


if __name__ == "__main__":
    main()
