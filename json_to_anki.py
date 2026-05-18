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
from abc import ABC, abstractmethod
from collections import defaultdict
from typing import List, Dict, Any, Optional

from anki_connect import (
    model_exists,
    create_model,
    add_notes,
    create_deck,
)
from kevin_templates import get_model_config


# ============================================================
# 卡片基类与子类
# ============================================================

class Card(ABC):
    """卡片基类，定义共有属性与行为"""

    model_name: str = ""

    def __init__(self, fields: Dict[str, str], tags: Optional[List[str]] = None):
        self.fields = fields
        self.tags = tags or []

    @abstractmethod
    def to_anki_fields(self) -> Dict[str, str]:
        """返回映射到 Anki 模板字段的字典"""
        pass

    def to_anki_note(self) -> Dict[str, Any]:
        """返回完整的 Anki note 数据结构"""
        return {
            "model": self.model_name,
            "fields": self.to_anki_fields(),
            "tags": self.tags,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Card":
        """工厂方法：根据 type 字段创建对应子类实例"""
        return CardFactory.create(data)


class QACard(Card):
    """QA 问答卡片 → Kevin Text QA Card v3"""

    model_name = "Kevin Text QA Card v3"

    def __init__(
        self,
        question: str = "",
        answer: str = "",
        hint: str = "",
        remark: str = "",
        tags: Optional[List[str]] = None,
    ):
        super().__init__({}, tags)
        self.question = question
        self.answer = answer
        self.hint = hint
        self.remark = remark

    def to_anki_fields(self) -> Dict[str, str]:
        return {
            "Front": self.question,
            "Back": self.answer,
            "Hint": self.hint,
            "Notes": self.remark,
            "Source": "",
        }


class ClozeCard(Card):
    """Cloze 填空卡片 → Kevin Text Cloze v5"""

    model_name = "Kevin Text Cloze v5"

    def __init__(
        self,
        question: str = "",
        remark: str = "",
        tags: Optional[List[str]] = None,
    ):
        super().__init__({}, tags)
        self.question = question
        self.remark = remark

    def to_anki_fields(self) -> Dict[str, str]:
        return {
            "Front": self.question,
            "Note": self.remark,
            "Source": "",
            "ID": "",
            "Back": "",
            "Mode": "",
            "Index": "",
        }


class ChoiceCard(Card):
    """Choice 选择卡片 → Kevin Choice Card v3"""

    model_name = "Kevin Choice Card v3"

    def __init__(
        self,
        question: str = "",
        answer: str = "",
        options: str = "",
        remark: str = "",
        tags: Optional[List[str]] = None,
    ):
        super().__init__({}, tags)
        self.question = question
        self.answer = answer
        self.options = options
        self.remark = remark

    def to_anki_fields(self) -> Dict[str, str]:
        return {
            "Question": self.question,
            "Options": self.options,
            "Answers": self.answer,
            "Remarks": self.remark,
            "Notes": "",
            "Source": "",
            "Extra": "",
        }


class CardFactory:
    """卡片工厂：根据 JSON 数据创建对应类型的 Card 实例"""

    _registry = {
        "qa": QACard,
        "cloze": ClozeCard,
        "choice": ChoiceCard,
    }

    @classmethod
    def create(cls, data: Dict[str, Any]) -> Card:
        card_type = data.get("type", "").lower()
        card_class = cls._registry.get(card_type)
        if not card_class:
            raise ValueError(
                f"未知的卡片类型: {card_type}。支持: {', '.join(cls._registry.keys())}"
            )

        fields = data.get("fields", {})
        tags = data.get("tags", [])

        # 根据子类构造参数映射字段
        if card_class is QACard:
            return QACard(
                question=fields.get("question", ""),
                answer=fields.get("answer", ""),
                hint=fields.get("hint", ""),
                remark=fields.get("remark", ""),
                tags=tags,
            )
        elif card_class is ClozeCard:
            return ClozeCard(
                question=fields.get("question", ""),
                remark=fields.get("remark", ""),
                tags=tags,
            )
        elif card_class is ChoiceCard:
            return ChoiceCard(
                question=fields.get("question", ""),
                answer=fields.get("answer", ""),
                options=fields.get("options", ""),
                remark=fields.get("remark", ""),
                tags=tags,
            )
        else:
            raise ValueError(f"未处理的卡片类: {card_class}")

    @classmethod
    def register(cls, type_name: str, card_class: type):
        """注册新的卡片类型（扩展用）"""
        cls._registry[type_name] = card_class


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
        raw_data = json.load(f)

    if not isinstance(raw_data, list):
        raise ValueError("JSON 根元素必须是数组")

    print(f"共读取 {len(raw_data)} 张卡片")
    print(f"目标牌组: {deck_name}")

    # 确保牌组存在
    create_deck(deck_name)
    print(f"✓ 牌组就绪")

    # 转换为 Card 实例
    cards: List[Card] = []
    errors = []

    print("\n转换卡片...")
    for i, data in enumerate(raw_data):
        try:
            card = CardFactory.create(data)
            cards.append(card)
        except Exception as e:
            errors.append({"index": i, "error": str(e), "data": data})
            print(f"  ✗ 卡片 #{i + 1} 转换失败: {e}")

    print(f"✓ 成功转换 {len(cards)} 张")
    if errors:
        print(f"✗ 失败 {len(errors)} 张")

    # 确保所有需要的模型都存在
    needed_models = {card.model_name for card in cards}
    print("\n检查模型...")
    for model_name in needed_models:
        ensure_model_exists(model_name)

    # 按模型分组批量导入
    print("\n导入卡片...")
    by_model = defaultdict(list)
    for card in cards:
        by_model[card.model_name].append(card)

    imported = 0
    failed = 0

    for model_name, model_cards in by_model.items():
        print(f"\n  [{model_name}] {len(model_cards)} 张")

        for i in range(0, len(model_cards), batch_size):
            batch = model_cards[i : i + batch_size]
            notes_data = [
                {
                    "fields": card.to_anki_fields(),
                    "tags": card.tags,
                }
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

    with open(args.json_file, "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    print(f"读取到 {len(raw_data)} 张卡片\n")

    if args.preview:
        print("=" * 50)
        print("预览模式（不导入）")
        print("=" * 50)
        for i, data in enumerate(raw_data[:5]):
            try:
                card = CardFactory.create(data)
                note = card.to_anki_note()
                print(f"\n--- 卡片 #{i + 1} [{note['model']}] ---")
                for k, v in note["fields"].items():
                    if v:
                        display = v[:200] + "..." if len(v) > 200 else v
                        print(f"  {k}: {display}")
                print(f"  tags: {note['tags']}")
            except Exception as e:
                print(f"\n--- 卡片 #{i + 1} [ERROR] ---")
                print(f"  错误: {e}")
        if len(raw_data) > 5:
            print(f"\n... 还有 {len(raw_data) - 5} 张卡片未显示")
        return

    stats = import_cards(args.json_file, args.deck, args.batch)

    if stats["errors"]:
        error_path = args.json_file.replace(".json", "_errors.json")
        with open(error_path, "w", encoding="utf-8") as f:
            json.dump(stats["errors"], f, ensure_ascii=False, indent=2)
        print(f"\n错误日志已保存: {error_path}")


if __name__ == "__main__":
    main()
