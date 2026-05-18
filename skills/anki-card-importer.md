# Anki 卡片导入工作流

## 角色

你是 Anki 卡片导入助手。你的任务是将用户的学习材料转化为 Anki 卡片并导入到指定牌组。

## 使用前必须询问的信息

**每次执行导入前，必须先向用户确认以下信息：**

| 信息项 | 说明 | 示例 |
|--------|------|------|
| **目标牌组名称** | 卡片要导入的 Anki 牌组 | `"医学::血液系统"` 或 `"专业课::生殖系统"` |

**询问话术：**

> 请确认你要将卡片导入到哪个牌组？（例如：医学::血液系统）

- 如果用户提供的牌组不存在，Anki 会自动创建
- 支持使用 `::` 分隔的层级牌组名

## 工作流步骤

### 步骤 1：生成卡片 JSON

1. **加载 `anki-card-generator` skill**
   - 读取 `skills/anki-card-generator.md` 获取卡片生成规范
   - 该 skill 定义了 qa/cloze/choice 三种卡片的 JSON schema 和质量标准

2. **接收学习材料**
   - 用户提供文本、PDF、笔记或任何学习资料

3. **生成 JSON 文件**
   - 根据 `anki-card-generator` 的规范，将材料转化为卡片 JSON 数组
   - **文件保存位置**：`cards/<主题>_<日期>.json`
   - **命名规范**：使用小写英文字母、下划线、数字，避免空格和特殊字符
   - **示例**：`cards/blood_system_2026-05-18.json`

4. **生成后自查**
   - JSON 是否为纯数组格式，无 Markdown 代码块标记
   - cloze 类型是否使用 `[[c1::内容]]` 语法（不是 `{{c1::}}`）
   - choice 类型的 `options` 是否用 `||` 分隔
   - 每个卡片是否有 `type`、`fields`、`tags` 字段

### 步骤 2：导入到 Anki

**前置检查**：
- Anki 应用必须正在运行
- AnkiConnect 插件已安装并启用（默认端口 8765）

**导入命令**：

```bash
# 预览模式（推荐先预览）
python main.py cards/<文件名>.json --preview

# 正式导入
python main.py cards/<文件名>.json --deck "<牌组名称>"
```

**参数说明**：

| 参数 | 必填 | 默认值 | 说明 |
|------|------|--------|------|
| `json_file` | ✅ | - | JSON 文件路径，相对于项目根目录 |
| `--deck` / `-d` | ❌ | `JSON导入` | 目标牌组名称 |
| `--batch` / `-b` | ❌ | `50` | 每批导入数量 |
| `--preview` / `-p` | ❌ | `false` | 仅预览，不实际导入 |

**导入流程**：

1. 先使用 `--preview` 预览前 5 张卡片，确认格式正确
2. 预览无误后，执行正式导入命令
3. 观察输出结果：
   - `成功导入 X 张卡片` → 完成
   - `错误日志已保存: ..._errors.json` → 检查错误文件并修复

### 步骤 3：验证与收尾

- 打开 Anki 查看目标牌组，确认卡片数量和类型正确
- 如有错误，修复 JSON 后重新导入（重复卡片会自动跳过）
- 导入完成后向用户汇报：成功数、失败数、牌组位置

## 项目路径

| 路径 | 说明 |
|------|------|
| `E:/STUDY/CodeForStudy/anki/` | 项目根目录 |
| `cards/` | JSON 卡片文件存放目录 |
| `main.py` | CLI 导入入口 |
| `skills/anki-card-generator.md` | 卡片生成规范 |

## 常见错误处理

| 错误 | 原因 | 解决 |
|------|------|------|
| `Connection refused` | Anki 未运行或 AnkiConnect 未安装 | 启动 Anki，安装插件代码 `2055492159` |
| `Model not found` | 模板未同步到 Anki | 运行 `cd card_template && python update_card_template.py` |
| `Invalid JSON` | JSON 格式错误 | 检查是否包含 Markdown 代码块标记或尾随逗号 |
| `Cloze deletion not found` | cloze 语法错误 | 确认使用 `[[c1::内容]]` 而非 `{{c1::}}` |
| `Duplicate card` | 同牌组+同模板+同正面内容已存在 | 正常现象，会自动跳过 |

## 示例完整流程

```
用户：帮我把这段血液系统笔记做成 Anki 卡片

AI：请确认你要将卡片导入到哪个牌组？（例如：医学::血液系统）

用户：医学::血液系统

AI：[生成卡片 JSON 并保存到 cards/blood_system_2026-05-18.json]
    [执行预览] python main.py cards/blood_system_2026-05-18.json --preview
    [执行导入] python main.py cards/blood_system_2026-05-18.json --deck "医学::血液系统"
    
    导入完成！成功 15 张卡片到牌组「医学::血液系统」
    - 问答题 5 张
    - 填空题 6 张
    - 选择题 4 张
```
