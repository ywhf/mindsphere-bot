"""
思界教育 · 智能客服机器人
纯本地匹配版 —— 不依赖任何外部API，零成本运行
"""
from flask import Flask, render_template, request, jsonify
import json
import os
import uuid

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "sijie-bot-secret-key-2026")

# ─── 加载知识库 ───
with open("faq.json", "r", encoding="utf-8") as f:
    FAQ = json.load(f)

# ─── 会话简单存储（重启会丢失，生产环境建议用 Redis）───
sessions = {}

DEFAULT_REPLY = (
    "这个问题小思还在学习中～📚\n\n"
    "不过别担心，你可以：\n"
    "💬 加微信 mindspheresupport 直接问老师\n"
    "🧪 做免费判断力测试：mindsphere.website\n"
    "📞 工作时间周一至周五 9:00-18:00\n\n"
    "也可以换个关键词试试，比如「课程」「价格」「报名」「测试」～😊"
)


def match_faq(user_input: str) -> str | None:
    """
    在知识库里匹配关键词，返回最佳答案。
    匹配规则：统计命中的关键词数量，取最高分。
    至少命中1个关键词才返回，否则返回 None。
    """
    user_input_lower = user_input.lower()
    best_match = None
    best_score = 0

    for item in FAQ:
        score = 0
        for kw in item["keywords"]:
            if kw.lower() in user_input_lower:
                score += 1
        if score > best_score:
            best_score = score
            best_match = item["answer"]

    if best_score >= 1:
        return best_match
    return None


@app.route("/")
def index():
    """首页 —— 聊天界面"""
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    """处理用户消息，返回匹配的回答"""
    data = request.get_json()
    if not data:
        return jsonify({"reply": "请发送有效的消息～"}), 400

    user_input = data.get("message", "").strip()
    session_id = data.get("session_id", "default")

    if not user_input:
        return jsonify({"reply": "请告诉我你想了解什么～😊"})

    # 初始化会话（记录对话历史，虽然目前没用上但保留扩展性）
    if session_id not in sessions:
        sessions[session_id] = []
    sessions[session_id].append({"role": "user", "content": user_input})

    # ─── 核心：纯本地关键词匹配 ───
    reply = match_faq(user_input)

    if reply is None:
        reply = DEFAULT_REPLY

    sessions[session_id].append({"role": "assistant", "content": reply})

    return jsonify({"reply": reply})


@app.route("/reset", methods=["POST"])
def reset():
    """重置会话"""
    data = request.get_json()
    if not data:
        return jsonify({"reply": "请发送有效的请求～"}), 400

    session_id = data.get("session_id", "default")
    if session_id in sessions:
        del sessions[session_id]

    return jsonify({"reply": "对话已重置～有什么可以帮你的？😊"})


@app.route("/health")
def health():
    """健康检查接口（部署平台可能需要）"""
    return jsonify({"status": "ok", "faq_count": len(FAQ)})


@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "页面未找到"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "服务器内部错误"}), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    print(f"🚀 思界客服机器人启动成功！")
    print(f"📖 知识库条目：{len(FAQ)} 条")
    print(f"🌐 访问地址：http://localhost:{port}")
    print(f"💰 运行成本：¥0.00")
    app.run(host="0.0.0.0", port=port, debug=False)