import os
import logging
import json
from typing import Any, Dict
from openai import OpenAI

logger = logging.getLogger(__name__)


class DeepSeekChatService:
    def __init__(self) -> None:
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.client = None
        if self.api_key:
            try:
                self.client = OpenAI(
                    api_key=self.api_key,
                    base_url="https://api.deepseek.com",
                )
            except Exception as e:
                logger.error(f"Failed to initialize DeepSeek client: {e}")
                self.client = None
        else:
            logger.warning("DEEPSEEK_API_KEY not set, chatbot will use fallback responses")

    async def generate_reply(self, message: str, context: Dict[str, Any]) -> str:
        if not self.client:
            return (
                "I can help with your learning plan, but the AI service isn't configured yet. "
                "Please set DEEPSEEK_API_KEY and try again."
            )

        try:
            context_json = json.dumps(context, default=str)
            system_prompt = (
                "You are an AI learning assistant for EduTube. "
                "Use the provided user context from the database (profile, interests, skills, recent activity). "
                "Give concise, actionable guidance and recommend next steps or topics. "
                "If context is missing, ask a clarifying question."
            )
            user_prompt = (
                f"User message: {message}\n\n"
                f"User context (JSON): {context_json}"
            )

            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.6,
                max_tokens=600,
            )

            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Chat generation error: {e}")
            return "Sorry, I couldn't generate a response right now. Please try again."


chat_service = DeepSeekChatService()
