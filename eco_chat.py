def eco_chat(user_message):

    message = user_message.lower()

    if "plastic" in message:
        return {
            "response": "Reducing plastic waste supports SDG 12 - Responsible Consumption."
        }

    elif "climate" in message or "emission" in message:
        return {
            "response": "Lowering emissions supports SDG 13 - Climate Action."
        }

    elif "tree" in message or "plant" in message:
        return {
            "response": "Planting trees supports SDG 15 - Life on Land."
        }

    else:
        return {
            "response": "Try helping the environment by reducing waste, planting trees, or lowering emissions!"
        }
