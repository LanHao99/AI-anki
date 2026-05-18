"""
Anki 导入逻辑
将 Card 实例批量导入到 Anki 牌组
"""

import json
from collections import defaultdict
from typing import Dict, Any, List

from anki_connect import model_exists, add_notes, create_deck
from cards import Card


def ensure_model_exists(model_name: str) -> None:
    """确保模型已存在，若不存在则报错退出"""
    if model_exists(model_name):
        print(f"  OK 模型已存在: {model_name}")
        return

    print(f"  ERR 模型不存在: {model_name}")
    print(f"      请在 Anki 中手动导入该模板，或运行同步脚本获取模板。")
    raise SystemExit(1)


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
    from cards import CardFactory

    with open(json_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    if not isinstance(raw_data, list):
        raise ValueError("JSON 根元素必须是数组")

    print(f"共读取 {len(raw_data)} 张卡片")
    print(f"目标牌组: {deck_name}")

    create_deck(deck_name)
    print("OK 牌组就绪")

    cards: List[Card] = []
    errors = []

    print("\n转换卡片...")
    for i, data in enumerate(raw_data):
        try:
            card = CardFactory.create(data)
            cards.append(card)
        except Exception as e:
            errors.append({"index": i, "error": str(e), "data": data})
            print(f"  ERR 卡片 #{i + 1} 转换失败: {e}")

    print(f"OK 成功转换 {len(cards)} 张")
    if errors:
        print(f"ERR 失败 {len(errors)} 张")

    needed_models = {card.model_name for card in cards}
    print("\n检查模型...")
    for model_name in needed_models:
        ensure_model_exists(model_name)

    by_model = defaultdict(list)
    for card in cards:
        by_model[card.model_name].append(card)

    imported = 0
    failed = 0

    print("\n导入卡片...")
    for model_name, model_cards in by_model.items():
        print(f"\n  [{model_name}] {len(model_cards)} 张")

        for i in range(0, len(model_cards), batch_size):
            batch = model_cards[i : i + batch_size]
            notes_data = [
                {"fields": card.to_anki_fields(), "tags": card.tags}
                for card in batch
            ]

            try:
                results = add_notes(deck_name, model_name, notes_data)
                success = sum(1 for r in results if r is not None)
                imported += success
                failed += len(results) - success
                print(f"    批次 {i // batch_size + 1}: {success}/{len(results)} 成功")
            except Exception as e:
                print(f"    批次 {i // batch_size + 1}: 失败 - {e}")
                failed += len(batch)

    stats = {
        "total": len(raw_data),
        "converted": len(cards),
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
