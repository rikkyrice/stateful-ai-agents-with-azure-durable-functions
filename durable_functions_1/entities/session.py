import logging
import azure.durable_functions as df

def Session(context: df.DurableEntityContext):
    current_value: dict = context.get_state(lambda: {"session_id": None, "iteration": 0})
    operation = context.operation_name
    if operation == "update":
        input = context.get_input()
        current_value.update(input)
    elif operation == "deactivate":
        current_value["session_id"] = None
        current_value["iteration"] = 0
    elif operation == "increment_iteration":
        input = int(context.get_input())
        current_value["iteration"] += 1
        if current_value["iteration"] >= input:
            context.set_result(False)
        else:
            context.set_result(True)
    elif operation == "get":
        context.set_result(current_value)
    context.set_state(current_value)
    