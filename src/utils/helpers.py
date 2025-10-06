import json


def create_keyboard(buttons):
    keyboard = {
        "one_time": False,
        "buttons": []
    }

    for row in buttons:
        keyboard_row = []
        for button in row:
            keyboard_row.append({
                "action": {
                    "type": "text",
                    "label": button["label"],
                    "payload": json.dumps(button["payload"])
                },
                "color": "primary"
            })
        keyboard["buttons"].append(keyboard_row)

    return json.dumps(keyboard, ensure_ascii=False)