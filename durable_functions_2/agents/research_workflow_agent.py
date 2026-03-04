from agent_framework import (
    ChatAgent,
    GroupChatBuilder,
)
from agent_framework.openai import OpenAIChatClient
from openai import AsyncOpenAI

def create_agent(llm_params: dict) -> dict:
    researcher = ChatAgent(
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
        name="Researcher",
        description="Collects relevant background information.",
        instructions="Gather concise facts that help answer the question. Be brief and factual.",
    )

    # Create a writer agent
    writer = ChatAgent(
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
        name="Writer",
        description="Synthesizes polished answers using gathered information.",
        instructions="Compose clear, structured answers using any notes provided. Be comprehensive.",
    )

    # Create orchestrator agent for speaker selection
    orchestrator_agent = ChatAgent(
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
        name="Orchestrator",
        description="Coordinates multi-agent collaboration by selecting speakers",
        instructions="""
    You coordinate a team conversation to solve the user's task.

    Guidelines:
    - Start with Researcher to gather information
    - Then have Writer synthesize the final answer
    - If you need more information from User, finish the current turn and generate a response to ask the user for more details
    - Only finish after both have contributed meaningfully
    """,
    )

    # Build group chat with agent-based orchestrator
    workflow = (
        GroupChatBuilder()
        .participants(
            [
                researcher, 
                writer,
            ],
        )
        .with_termination_condition(
            lambda messages: sum(1 for msg in messages if getattr(msg.role, "value", msg.role) == "assistant") >= 3
        )
        .with_orchestrator(agent=orchestrator_agent)
        .build()
    )

    return workflow.as_agent(name="ResearchWorkflowAgent")
