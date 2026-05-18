"""
模板实时预览工具
从 Anki 导出 Kevin 模板，生成独立的 HTML 预览文件，
可在浏览器中实时编辑字段内容和模板代码并立即看到效果。
"""

import json
import urllib.request
from typing import Dict, Any

ANKI_CONNECT_URL = "http://127.0.0.1:8765"


def invoke(action: str, **params) -> Any:
    req = json.dumps({"action": action, "params": params, "version": 6}).encode("utf-8")
    r = urllib.request.Request(
        ANKI_CONNECT_URL,
        data=req,
        headers={"Content-Type": "application/json"},
    )
    resp = json.load(urllib.request.urlopen(r))
    if resp.get("error"):
        raise Exception(f"AnkiConnect 错误: {resp['error']}")
    return resp["result"]


def get_model_info(model_name: str) -> Dict[str, Any]:
    """获取模型的完整信息：字段、CSS、模板"""
    fields = invoke("modelFieldNames", modelName=model_name)
    templates = invoke("modelTemplates", modelName=model_name)
    css = invoke("modelStyling", modelName=model_name).get("css", "")

    # 提取第一个模板
    first_key = list(templates.keys())[0]
    template = templates[first_key]

    return {
        "name": model_name,
        "fields": fields,
        "css": css,
        "front": template.get("Front", ""),
        "back": template.get("Back", ""),
    }


def escape_for_textarea(s: str) -> str:
    """转义字符串用于 textarea 内容，防止 </textarea> 截断"""
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_model_data(info: Dict[str, Any], idx: int) -> Dict[str, str]:
    """为每个模型构建默认字段值和模板内容"""
    default_fields = {}
    for f in info["fields"]:
        if f in ("Tags", "Image"):
            continue
        if f == "Question":
            default_fields[f] = "示例问题：这是什么问题？"
        elif f == "Front":
            default_fields[f] = "[[c1::填空内容]] 是解剖学中的重要结构。"
        elif f == "Options":
            default_fields[f] = "选项A||选项B||选项C||选项D"
        elif f == "Answers":
            default_fields[f] = "2"
        elif f == "Answer":
            default_fields[f] = "这是答案内容"
        elif f == "Back":
            default_fields[f] = "这是背面内容"
        elif f == "Hint":
            default_fields[f] = "提示信息"
        elif f in ("Notes", "Note"):
            default_fields[f] = "备注说明"
        elif f == "Remarks":
            default_fields[f] = "解析说明"
        elif f == "Correct":
            default_fields[f] = "B"
        elif f == "Explanation":
            default_fields[f] = "这是详细解析"
        elif f == "Extra":
            default_fields[f] = "补充信息"
        elif f == "Source":
            default_fields[f] = "来源：示例教材"
        elif f == "ID":
            default_fields[f] = ""
        elif f == "Mode":
            default_fields[f] = ""
        elif f == "Index":
            default_fields[f] = ""
        else:
            default_fields[f] = f"示例 {f}"

    return {
        "idx": str(idx),
        "name": info["name"],
        "safe_name": info["name"].replace(" ", "_").replace("-", "_"),
        "default_fields": escape_for_textarea(json.dumps(default_fields, ensure_ascii=False, indent=2)),
        "css": escape_for_textarea(info["css"]),
        "front": escape_for_textarea(info["front"]),
        "back": escape_for_textarea(info["back"]),
    }


