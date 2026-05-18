"""
从 Anki 导出 LanHao 模板到 card_template/ 目录，
并生成可独立打开的 index.html 预览文件。
"""

import json
import re
import urllib.request
from pathlib import Path
from typing import Dict, Any, List, Tuple

ANKI_CONNECT_URL = "http://127.0.0.1:8765"
BASE_DIR = Path(__file__).parent

MAPPINGS = {
    "qa": "LanHao Text QA v1",
    "cloze": "LanHao Text Cloze v1",
    "choice": "LanHao Choice v1",
}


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


def extract_scripts_from_css(css: str) -> Tuple[str, List[str]]:
    """从 CSS 文本中提取 <script>...</script> 块，返回 (纯CSS, [script内容列表])"""
    pattern = re.compile(r"<script>(.*?)</script>", re.DOTALL)
    scripts = pattern.findall(css)
    clean_css = pattern.sub("", css).strip()
    return clean_css, scripts


def export_model(folder: str, model_name: str):
    """导出单个模型到子目录"""
    d = BASE_DIR / folder
    d.mkdir(exist_ok=True)

    templates = invoke("modelTemplates", modelName=model_name)
    first_key = list(templates.keys())[0]
    template = templates[first_key]
    raw_css = invoke("modelStyling", modelName=model_name).get("css", "")
    fields = invoke("modelFieldNames", modelName=model_name)

    # 提取 CSS 中混入的 <script> 块
    clean_css, scripts = extract_scripts_from_css(raw_css)

    (d / "front.html").write_text(template.get("Front", ""), encoding="utf-8")
    (d / "back.html").write_text(template.get("Back", ""), encoding="utf-8")
    (d / "style.css").write_text(clean_css, encoding="utf-8")

    # 保存提取出的 script 为独立文件
    for idx, script_content in enumerate(scripts, start=1):
        script_path = d / f"script_{idx}.js"
        script_path.write_text(script_content.strip(), encoding="utf-8")

    meta = {
        "model_name": model_name,
        "template_name": first_key,
        "fields": fields,
    }
    (d / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"  {folder}/")
    print(f"    front.html ({len(template.get('Front', ''))} chars)")
    print(f"    back.html  ({len(template.get('Back', ''))} chars)")
    print(f"    style.css  ({len(clean_css)} chars)")
    if scripts:
        print(f"    scripts    ({len(scripts)} 个)")
    return {
        "folder": folder,
        "model_name": model_name,
        "fields": fields,
        "front": template.get("Front", ""),
        "back": template.get("Back", ""),
        "css": raw_css,  # index.html 预览仍用原始 CSS（含 script）
    }


