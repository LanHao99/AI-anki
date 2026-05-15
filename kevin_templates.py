"""
Kevin 系列 Anki 模板的完整定义
包含 Kevin Choice Card v3、Kevin Text QA Card v3、Kevin Text Cloze v5
"""

from typing import Dict, List, Any

# ============================================================
# 公共样式（三模板共享部分通用样式）
# ============================================================
COMMON_CSS = """
/* ========== 基础重置与布局 ========== */
.card {
  font-family: "Segoe UI", "Microsoft YaHei", "PingFang SC", sans-serif;
  font-size: 18px;
  line-height: 1.7;
  color: #333;
  background: #fafafa;
  padding: 20px;
  max-width: 720px;
  margin: 0 auto;
}

/* ========== 图片容器 ========== */
.img-box {
  text-align: center;
  margin-bottom: 16px;
}
.img-box img {
  max-width: 100%;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

/* ========== 来源与标签 ========== */
.source {
  margin-top: 20px;
  font-size: 13px;
  color: #999;
  text-align: right;
  border-top: 1px solid #eee;
  padding-top: 10px;
}

.tag-list {
  margin-top: 12px;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.tag-item {
  display: inline-block;
  padding: 3px 10px;
  background: #e3f2fd;
  color: #1976d2;
  border-radius: 12px;
  font-size: 12px;
}

/* ========== 夜间模式适配 ========== */
.nightMode .card { background: #1a1a1a; color: #ddd; }
.nightMode .source { color: #777; border-color: #333; }
"""

# ============================================================
# 1. Kevin Choice Card v3
# ============================================================
CHOICE_CSS = COMMON_CSS + """
/* ---------- 题干 ---------- */
.question {
  font-size: 1.15em;
  font-weight: 600;
  color: #222;
  margin-bottom: 20px;
  padding: 14px 16px;
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}

/* ---------- 选项列表 ---------- */
.options {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.option {
  display: flex;
  align-items: flex-start;
  padding: 12px 16px;
  background: #fff;
  border: 2px solid #e0e0e0;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: 16px;
}

.option:hover {
  border-color: #64b5f6;
  background: #f5fbff;
  transform: translateX(4px);
}

.option-letter {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  background: #eceff1;
  border-radius: 50%;
  font-weight: 700;
  font-size: 14px;
  color: #546e7a;
  margin-right: 12px;
  flex-shrink: 0;
}

/* ---------- 状态样式 ---------- */
.option.correct {
  border-color: #4caf50;
  background: #e8f5e9;
}
.option.correct .option-letter {
  background: #4caf50;
  color: #fff;
}

.option.wrong {
  border-color: #f44336;
  background: #ffebee;
}
.option.wrong .option-letter {
  background: #f44336;
  color: #fff;
}

/* ---------- 答案反馈区 ---------- */
.feedback {
  margin-top: 16px;
  padding: 14px 16px;
  border-radius: 10px;
  font-weight: 600;
  text-align: center;
}
.feedback.correct {
  background: #e8f5e9;
  color: #2e7d32;
}
.feedback.wrong {
  background: #ffebee;
  color: #c62828;
}

/* ---------- 解析与补充 ---------- */
.explanation, .extra-info {
  margin-top: 18px;
  padding: 14px 16px;
  border-radius: 10px;
  background: #fff;
  box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}
.explanation { border-left: 4px solid #ff9800; }
.extra-info { border-left: 4px solid #2196f3; }

.section-title {
  font-weight: 700;
  font-size: 14px;
  color: #666;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 8px;
}

/* ---------- 答案展示区 ---------- */
.answer-section {
  margin-top: 18px;
  padding: 14px 16px;
  background: #e8f5e9;
  border-radius: 10px;
  display: flex;
  align-items: center;
  gap: 10px;
}
.answer-section .label {
  font-weight: 700;
  color: #2e7d32;
}
.answer-section .correct-answer {
  font-weight: 700;
  color: #1b5e20;
  font-size: 1.1em;
}
"""

