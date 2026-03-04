import logging
import time
import traceback
from datetime import datetime
import azure.functions as func
import azure.durable_functions as df
from agent_framework.azure import AgentFunctionApp

from activities import operator_activities
from applications.orchestrators import operator_orchestrator, research_workflow_orchestrator
from entities import session


def create_operator_app(app: AgentFunctionApp):
    @app.route(route="operator/{function_name}")
    @app.durable_client_input(client_name="client")
    async def operator_http_start(req: func.HttpRequest, client: df.DurableOrchestrationClient):
        start = time.perf_counter()
        function_name = req.route_params.get("function_name")
        logging.info(f"HTTP trigger function processed a request for orchestrator: {function_name} with data: {req.get_body().decode()}")
        try:
            instance_id = await client.start_new(orchestration_function_name=function_name, client_input=req.get_json())
            response = await client.wait_for_completion_or_create_check_status_response(req, instance_id, timeout_in_milliseconds=600000)
            return response
        except Exception as e:
            stack = traceback.format_exception(type(e), value=e, tb=e.__traceback__)
            logging.error(f"Error occurred: {e}\n{''.join(stack)}", exc_info=e, stack_info=True)
            return func.HttpResponse(
                body=f"internal server error: {e}", 
                status_code=500,
                mimetype="application/json",
            )
        finally:
            end = time.perf_counter()
            logging.info(f"TIME={datetime.now()}, METHOD=operator/{function_name}, DURATION={round((end - start) * 1000)}ms")
    
    
    @app.orchestration_trigger(context_name="context")
    def operator_orchestration(context: df.DurableOrchestrationContext):
        start = time.perf_counter()
        logging.info("Operator orchestrator started.")
        try:
            operator_agent = app.get_agent(context, "OperatorAgent")
            return (yield from operator_orchestrator.main(context, agents={
                "operator_agent": operator_agent,
            }))
        except Exception as e:
            logging.error(f"Error in operator_orchestrator: {e}", exc_info=e, stack_info=True)
        finally:
            end = time.perf_counter()
            logging.info(f"TIME={datetime.now()}, METHOD=operator_orchestrator, DURATION={round((end - start) * 1000)}ms")

    @app.orchestration_trigger(context_name="context")
    def research_workflow_orchestration(context: df.DurableOrchestrationContext):
        start = time.perf_counter()
        logging.info("ResearchWorkflow orchestrator started.")
        try:
            research_workflow_agent = app.get_agent(context, "ResearchWorkflowAgent")
            return (yield from research_workflow_orchestrator.main(context, agents={
                "research_workflow_agent": research_workflow_agent,
            }))
        except Exception as e:
            logging.error(f"Error in research_workflow_orchestrator: {e}", exc_info=e, stack_info=True)
        finally:
            end = time.perf_counter()
            logging.info(f"TIME={datetime.now()}, METHOD=research_workflow_orchestrator, DURATION={round((end - start) * 1000)}ms")

    
    @app.activity_trigger(input_name="text")
    async def check_response(text: str):
        return await operator_activities.check_response(text)
    

    @app.entity_trigger(context_name="context", entity_name="Session")
    def Session(context: df.DurableEntityContext):
        logging.info("Session entity triggered.")
        return session.Session(context)

    
    return app