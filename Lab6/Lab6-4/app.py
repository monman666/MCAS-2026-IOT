
import os
import secrets
from pathlib import Path
from functools import wraps

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, jsonify
)
from dotenv import load_dotenv
from groq import Groq

# 讀取 Lab6 根目錄的 .env
load_dotenv(
    Path(__file__).resolve().parent.parent / ".env",
    override=True
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL", "openai/gpt-oss-120b"
)
SECRET_KEY = os.getenv("SECRET_KEY")

if not GROQ_API_KEY or not SECRET_KEY:
    raise RuntimeError("請確認 .env 金鑰設定")

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.config["SESSION_COOKIE_NAME"] = "lab6_groq_session"

client = Groq(api_key=GROQ_API_KEY)

USERS = {"admin": "1234"}

# 在伺服器端保存對話紀錄
conversations = {}


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if USERS.get(username) == password:
            session.clear()
            session["user"] = username
            session["conversation_id"] = secrets.token_hex(16)
            return redirect(url_for("chat"))

        return render_template(
            "login.html",
            error="帳號或密碼錯誤"
        )

    if "user" in session:
        return redirect(url_for("chat"))

    return render_template("login.html")


@app.route("/logout", methods=["GET", "POST"])
def logout():
    conversations.pop(
        session.get("conversation_id"), None
    )
    session.clear()
    return redirect(url_for("login"))


@app.route("/chat")
@login_required
def chat():
    return render_template(
        "chat.html",
        username=session["user"],
        user=session["user"]
    )


@app.route("/api/chat", methods=["POST"])
@login_required
def api_chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    if not message or len(message) > 2000:
        return jsonify({
            "error": "訊息不可為空或過長"
        }), 400

    conversation_id = session.setdefault(
        "conversation_id", secrets.token_hex(16)
    )

    history = conversations.get(conversation_id, [])

    messages = [
        {
            "role": "system",
            "content": "請使用繁體中文回答問題。"
        }
    ] + history + [
        {"role": "user", "content": message}
    ]

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages
        )

        reply = response.choices[0].message.content

        conversations[conversation_id] = (
            history + [
                {"role": "user", "content": message},
                {"role": "assistant", "content": reply}
            ]
        )[-20:]

        return jsonify({
            "reply": reply,
            "model": GROQ_MODEL
        })

    except Exception as error:
        print("[Groq API Error]", type(error).__name__)
        return jsonify({
            "error": "GPT-OSS API 呼叫失敗"
        }), 502


@app.route("/api/reset", methods=["POST"])
@app.route("/api/reset_chat", methods=["POST"])
@login_required
def reset_chat():
    conversations.pop(
        session.get("conversation_id"), None
    )
    session["conversation_id"] = secrets.token_hex(16)
    return jsonify({"success": True, "ok": True})


if __name__ == "__main__":
    print("=== Lab6 GPT-OSS-120B Server ===")
    print("Model:", GROQ_MODEL)
    print("Listening on port 3001")

    app.run(
        host="0.0.0.0",
        port=3001,
        debug=False
    )