CHOICE_FRONT = r"""
<div class="card-content">
  <div class="question">{{Question}}</div>

  <div class="options" id="choice-options">
    {{Options}}
  </div>

  <div id="choice-feedback" class="feedback" style="display:none;"></div>
</div>

<script>
(function() {
  var container = document.getElementById('choice-options');
  if (!container) return;
  var raw = container.innerHTML.trim();
  if (!raw) return;

  // 解析选项：按 A. B. C. D. 或 1. 2. 3. 4. 分割
  var lines = raw.split(/\n+/).filter(function(l){ return l.trim(); });
  var opts = [];
  var letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';

  for (var i = 0; i < lines.length; i++) {
    var line = lines[i].trim();
    // 移除前缀如 "A." "1." 等
    var clean = line.replace(/^[A-Z][.．]\s*/, '').replace(/^\d+[.．]\s*/, '');
    opts.push(clean);
  }

  var html = '';
  for (var j = 0; j < opts.length; j++) {
    html += '<div class="option" data-index="' + j + '">' +
            '<span class="option-letter">' + letters[j] + '</span>' +
            '<span class="option-text">' + opts[j] + '</span>' +
            '</div>';
  }
  container.innerHTML = html;

  // 点击交互
  var correct = '{{Correct}}'.trim();
  var feedback = document.getElementById('choice-feedback');
  var answered = false;

  container.querySelectorAll('.option').forEach(function(el) {
    el.addEventListener('click', function() {
      if (answered) return;
      answered = true;
      var idx = parseInt(this.getAttribute('data-index'));
      var chosen = letters[idx];
      var isCorrect = (chosen === correct);

      // 标记选择
      this.classList.add(isCorrect ? 'correct' : 'wrong');

      // 标记正确答案
      container.querySelectorAll('.option').forEach(function(opt, i) {
        if (letters[i] === correct && !opt.classList.contains('correct')) {
          opt.classList.add('correct');
        }
      });

      // 显示反馈
      feedback.style.display = 'block';
      feedback.className = 'feedback ' + (isCorrect ? 'correct' : 'wrong');
      feedback.innerHTML = isCorrect ? '✅ 回答正确！' : '❌ 回答错误，正确答案是 ' + correct;
    });
  });
})();
</script>
"""

CHOICE_BACK = """
<div class="card-content">
  <div class="question">{{Question}}</div>

  <div class="options">
    {{Options}}
  </div>

  <div class="answer-section">
    <span class="label">正确答案：</span>
    <span class="correct-answer">{{Correct}}</span>
  </div>

  {{#Explanation}}
  <div class="explanation">
    <div class="section-title">解析</div>
    <div>{{Explanation}}</div>
  </div>
  {{/Explanation}}

  {{#Extra}}
  <div class="extra-info">
    <div class="section-title">补充</div>
    <div>{{Extra}}</div>
  </div>
  {{/Extra}}

  {{#Source}}
  <div class="source">来源：{{Source}}</div>
  {{/Source}}
</div>
"""

# ============================================================
# 2. Kevin Text QA Card v3
# ============================================================
QA_CSS = COMMON_CSS + """
/* ---------- Q/A 区域 ---------- */
.qa-box {
  display: flex;
  gap: 14px;
  padding: 16px;
  border-radius: 12px;
  margin-bottom: 14px;
  background: #fff;
  box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}

.qa-box .badge {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  font-weight: 700;
  font-size: 15px;
  color: #fff;
  flex-shrink: 0;
}

.qa-box .content {
  flex: 1;
  font-size: 16px;
}

.question-box { border-left: 5px solid #ff9800; }
.question-box .badge { background: #ff9800; }

.answer-box { border-left: 5px solid #4caf50; }
.answer-box .badge { background: #4caf50; }

.extra-box { border-left: 5px solid #2196f3; }
.extra-box .badge { background: #2196f3; }

/* ---------- 提示区 ---------- */
.hint-box {
  text-align: center;
  padding: 40px 20px;
  color: #aaa;
  font-style: italic;
}

/* ---------- 关键内容高亮 ---------- */
.cloze-highlight {
  font-weight: 700;
  color: #e65100;
  background: #fff3e0;
  padding: 2px 6px;
  border-radius: 4px;
}
"""

