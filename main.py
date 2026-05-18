"""
CLI 入口
解析命令行参数并调用导入逻辑
"""

import argparse
import json

from cards import CardFactory
from json_to_anki import import_cards


def main():
    parser = argparse.ArgumentParser(
        description="将 JSON 卡片导入到 Anki LanHao 模板"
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
