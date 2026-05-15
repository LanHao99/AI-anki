# JSON to Anki 导入工具

将 JSON 格式的卡片批量导入到 Anki，自动适配 **Kevin Choice Card v3**、**Kevin Text QA Card v3**、**Kevin Text Cloze v5** 三种模板。

## 前置要求

1. **Anki** 已安装并运行
2. **AnkiConnect** 插件已安装（端口 8765）
   - 安装方式：Anki → 工具 → 附加组件 → 获取插件 → 输入代码 `2055492159`
   - 确保 AnkiConnect 配置允许本地连接（默认已允许）

## 文件结构

```
anki/
├── anki_connect.py        # AnkiConnect API 封装
├── kevin_templates.py     # 三种 Kevin 模板的完整定义
├── json_to_anki.py        # 主程序：JSON → Anki 导入
├── example_cards.json     # 示例 JSON 卡片
└── README.md              # 本文件
```

## JSON 格式规范

根元素为数组，每个元素是一张卡片：

```json
[
  {
    "type": "qa",
    "fields": {
      "question": "问题内容",
      "answer": "答案内容，可包含 [[c1::关键信息]] 高亮",
      "options": "",
      "hint": "提示信息",
      "remark": "备注/解析"
    },
    "tags": ["标签1", "标签2"]
  }
]
```

### type 字段说明

| type | 对应模板 | 说明 |
|------|----------|------|
| `qa` | Kevin Text QA Card v3 | 问答卡，正面问题背面答案 |
| `cloze` | Kevin Text Cloze v5 | 填空卡，question 中用 `[[c1::答案]]` 标记填空 |
| `choice` | Kevin Choice Card v3 | 选择题，options 用 `\|\|` 分隔 |

### fields 字段映射

**QA 类型**
- `question` → Question
- `answer` → Answer（`[[c1::xxx]]` 自动转为 `{{c1::xxx}}`）
- `hint` + `remark` → Extra（合并显示）

**Cloze 类型**
- `question` → Text（`[[c1::xxx]]` 自动转为 `{{c1::xxx}}`）
- `remark` → Extra

**Choice 类型**
- `question` → Question
- `options` → Options（`选项1\|\|选项2` 自动转为 `A. 选项1\nB. 选项2`）
- `answer` → Correct（序号自动转为字母，如 `1` → `A`）
- `remark` → Explanation

## 使用方法

### 1. 预览转换结果（不导入）

```bash
cd E:\STUDY\CodeForStudy\anki
python json_to_anki.py example_cards.json --preview
```

### 2. 导入到指定牌组

```bash
python json_to_anki.py example_cards.json --deck "医学复习"
```

### 3. 自定义批次大小

```bash
python json_to_anki.py example_cards.json --deck "医学复习" --batch 30
```

## 注意事项

- 程序会自动创建缺失的牌组和卡片模板
- 导入前建议先用 `--preview` 检查转换结果
- 如果 AnkiConnect 连接失败，请确保 Anki 已启动且插件已安装
- 重复卡片（同牌组+同模板+同正面内容）默认会被跳过
