import os

from agents.operator_agent import create_agent as create_operator_agent
from agents.research_workflow_agent import create_agent as create_research_workflow_agent

LLM_ENDPOINT = os.environ.get("LLM_ENDPOINT")
LLM_API_KEY = os.environ.get("LLM_API_KEY")
LLM_MODEL_ID = os.environ.get("LLM_MODEL_ID")

def create_agents():
    operator_agent = create_operator_agent(
        llm_params={
            "llm_endpoint": LLM_ENDPOINT,
            "api_key": LLM_API_KEY,
            "model_id": LLM_MODEL_ID,
        },
    )
    research_workflow_agent = create_research_workflow_agent(
        llm_params={
            "llm_endpoint": LLM_ENDPOINT,
            "api_key": LLM_API_KEY,
            "model_id": LLM_MODEL_ID,
        },
    )
    return [operator_agent, research_workflow_agent]
