# app.py
from flask import Flask, request, jsonify
from flask_cors import CORS

from config import MIN_SIMILARITY, OUT_OF_SCOPE_MESSAGE
from search import search_engine

app = Flask(__name__)
CORS(app)  # เผื่ออยากเรียกจาก frontend หรือโปรเจคอื่น


@app.route("/")
def index():
    """
    หน้า root – ไว้เช็คว่าบริการรันอยู่
    """
    return jsonify(
        {
            "message": "Project Doc Bot is running (no external AI).",
            "info": "POST /api/chat with JSON: { 'message': '...' }",
        }
    )


@app.route("/health")
def health():
    """
    health-check endpoint (ใช้กับ Render หรือระบบ monitoring)
    """
    return jsonify({"status": "ok"})


@app.route("/api/chat", methods=["POST"])
def chat():
    """
    รับคำถามจากผู้ใช้ แล้วตอบด้วยการค้นหาใน docs (ไม่ใช้ LLM)
    Request body (JSON):
      {
        "message": "คำถามของผู้ใช้"
      }
    Response (JSON):
      {
        "answer": "...",
        "similarity": 0.xx,
        "source": "ชื่อไฟล์ใน docs/" หรือ null
      }
    """
    data = request.get_json(force=True, silent=True) or {}
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "Field 'message' is required."}), 400

    result = search_engine.answer(user_message)
    sim = result["similarity"]

    if sim < MIN_SIMILARITY:
        # ถ้าคล้ายเอกสารน้อยเกินไป -> ถือว่าออกนอกเรื่อง
        return jsonify(
            {
                "answer": OUT_OF_SCOPE_MESSAGE,
                "similarity": sim,
                "source": None,
            }
        )

    return jsonify(
        {
            "answer": result["answer"],
            "similarity": sim,
            "source": result["source"],
        }
    )


if __name__ == "__main__":
    # รันบนเครื่องตอน dev
    app.run(host="0.0.0.0", port=5000, debug=True)
