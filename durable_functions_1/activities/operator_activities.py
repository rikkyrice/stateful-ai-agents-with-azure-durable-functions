async def check_response(text: str) -> dict:
    if (
        "bye" in text.strip().lower()
    ):
        return {"is_completed": True}
    return {}
    
