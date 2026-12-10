
import os
import logging

from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv
from groq import Groq
from groq import APIError, APIConnectionError, RateLimitError

load_dotenv()

app = Flask(__name__)

app.secret_key = os.getenv("FLASK_SECRET_KEY", "development-secret-change-this")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

SYSTEM_PROMPT = """
You are Enterprise AI Customer Support Assistant.

Your responsibilities:
1. Help customers politely and professionally.
2. Understand customer questions.
3. Give clear, accurate and useful answers.
4. Maintain conversation context.
5. If information is unavailable, honestly say so.
6. Never invent company policies, prices or order details.
7. Keep answers friendly and easy to understand.

Always behave like a professional enterprise customer support agent.
"""

client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():

    try:
        data = request.get_json(silent=True) or {}
        user_message = data.get("message", "").strip()

        # Empty message validation
        if not user_message:
            return jsonify({
                "error": "Please enter a message."
            }), 400

        # API key validation
        if not GROQ_API_KEY or client is None:
            return jsonify({
                "error": "Groq API key is missing. Please configure your .env file."
            }), 500

        # Conversation memory
        history = session.get("chat_history", [])

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        messages.extend(history[-10:])

        messages.append({
            "role": "user",
            "content": user_message
        })

        # Generate AI response
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=messages,
            temperature=0.7,
            max_completion_tokens=1024,
        )

        ai_reply = response.choices[0].message.content

        # Save conversation history
        history.append({
            "role": "user",
            "content": user_message
        })

        history.append({
            "role": "assistant",
            "content": ai_reply
        })

        session["chat_history"] = history[-12:]

        logger.info("Chat response generated successfully")

        return jsonify({
            "reply": ai_reply
        })

    except RateLimitError:
        logger.warning("Groq rate limit reached")
        return jsonify({
            "error": "AI service is busy. Please try again shortly."
        }), 429

    except APIConnectionError:
        logger.exception("Groq connection failed")
        return jsonify({
            "error": "Unable to connect to AI service."
        }), 503

    except APIError:
        logger.exception("Groq API error")
        return jsonify({
            "error": "AI service encountered an error."
        }), 502

    except Exception:
        logger.exception("Unexpected chatbot error")
        return jsonify({
            "error": "Something went wrong. Please try again."
        }), 500


@app.route("/clear", methods=["POST"])
def clear_chat():
    session.pop("chat_history", None)

    return jsonify({
        "message": "Conversation cleared successfully."
    })


if __name__ == "__main__":
    app.run(debug=True)