# ============================================================
# HTML 模板 — 使用 {placeholder} 占位符，避免与 JS {{}} 冲突
# ============================================================
HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Anki Kevin 模板实时预览</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    margin: 0; padding: 20px;
    background: #f0f2f5;
  }}
  h1 {{ margin: 0 0 20px; font-size: 22px; color: #333; }}
  h3 {{ margin: 16px 0 8px; font-size: 15px; color: #555; }}

  .tabs {{
    display: flex; gap: 8px; margin-bottom: 16px;
    border-bottom: 2px solid #ddd; padding-bottom: 8px;
  }}
  .tab-btn {{
    padding: 8px 18px; border: none; background: #e0e0e0;
    border-radius: 6px 6px 0 0; cursor: pointer;
    font-size: 14px; color: #555;
  }}
  .tab-btn:hover {{ background: #d0d0d0; }}
  .tab-btn.active {{ background: #1976d2; color: #fff; }}

  .two-col {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 20px;
  }}
  @media (max-width: 1000px) {{
    .two-col {{ grid-template-columns: 1fr; }}
  }}

  .editor-col {{
    background: #fff; padding: 16px; border-radius: 10px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
  }}
  .preview-col {{
    background: #fff; padding: 16px; border-radius: 10px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
  }}

  textarea {{
    width: 100%; font-family: "Consolas", "Monaco", monospace;
    font-size: 13px; line-height: 1.5;
    border: 1px solid #ddd; border-radius: 6px;
    padding: 10px; resize: vertical;
  }}
  .fields-area {{ height: 160px; }}
  .code-area {{ height: 120px; }}

  .btn-row {{ margin-top: 12px; display: flex; gap: 10px; }}
  .btn {{
    padding: 8px 20px; border: none; border-radius: 6px;
    background: #1976d2; color: #fff; font-size: 14px;
    cursor: pointer;
  }}
  .btn:hover {{ background: #1565c0; }}
  .btn-secondary {{ background: #666; }}
  .btn-secondary:hover {{ background: #555; }}

  .preview-box {{
    border: 1px solid #ddd; border-radius: 8px;
    min-height: 300px; padding: 20px;
    background: #fafafa;
  }}
  .side-label {{
    font-size: 13px; color: #1976d2;
    background: #e3f2fd; padding: 2px 10px;
    border-radius: 12px; margin-left: 8px;
  }}
</style>
</head>
<body>
<h1>Anki Kevin 模板实时预览工具</h1>
<p style="color:#666;font-size:14px;margin-bottom:16px;">
  左侧编辑字段内容和模板代码，点击「渲染预览」即可在右侧查看效果。
  修改不会回写到 Anki，仅用于本地调试样式。
</p>

<div class="tabs">
{TABS_HTML}
</div>

{PANELS_HTML}

<script>
// 模型数据
const MODELS = {MODELS_JSON};
let currentSide = {{}};

function showTab(idx) {{
  document.querySelectorAll('.tab-panel').forEach(p => p.style.display = 'none');
  document.getElementById('panel-' + idx).style.display = 'block';
  document.querySelectorAll('.tab-btn').forEach((b, i) => {{
    b.classList.toggle('active', i === idx);
  }});
}}

function toggleSide(idx) {{
  currentSide[idx] = !currentSide[idx];
  renderPreview(idx);
}}

function renderPreview(idx) {{
  const fieldsRaw = document.getElementById('fields-' + idx).value;
  const css = document.getElementById('css-' + idx).value;
  const frontTpl = document.getElementById('front-' + idx).value;
  const backTpl = document.getElementById('back-' + idx).value;

  let fields = {{}};
  try {{
    fields = JSON.parse(fieldsRaw);
  }} catch (e) {{
    alert('字段 JSON 格式错误：' + e.message);
    return;
  }}

  const isBack = currentSide[idx];
  let html = isBack ? backTpl : frontTpl;

  // 替换 {{{{FieldName}}}} 变量
  for (const [key, val] of Object.entries(fields)) {{
    const regex = new RegExp('{{' + key + '}}', 'g');
    html = html.replace(regex, String(val));
  }}

  // 处理条件语法 {{{{#Field}}}}...{{{{/Field}}}}
  const condRegex = /{{#([^{{}}]+)}}([\\s\\S]*?){{\\/\\1}}/g;
  html = html.replace(condRegex, (match, fieldName, content) => {{
    return fields[fieldName] ? content : '';
  }});

  // 构建完整文档
  const fullHtml = '<style>' + css + '</style><div class="card">' + html + '</div>';

  const previewBox = document.getElementById('preview-' + idx);
  previewBox.innerHTML = fullHtml;

  // 执行内嵌脚本
  const scripts = previewBox.querySelectorAll('script');
  scripts.forEach(oldScript => {{
    const newScript = document.createElement('script');
    newScript.textContent = oldScript.textContent;
    oldScript.parentNode.replaceChild(newScript, oldScript);
  }});

  // 更新标签
  document.getElementById('side-label-' + idx).textContent = isBack ? '背面' : '正面';
}}

// 初始化
showTab(0);
for (let i = 0; i < MODELS.length; i++) {{
  currentSide[i] = false;
  renderPreview(i);
}}
</script>
</body>
</html>
"""


PANEL_TEMPLATE = """
    <div id="panel-{idx}" class="tab-panel" style="display:{display}">
      <div class="two-col">
        <div class="editor-col">
          <h3>字段内容 (JSON)</h3>
          <textarea id="fields-{idx}" class="fields-area">{default_fields}</textarea>

          <h3>CSS</h3>
          <textarea id="css-{idx}" class="code-area">{css}</textarea>

          <h3>正面模板 (Front HTML)</h3>
          <textarea id="front-{idx}" class="code-area">{front}</textarea>

          <h3>背面模板 (Back HTML)</h3>
          <textarea id="back-{idx}" class="code-area">{back}</textarea>

          <div class="btn-row">
            <button class="btn" onclick="renderPreview({idx})">渲染预览</button>
            <button class="btn btn-secondary" onclick="toggleSide({idx})">切换正/背面</button>
          </div>
        </div>

        <div class="preview-col">
          <h3>预览 <span id="side-label-{idx}" class="side-label">正面</span></h3>
          <div id="preview-{idx}" class="preview-box"></div>
        </div>
      </div>
    </div>
"""


def generate_preview_html(models_info: list) -> str:
    """生成预览 HTML 文件内容"""
    tabs = []
    panels = []
    models_data = []

    for idx, info in enumerate(models_info):
        data = build_model_data(info, idx)
        models_data.append({
            "name": info["name"],
            "fields": info["fields"],
        })

        tabs.append(f'<button class="tab-btn" onclick="showTab({idx})">{info["name"]}</button>')
        panels.append(PANEL_TEMPLATE.format(
            idx=idx,
            display="block" if idx == 0 else "none",
            default_fields=data["default_fields"],
            css=data["css"],
            front=data["front"],
            back=data["back"],
        ))

    return HTML_TEMPLATE.format(
        TABS_HTML="\n".join(tabs),
        PANELS_HTML="\n".join(panels),
        MODELS_JSON=json.dumps(models_data, ensure_ascii=False),
    )


def main():
    model_names = [
        "Kevin Text QA Card v3",
        "Kevin Text Cloze v5",
        "Kevin Choice Card v3",
    ]

    print("从 Anki 获取模板信息...")
    models_info = []
    for name in model_names:
        try:
            info = get_model_info(name)
            models_info.append(info)
            print(f"  OK {name}")
        except Exception as e:
            print(f"  ERR {name}: {e}")

    if not models_info:
        print("没有获取到任何模板信息，请确保 Anki 已启动且 AnkiConnect 可用。")
        return

    html = generate_preview_html(models_info)

    output_path = "anki_template_preview.html"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"\n预览文件已生成: {output_path}")
    print("用浏览器打开即可实时编辑和预览模板效果。")


if __name__ == "__main__":
    main()
