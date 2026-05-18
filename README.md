# Anki LanHao 卡片模板与导入工具

Anki 自定义卡片模板（LanHao v1 系列） + JSON 批量导入工具，支持问答题、填空题、选择题三种题型。

## 前置要求

1. **Anki** 已安装并运行
2. **AnkiConnect** 插件已安装（端口 8765）
   - 安装方式：Anki → 工具 → 附加组件 → 获取插件 → 输入代码 `2055492159`
   - 确保 AnkiConnect 配置允许本地连接（默认已允许）

## 项目结构

```
anki/
├── anki_connect.py              # AnkiConnect API 封装
├── cards.py                     # Card 数据模型与工厂
├── json_to_anki.py              # JSON → Anki 导入核心逻辑
├── main.py                      # CLI 入口
├── kevin_templates.py           # 模板字段定义
├── guide.md                     # AnkiConnect API 参考文档
├── ankiConnectTest.py           # 连接测试脚本
├── cards/                       # 示例 JSON 卡片
│   ├── example_cards.json
│   └── test_surgery_cards.json
└── card_template/               # 模板管理（核心）
    ├── sync_from_anki.py        # 从 Anki 导出模板到本地
    ├── update_card_template.py  # 从本地更新模板到 Anki
    ├── index.html               # 生成的模板实时预览页
    ├── qa/                      # 问答题模板
    │   ├── front.html
    │   ├── back.html
    │   ├── style.css
    │   └── meta.json
    ├── cloze/                   # 填空题模板
    │   ├── front.html
    │   ├── back.html
    │   ├── style.css
    │   ├── script_1.js          # 共享配置脚本
    │   ├── script_2.js          # free_guess 挖空逻辑
    │   └── meta.json
    └── choice/                  # 选择题模板
        ├── front.html
        ├── back.html
        ├── style.css
        └── meta.json
```

## 模板说明

### LanHao v1 系列模板

| 模板 | 类型 | 字段 |
|------|------|------|
| **LanHao Text QA v1** | 问答题 | Front, Back, Notes, Source |
| **LanHao Text Cloze v1** | 填空题 | Front, Back, Source, Note |
| **LanHao Choice v1** | 选择题 | Question, Options, Answers, Remarks, Notes, Source, Extra |

### 模板特性

- **暗黑模式**：自动检测 Anki 夜间模式，支持 localStorage 记忆偏好
- **牌组/标签/出处/用时显示**：可在配置弹窗中开关
- **Cloze 自由猜词**：点击挖空切换显示/隐藏，支持方向键逐个浏览
- **CSS/JS 分离**：Anki Styling 字段中的脚本自动提取为独立 `.js` 文件，避免解析错位

## 模板双向同步

### 从 Anki 导出到本地

```bash
cd card_template
python sync_from_anki.py
```

- 从 Anki 读取三个 LanHao 模板的 front/back/css
- CSS 中的 `<script>` 块自动拆分为 `script_1.js`, `script_2.js`...
- 生成 `index.html` 供浏览器实时预览

### 从本地更新到 Anki

```bash
cd card_template
python update_card_template.py
```

- 读取 `qa/`, `cloze/`, `choice/` 下的模板文件
- `script_*.js` 自动拼回 CSS 的 `<script>` 块
- 模板存在则更新，不存在则创建

## JSON 批量导入

### JSON 格式

根元素为数组，每个元素是一张卡片：

```json
[
  {
    "type": "qa",
    "fields": {
      "question": "问题内容",
      "answer": "答案内容，可包含 [[c1::关键信息]] 高亮",
      "remark": "备注/解析"
    },
    "tags": ["标签1", "标签2"]
  },
  {
    "type": "cloze",
    "fields": {
      "question": "[[c1::填空内容]] 是解剖学中的重要结构。",
      "remark": "解析说明"
    },
    "tags": []
  },
  {
    "type": "choice",
    "fields": {
      "question": "以下哪个是正确答案？",
      "options": "选项A||选项B||选项C||选项D",
      "answer": "2",
      "remark": "本题考查..."
    },
    "tags": ["测试"]
  }
]
```

### type 字段说明

| type | 对应模板 | 说明 |
|------|----------|------|
| `qa` | LanHao Text QA v1 | 问答题，正面问题背面答案 |
| `cloze` | LanHao Text Cloze v1 | 填空题，`[[c1::答案]]` 标记挖空 |
| `choice` | LanHao Choice v1 | 选择题，`\|\|` 分隔选项，answer 为序号 |

### 导入命令

```bash
# 预览（不导入）
python main.py cards/example_cards.json --preview

# 导入到指定牌组
python main.py cards/example_cards.json --deck "医学复习"

# 自定义批次大小
python main.py cards/example_cards.json --deck "医学复习" --batch 30
```

## 开发注意事项

- **相对路径**：所有脚本使用 `Path(__file__)`，不依赖绝对路径
- **模板预览**：`card_template/index.html` 为生成文件，可直接浏览器打开
- **重复卡片**：同牌组 + 同模板 + 同正面内容默认跳过
- **模型缺失**：导入前会自动检查模板是否存在，不存在需先运行 `update_card_template.py`
