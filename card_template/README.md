# Anki LanHao 卡片模板

一套自用的 Anki 卡片模板，包含选择题、填空题、问答题三种题型，支持配置面板、本地预览和 AnkiConnect 双向同步。

---

## 模板概览

| 目录 | 题型 | 模型名称 | 说明 |
|------|------|----------|------|
| `choice/` | 选择题 | LanHao Choice v1 | 单选/多选，选项自动乱序，背面显示解析 |
| `cloze/` | 填空题 | LanHao Text Cloze v1 | 支持逐空浏览、一键显隐、导航按钮 |
| `qa/` | 问答题 | LanHao Text QA v1 | 正面问题，背面答案，支持来源标注 |

---

## 文件结构

```
card_template/
├── choice/              # 选择题模板
│   ├── front.html       # 正面模板
│   ├── back.html        # 背面模板
│   ├── style.css        # 样式
│   └── meta.json        # 模型元数据
├── cloze/               # 填空题模板
│   ├── front.html
│   ├── back.html
│   ├── style.css
│   ├── meta.json
│   ├── script_1.js      # 填空交互逻辑
│   └── script_2.js      # 导航与显隐控制
├── qa/                  # 问答题模板
│   ├── front.html
│   ├── back.html
│   ├── style.css
│   └── meta.json
├── index.html           # 本地预览页面（独立打开）
├── sync_from_anki.py    # 从 Anki 导出模板到本地
└── update_card_template.py  # 从本地更新模板到 Anki
```

---

## 使用方式

### 1. 本地预览

直接用浏览器打开 `index.html`，无需 Anki 环境即可预览三套模板的效果。

### 2. 导入 Anki

确保已安装 [AnkiConnect](https://ankiweb.net/shared/info/2055492159) 插件，且 Anki 正在运行：

```bash
# 将本地模板更新到 Anki
python update_card_template.py
```

如果模型不存在，脚本会自动创建；存在则更新 front / back / css。

### 3. 从 Anki 导出

```bash
# 将 Anki 中的模板导出到本地，并重新生成 index.html
python sync_from_anki.py
```

---

## 模板字段

### 选择题 (`choice`)

| 字段 | 用途 |
|------|------|
| `Question` | 题干 |
| `Options` | 选项（每行一个，正确项前加 `*`） |
| `Answers` | 正确答案字母 |
| `Remarks` | 解析备注 |
| `Notes` | 笔记 |
| `Source` | 来源 |
| `Extra` | 额外内容 |

### 填空题 (`cloze`)

| 字段 | 用途 |
|------|------|
| `Front` | 正面文本（含 `[[c1::...]]` 填空标记） |
| `Back` | 背面补充内容 |
| `Source` | 来源 |
| `Notes` | 笔记 |

### 问答题 (`qa`)

| 字段 | 用途 |
|------|------|
| `Front` | 问题 |
| `Back` | 答案 |
| `Notes` | 笔记 |
| `Source` | 来源 |

---

## 功能特性

- **配置面板**：点击齿轮图标，可切换选项乱序、显示题型标签、深色模式等
- **本地存储**：配置自动保存到 `localStorage`，跨会话记忆
- **选项乱序**：选择题支持选项随机排序（可关闭）
- **填空导航**：填空题支持 J/K 切换空位、一键显隐所有答案
- **响应式布局**：基于 [Pico.css](https://picocss.com/)，适配移动端

---

## 最近更新

- 移除选择题模板中的填空模式，选择题回归纯选择交互

---

## License

自用项目，随缘维护。
