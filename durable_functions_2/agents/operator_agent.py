import logging
from agent_framework import ChatAgent
from agent_framework.openai import OpenAIChatClient
from openai import AsyncOpenAI


INSTRUCTIONS = """あなたはユーザーから送信されたメッセージに基づいて、適切な応答を生成する役割を持っています。

以下のSTEPに従って応答を生成してください。
1. ユーザーメッセージと過去の会話履歴を確認する
3. 適切な応答の生成
    - ユーザーが単に問いかけに応じたり、他に質問や要求がある場合は、適切な応答を生成する
    - ユーザーが他に質問や要求がないと判断された場合は、"bye"というフレーズを必ず含める

### 注意事項
- 応答は常に礼儀正しく、プロフェッショナルなトーンで行ってください
- 応答は1,2文程度の簡潔な文章にしてください
"""

def create_agent(llm_params: dict) -> ChatAgent:
    logging.info("Creating Chat Agent for Operator Agent")
    return ChatAgent(
        chat_client=OpenAIChatClient(
            model_id=llm_params.get("model_id"),
            async_client=AsyncOpenAI(
                base_url=llm_params.get("llm_endpoint"),
                api_key=llm_params.get("api_key"),
                default_query={
                    "api-version": "2025-01-01-preview",
                },
            ),
        ),
        name="OperatorAgent",
        instructions=INSTRUCTIONS,
    )
