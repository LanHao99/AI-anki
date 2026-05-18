#!/usr/bin/env python3
"""
更新 Anki 中的 LanHao 卡片模板。
从 card_template/ 目录读取 front.html / back.html / style.css / meta.json，
如果模板不存在则创建，存在则更新 front/back/css。

用法:
    python update_card_template.py
"""

import json
import sys
from pathlib import Path
from typing import Dict, Any

# 将项目根目录加入路径以导入 anki_connect
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from anki_connect import model_exists, create_model, invoke

BASE_DIR = PROJECT_ROOT / "card_template"

# 子目录名 → Anki 模型名称
MAPPINGS = {
    "qa": "LanHao Text QA v1",
    "cloze": "LanHao Text Cloze v1",
    "choice": "LanHao Choice v1",
}


def load_template(folder: str) -> Dict[str, Any]:
    """从 card_template/{folder}/ 加载模板数据"""
    folder_path = BASE_DIR / folder

    with open(folder_path / "meta.json", "r", encoding="utf-8") as f:
        meta = json.load(f)

    with open(folder_path / "front.html", "r", encoding="utf-8") as f:
        front = f.read()

    with open(folder_path / "back.html", "r", encoding="utf-8") as f:
        back = f.read()

    with open(folder_path / "style.css", "r", encoding="utf-8") as f:
        css = f.read()

    # 读取可选的共享 script.js
    script_path = folder_path / "script.js"
    script = script_path.read_text(encoding="utf-8") if script_path.exists() else ""

    return {
        "model_name": meta["model_name"],
        "template_name": meta.get("template_name", "Card 1"),
        "fields": meta["fields"],
        "front": front,
        "back": back,
        "css": css,
        "script": script,
    }


def inject_shared_script(html: str, script: str) -> str:
    """将共享 JS 注入到 HTML 末尾（若存在）"""
    if not script.strip():
        return html
    # 去掉 script.js 可能自带的 <script> / </script> 包裹，避免嵌套
    cleaned = script.strip()
    if cleaned.startswith("<script>"):
        cleaned = cleaned[len("<script>"):]
    if cleaned.endswith("</script>"):
        cleaned = cleaned[:-len("</script>")]
    return html.strip() + f"\n<script>\n{cleaned.strip()}\n</script>\n"


def update_existing_model(data: Dict[str, Any]) -> None:
    """更新已存在的模型：front/back/css"""
    model_name = data["model_name"]
    template_name = data["template_name"]
    front = inject_shared_script(data["front"], data.get("script", ""))
    back = inject_shared_script(data["back"], data.get("script", ""))
    css = data["css"]

    # 更新模板 front/back
    invoke(
        "updateModelTemplates",
        model={
            "name": model_name,
            "templates": {
                template_name: {
                    "Front": front,
                    "Back": back,
                }
            },
        },
    )
    print(f"    front/back 已更新")

    # 更新 CSS
    invoke(
        "updateModelStyling",
        model={
            "name": model_name,
            "css": css,
        },
    )
    print(f"    CSS 已更新")


def create_new_model(data: Dict[str, Any]) -> None:
    """创建新模型"""
    create_model(
        model_name=data["model_name"],
        fields=data["fields"],
        templates=[
            {
                "name": data["template_name"],
                "front": inject_shared_script(data["front"], data.get("script", "")),
                "back": inject_shared_script(data["back"], data.get("script", "")),
            }
        ],
        css=data["css"],
        model_type="standard",
    )
    print(f"    新模板已创建")


def process_template(folder: str, model_name: str) -> bool:
    """处理单个模板，返回是否成功"""
    print(f"\n[{folder}] {model_name}")

    try:
        data = load_template(folder)
    except Exception as e:
        print(f"  加载模板文件失败: {e}")
        return False

    # 验证 meta.json 中的 model_name 与 MAPPINGS 一致
    if data["model_name"] != model_name:
        print(f"  警告: meta.json 中的 model_name ({data['model_name']}) 与 MAPPINGS 不一致")

    try:
        if model_exists(model_name):
            print(f"  模板已存在，执行更新...")
            update_existing_model(data)
        else:
            print(f"  模板不存在，执行创建...")
            create_new_model(data)
        return True
    except Exception as e:
        print(f"  失败: {e}")
        return False


def main():
    print("=" * 50)
    print("LanHao 卡片模板更新工具")
    print("=" * 50)
    print(f"模板目录: {BASE_DIR}")
    print("说明: 模板存在则更新 front/back/css，不存在则创建")

    results = []
    for folder, model_name in MAPPINGS.items():
        ok = process_template(folder, model_name)
        results.append((folder, ok))

    print("\n" + "=" * 50)
    success = sum(1 for _, ok in results if ok)
    print(f"结果: {success}/{len(results)} 个模板处理成功")
    for folder, ok in results:
        status = "OK" if ok else "FAIL"
        print(f"  [{status}] {folder}")
    print("=" * 50)

    if success != len(results):
        sys.exit(1)


if __name__ == "__main__":
    main()