def generate_index_html(models_data: list) -> str:
    """生成独立的 index.html（所有资源内联，可直接浏览器打开）"""

    # 构建默认字段值
    default_fields_map = {}
    for m in models_data:
        defaults = {}
        for f in m["fields"]:
            if f in ("Tags", "Image"):
                continue
            if f == "Question":
                defaults[f] = "示例问题：这是什么问题？"
            elif f == "Front":
                defaults[f] = "[[c1::填空内容]] 是解剖学中的重要结构。"
            elif f == "Options":
                defaults[f] = "选项A||选项B||选项C||选项D"
            elif f == "Answers":
                defaults[f] = "2"
            elif f == "Answer":
                defaults[f] = "这是答案内容"
            elif f == "Back":
                defaults[f] = "这是背面内容"
            elif f == "Hint":
                defaults[f] = "提示信息"
            elif f in ("Notes", "Note"):
                defaults[f] = "备注说明"
            elif f == "Remarks":
                defaults[f] = "解析说明"
            elif f == "Correct":
                defaults[f] = "B"
            elif f == "Explanation":
                defaults[f] = "这是详细解析"
            elif f == "Extra":
                defaults[f] = "补充信息"
            elif f == "Source":
                defaults[f] = "来源：示例教材"
            elif f in ("ID", "Mode", "Index"):
                defaults[f] = ""
            else:
                defaults[f] = f"示例 {f}"
        default_fields_map[m["folder"]] = defaults

    # 构建标签页和面板
    tabs = []
    panels = []
    models_js = []

    for idx, m in enumerate(models_data):
        folder = m["folder"]
        safe_name = m["model_name"].replace(" ", "_")
        defaults_json = json.dumps(default_fields_map[folder], ensure_ascii=False)

        tabs.append(
            f'<button class="tab-btn" data-idx="{idx}">{m["model_name"]}</button>'
        )

        # 代码区用 textarea 展示，方便复制
        panels.append(f'''
<div id="panel-{idx}" class="tab-panel" style="display:{'block' if idx == 0 else 'none'}">
  <div class="grid-3col">
    <div class="code-block">
      <h4>front.html <span class="copy-btn" onclick="copyText('front-code-{idx}')">复制</span></h4>
      <textarea id="front-code-{idx}" class="code-area" readonly>{m["front"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")}</textarea>
    </div>
    <div class="code-block">
      <h4>back.html <span class="copy-btn" onclick="copyText('back-code-{idx}')">复制</span></h4>
      <textarea id="back-code-{idx}" class="code-area" readonly>{m["back"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")}</textarea>
    </div>
    <div class="code-block">
      <h4>style.css <span class="copy-btn" onclick="copyText('css-code-{idx}')">复制</span></h4>
      <textarea id="css-code-{idx}" class="code-area" readonly>{m["css"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")}</textarea>
    </div>
  </div>

  <div class="preview-section">
    <div class="editor-col">
      <h4>字段内容 (JSON) <span class="hint">修改后点渲染</span></h4>
      <textarea id="fields-{idx}" class="fields-area">{defaults_json}</textarea>
      <div class="btn-row">
        <button class="btn" onclick="renderPreview({idx})">渲染预览</button>
        <button class="btn btn-secondary" onclick="toggleSide({idx})">切换正/背面</button>
      </div>
    </div>
    <div class="preview-col">
      <h4>预览 <span id="side-label-{idx}" class="side-label">正面</span></h4>
      <div id="preview-{idx}" class="preview-box"></div>
    </div>
  </div>
</div>
''')

        models_js.append({
            "folder": folder,
            "name": m["model_name"],
            "fields": m["fields"],
        })

    tabs_html = "\n".join(tabs)
    panels_html = "\n".join(panels)
    models_json = json.dumps(models_js, ensure_ascii=False)

    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Anki LanHao 模板预览</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Microsoft YaHei", sans-serif;
    background: #f5f7fa; padding: 20px; color: #333;
  }}
  h1 {{ font-size: 22px; margin-bottom: 8px; }}
  .subtitle {{ color: #666; font-size: 14px; margin-bottom: 20px; }}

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

  .grid-3col {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;
    margin-bottom: 20px;
  }}
  @media (max-width: 1200px) {{
    .grid-3col {{ grid-template-columns: 1fr; }}
  }}

  .code-block {{
    background: #fff; border-radius: 10px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06); overflow: hidden;
  }}
  .code-block h4 {{
    background: #f0f0f0; padding: 10px 14px;
    font-size: 13px; color: #555;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .copy-btn {{
    background: #1976d2; color: #fff; padding: 2px 10px;
    border-radius: 4px; cursor: pointer; font-weight: normal;
  }}
  .copy-btn:hover {{ background: #1565c0; }}
  .code-area {{
    width: 100%; height: 220px;
    font-family: "Consolas", "Monaco", monospace; font-size: 12px;
    border: none; padding: 12px; resize: vertical;
    background: #fafafa; color: #333;
  }}

  .preview-section {{
    display: grid; grid-template-columns: 1fr 1fr; gap: 20px;
  }}
  @media (max-width: 1000px) {{
    .preview-section {{ grid-template-columns: 1fr; }}
  }}

  .editor-col, .preview-col {{
    background: #fff; padding: 16px; border-radius: 10px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.06);
  }}
  .editor-col h4, .preview-col h4 {{
    font-size: 15px; color: #555; margin-bottom: 10px;
    display: flex; justify-content: space-between; align-items: center;
  }}
  .hint {{ font-size: 12px; color: #999; font-weight: normal; }}

  .fields-area {{
    width: 100%; height: 180px;
    font-family: "Consolas", monospace; font-size: 13px;
    border: 1px solid #ddd; border-radius: 6px;
    padding: 10px; resize: vertical;
  }}

  .btn-row {{ margin-top: 12px; display: flex; gap: 10px; }}
  .btn {{
    padding: 8px 20px; border: none; border-radius: 6px;
    background: #1976d2; color: #fff; font-size: 14px; cursor: pointer;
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

  .tab-panel {{ animation: fadeIn 0.2s ease; }}
  @keyframes fadeIn {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
</style>
</head>
<body>
<h1>Anki LanHao 模板实时预览</h1>
<p class="subtitle">
  左侧为从 Anki 导出的原始模板文件，可直接复制粘贴回 Anki 编辑器。下方可修改字段 JSON 并实时渲染。
</p>

<div class="tabs">
{tabs_html}
</div>

{panels_html}

<script>
const MODELS = {models_json};
let currentSide = {{}};

// 标签页切换
document.querySelectorAll('.tab-btn').forEach((btn, i) => {{
  btn.addEventListener('click', () => showTab(i));
}});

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
  let fields = {{}};
  try {{
    fields = JSON.parse(fieldsRaw);
  }} catch (e) {{
    alert('字段 JSON 格式错误：' + e.message);
    return;
  }}

  const isBack = currentSide[idx];
  const model = MODELS[idx];
  
  // 从对应 textarea 读取模板
  let html = isBack
    ? document.getElementById('back-code-' + idx).value
    : document.getElementById('front-code-' + idx).value;
  const css = document.getElementById('css-code-' + idx).value;

  // 替换 {{{{FieldName}}}}
  for (const [key, val] of Object.entries(fields)) {{
    const regex = new RegExp('{{' + key + '}}', 'g');
    html = html.replace(regex, String(val));
  }}

  // 条件语法 {{{{#Field}}}}...{{{{/Field}}}}
  const condRegex = /{{#([^{{}}]+)}}([\\s\\S]*?){{\\/\\1}}/g;
  html = html.replace(condRegex, (match, fieldName, content) => {{
    return fields[fieldName] ? content : '';
  }});

  // 组装并渲染
  const fullHtml = '<style>' + css + '</style><div class="card">' + html + '</div>';
  const box = document.getElementById('preview-' + idx);
  box.innerHTML = fullHtml;

  // 执行内嵌脚本
  box.querySelectorAll('script').forEach(oldScript => {{
    const newScript = document.createElement('script');
    newScript.textContent = oldScript.textContent;
    oldScript.parentNode.replaceChild(newScript, oldScript);
  }});

  document.getElementById('side-label-' + idx).textContent = isBack ? '背面' : '正面';
}}

function copyText(id) {{
  const el = document.getElementById(id);
  el.select();
  document.execCommand('copy');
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
'''


def main():
    print("从 Anki 导出 LanHao 模板...")
    print("-" * 40)

    models_data = []
    for folder, model_name in MAPPINGS.items():
        try:
            data = export_model(folder, model_name)
            models_data.append(data)
        except Exception as e:
            print(f"  ERR {folder}: {e}")

    if not models_data:
        print("导出失败，请确保 Anki 已启动。")
        return

    print("-" * 40)
    print("生成 index.html...")
    index_html = generate_index_html(models_data)
    (BASE_DIR / "index.html").write_text(index_html, encoding="utf-8")
    print(f"  index.html ({len(index_html)} chars)")

    print("-" * 40)
    print(f"\n完成。文件位于: {BASE_DIR}")
    print("用浏览器打开 index.html 即可预览。")
    print("重新运行此脚本可从 Anki 刷新最新模板。")


if __name__ == "__main__":
    main()
