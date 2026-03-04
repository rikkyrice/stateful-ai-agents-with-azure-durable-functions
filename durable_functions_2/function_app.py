import os
import logging
from agent_framework.azure import AgentFunctionApp

from applications.apps.operator_app import create_operator_app
from agents.core import create_agents
from common.otel_utils import initiate_otel_configuration


LLM_ENDPOINT = os.environ.get("LLM_ENDPOINT")
LLM_API_KEY = os.environ.get("LLM_API_KEY")
LLM_MODEL_ID = os.environ.get("LLM_MODEL_ID")

def main():
    initiate_otel_configuration()
    
    agents = create_agents()

    _app = AgentFunctionApp(
        agents=agents,
    )

    _app = create_operator_app(_app)
    
    return _app


app = main()
