"""
AnkiConnect API 封装模块
提供与 Anki 通信的便捷接口
"""

import json
import urllib.request
from typing import List, Dict, Any, Optional

ANKI_CONNECT_URL = "http://127.0.0.1:8765"


def request(action: str, **params) -> Dict[str, Any]:
    """构建 AnkiConnect 请求体"""
    return {"action": action, "params": params, "version": 6}


def invoke(action: str, **params) -> Any:
    """发送请求到 AnkiConnect 并返回结果"""
    request_json = json.dumps(request(action, **params)).encode("utf-8")
    req = urllib.request.Request(
        ANKI_CONNECT_URL,
        data=request_json,
        headers={"Content-Type": "application/json"},
    )
    try:
        response = json.load(urllib.request.urlopen(req))
    except Exception as e:
        raise ConnectionError(
            f"无法连接到 AnkiConnect。请确保 Anki 已启动且 AnkiConnect 插件已安装。\n{e}"
        )

    if len(response) != 2:
        raise Exception("响应字段数量异常")
    if "error" not in response or "result" not in response:
        raise Exception("响应缺少必要字段")
    if response["error"] is not None:
        raise Exception(f"AnkiConnect 错误: {response['error']}")

    return response["result"]


def get_model_names() -> List[str]:
    """获取所有模型名称"""
    return invoke("modelNames")


def model_exists(model_name: str) -> bool:
    """检查模型是否存在"""
    return model_name in get_model_names()


def create_model(
    model_name: str,
    fields: List[str],
    templates: List[Dict[str, str]],
    css: str,
    model_type: str = "standard",
) -> Dict[str, Any]:
    """
    创建新的笔记模型

    Args:
        model_name: 模型名称
        fields: 字段名称列表
        templates: 卡片模板列表，每项包含 name, front, back
        css: 样式表
        model_type: "standard" 或 "cloze"
    """
    in_order_fields = fields
    card_templates = []
    for t in templates:
        card_templates.append(
            {
                "Name": t["name"],
                "Front": t["front"],
                "Back": t["back"],
            }
        )

    return invoke(
        "createModel",
        modelName=model_name,
        inOrderFields=in_order_fields,
        css=css,
        cardTemplates=card_templates,
        isCloze=(model_type == "cloze"),
    )


def add_note(
    deck_name: str,
    model_name: str,
    fields: Dict[str, str],
    tags: Optional[List[str]] = None,
) -> int:
    """
    添加一条笔记到指定牌组

    Returns:
        新笔记的 ID
    """
    note = {
        "deckName": deck_name,
        "modelName": model_name,
        "fields": fields,
        "options": {
            "allowDuplicate": False,
            "duplicateScope": "deck",
        },
        "tags": tags or [],
    }
    return invoke("addNote", note=note)


def add_notes(
    deck_name: str,
    model_name: str,
    notes_data: List[Dict[str, Any]],
) -> List[Optional[int]]:
    """批量添加笔记"""
    notes = []
    for data in notes_data:
        notes.append(
            {
                "deckName": deck_name,
                "modelName": model_name,
                "fields": data["fields"],
                "options": {
                    "allowDuplicate": False,
                    "duplicateScope": "deck",
                },
                "tags": data.get("tags", []),
            }
        )
    return invoke("addNotes", notes=notes)


def create_deck(deck_name: str) -> int:
    """创建牌组，若已存在则返回现有 ID"""
    return invoke("createDeck", deck=deck_name)


def get_deck_names() -> List[str]:
    """获取所有牌组名称"""
    return invoke("deckNames")