QA_FRONT = """
<div class="card-content">
  <div class="qa-box question-box">
    <div class="badge">Q</div>
    <div class="content">{{Question}}</div>
  </div>

  <div class="hint-box">按 空格 或点击显示答案</div>
</div>
"""

QA_BACK = """
<div class="card-content">
  <div class="qa-box question-box">
    <div class="badge">Q</div>
    <div class="content">{{Question}}</div>
  </div>

  <div class="qa-box answer-box">
    <div class="badge">A</div>
    <div class="content">{{Answer}}</div>
  </div>

  {{#Extra}}
  <div class="qa-box extra-box">
    <div class="badge">+</div>
    <div class="content">{{Extra}}</div>
  </div>
  {{/Extra}}

  {{#Source}}
  <div class="source">来源：{{Source}}</div>
  {{/Source}}
</div>
"""

# ============================================================
# 3. Kevin Text Cloze v5
# ============================================================
CLOZE_CSS = COMMON_CSS + """
/* ---------- 正文区域 ---------- */
.text-content {
  font-size: 1.1em;
  line-height: 1.9;
  padding: 20px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}

/* ---------- Cloze 填空样式（正面隐藏） ---------- */
.cloze {
  font-weight: 700;
  color: #1976d2;
  background: #e3f2fd;
  padding: 2px 8px;
  border-radius: 5px;
  cursor: help;
}

/* ---------- Cloze 揭示样式（背面显示） ---------- */
.cloze-revealed,
.nightMode .cloze-revealed {
  font-weight: 700;
  color: #2e7d32;
  background: #e8f5e9;
  padding: 2px 8px;
  border-radius: 5px;
  border-bottom: 2px solid #4caf50;
}

/* ---------- 额外信息 ---------- */
.extra-section {
  margin-top: 18px;
  padding: 14px 16px;
  background: #fff;
  border-radius: 12px;
  border-left: 5px solid #2196f3;
  box-shadow: 0 1px 4px rgba(0,0,0,0.06);
}
.extra-section .section-title {
  font-weight: 700;
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}
"""

CLOZE_FRONT = """
<div class="card-content">
  <div class="text-content">
    {{cloze:Text}}
  </div>
</div>
"""

CLOZE_BACK = """
<div class="card-content">
  <div class="text-content">
    {{cloze:Text}}
  </div>

  {{#Extra}}
  <div class="extra-section">
    <div class="section-title">补充说明</div>
    <div>{{Extra}}</div>
  </div>
  {{/Extra}}

  {{#Source}}
  <div class="source">来源：{{Source}}</div>
  {{/Source}}
</div>
"""

# ============================================================
# 模型配置汇总
# ============================================================

MODEL_CONFIGS: Dict[str, Dict[str, Any]] = {
    "Kevin Choice Card v3": {
        "fields": ["Question", "Options", "Correct", "Explanation", "Extra", "Source", "Image", "Tags"],
        "css": CHOICE_CSS,
        "templates": [
            {"name": "Choice", "front": CHOICE_FRONT, "back": CHOICE_BACK}
        ],
        "model_type": "standard",
    },
    "Kevin Text QA Card v3": {
        "fields": ["Question", "Answer", "Extra", "Source", "Image", "Tags"],
        "css": QA_CSS,
        "templates": [
            {"name": "QA", "front": QA_FRONT, "back": QA_BACK}
        ],
        "model_type": "standard",
    },
    "Kevin Text Cloze v5": {
        "fields": ["Text", "Extra", "Source", "Tags"],
        "css": CLOZE_CSS,
        "templates": [
            {"name": "Cloze", "front": CLOZE_FRONT, "back": CLOZE_BACK}
        ],
        "model_type": "cloze",
    },
}


def get_model_config(model_name: str) -> Dict[str, Any]:
    """获取指定模型的配置"""
    if model_name not in MODEL_CONFIGS:
        raise ValueError(f"未知模型: {model_name}。可用: {list(MODEL_CONFIGS.keys())}")
    return MODEL_CONFIGS[model_name]


def list_models() -> List[str]:
    """列出所有可用模型名称"""
    return list(MODEL_CONFIGS.keys())
