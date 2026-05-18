"""
卡片领域模型
定义 Card 基类、Kevin 模板专用子类、以及工厂方法
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class Card(ABC):
    """卡片基类"""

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
        """从字典创建卡片实例"""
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
