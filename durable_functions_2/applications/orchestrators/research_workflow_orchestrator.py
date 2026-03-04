import logging
from agent_framework import AgentResponse, ChatMessage
from agent_framework_durabletask import AgentSessionId, DurableAIAgent, DurableAgentThread
import azure.durable_functions as df

from schemas.session import UserContext, SessionEntity, SessionId


MAX_ITERATION = 5

def main(context: df.DurableOrchestrationContext, agents: dict[str, DurableAIAgent]):
    user_ctx = UserContext.model_validate(context.get_input())
    user_input = user_ctx.input

    session_entity_id = df.EntityId("Session", user_ctx.user_id)
    session_raw = yield context.call_entity(session_entity_id, "get")
    session = SessionEntity.model_validate(session_raw)

    research_workflow_agent = agents["research_workflow_agent"]
    if session.session_id:
        thread = DurableAgentThread.from_session_id(AgentSessionId(name=session.session_id.name, key=session.session_id.key))
        response: AgentResponse = yield research_workflow_agent.run(
            messages=ChatMessage(role="user", text=user_input),
            thread=thread,
        )
    else:
        new_thread = research_workflow_agent.get_new_thread()
        session.session_id = SessionId(name=new_thread.session_id.name, key= new_thread.session_id.key)
        context.signal_entity(session_entity_id, "update", session.model_dump())

        extra_fixed_params = {
            "user_input": user_input,
            "today": user_ctx.timestamp,
        }
        response: AgentResponse = yield research_workflow_agent.run(
            messages=f"""{extra_fixed_params}""",
            thread=new_thread,
        )

    logging.info(f"ResearchWorkflowAgent response: {response.to_dict()}")

    checks = yield context.call_activity("check_response", response.text)
    if "is_completed" in checks:
        logging.info("ResearchWorkflowAgent is completed.")
        context.signal_entity(session_entity_id, "deactivate")
        return {
            "response": response.text,
            "usage_details": response.usage_details,
            "created_at": response.created_at,
        }

    succeeded = yield context.call_entity(session_entity_id, "increment_iteration", MAX_ITERATION)
    if not succeeded:
        logging.info("ResearchWorkflowAgent is completed.")
        context.signal_entity(session_entity_id, "deactivate")
        return {
            "response": response.text,
            "usage_details": response.usage_details,
            "created_at": response.created_at,
        }
    
    return {
        "response": response.text,
        "usage_details": response.usage_details,
        "created_at": response.created_at,
    }
            