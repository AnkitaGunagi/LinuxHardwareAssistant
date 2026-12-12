
import json
import ollama

from app.tools import execute_system_tool
from app.hardware import (
    parse_cpu_info,
    parse_memory_info,
    parse_storage_info,
    parse_gpu_info,
)


MODEL = "qwen2.5:1.5b"

SYSTEM_PROMPT = """
You are a Linux Hardware Q&A Assistant.

Always use hardware tools to obtain actual hardware information.
Never invent hardware specifications.
If information is unavailable, clearly say so.
Remember previous conversation context.
Never request or execute arbitrary shell commands.
Some Linux hardware information may describe WSL virtual devices.
Explain results in simple English.
"""

ALLOWED_TOOL_NAMES = {
    "get_cpu_info",
    "get_memory_info",
    "get_block_devices",
    "get_gpu_info",
}

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_cpu_info",
            "description": "Get CPU and processor information.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_memory_info",
            "description": "Get RAM and memory information.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_block_devices",
            "description": "Get SSD, HDD, storage and disk information.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_gpu_info",
            "description": "Get GPU, graphics card and display adapter information using lspci.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


def get_hardware_data(tool_name):

    parsers = {
        "get_cpu_info": parse_cpu_info,
        "get_memory_info": parse_memory_info,
        "get_block_devices": parse_storage_info,
        "get_gpu_info": parse_gpu_info,
    }

    if tool_name not in ALLOWED_TOOL_NAMES:
        return {"error": "Unknown hardware tool."}

    output = execute_system_tool(tool_name)

    if output.startswith("ERROR:"):
        return {"error": output}

    return parsers[tool_name](output)


def answer_question(question, conversation):

    question_lower = question.lower()

    # Reliable GPU fallback: do not depend only on AI tool selection.
    gpu_keywords = [
        "gpu",
        "graphics",
        "video card",
        "display adapter",
        "graphics processor",
    ]

    if any(word in question_lower for word in gpu_keywords):

        data = get_hardware_data("get_gpu_info")

        conversation.append({
            "role": "user",
            "content": question,
        })

        response = ollama.chat(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        "Explain these actual GPU details in simple English. "
                        "Do not invent specifications. "
                        "Mention if the device is virtualized. "
                        "Hardware data: " + json.dumps(data)
                    ),
                },
            ],
        )

        conversation.append({
            "role": "assistant",
            "content": response.message.content,
        })

        return response.message.content

    conversation.append({
        "role": "user",
        "content": question,
    })

    try:

        response = ollama.chat(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *conversation,
            ],
            tools=TOOLS,
        )

        assistant_message = response.message

        if assistant_message.tool_calls:

            conversation.append(assistant_message)

            for tool_call in assistant_message.tool_calls:

                tool_name = tool_call.function.name

                if tool_name not in ALLOWED_TOOL_NAMES:
                    result = {"error": "Tool is not allowed."}

                elif tool_call.function.arguments:
                    result = {"error": "Tool arguments are not allowed."}

                else:
                    result = get_hardware_data(tool_name)

                conversation.append({
                    "role": "tool",
                    "tool_name": tool_name,
                    "content": json.dumps(result),
                })

            response = ollama.chat(
                model=MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    *conversation,
                ],
                tools=TOOLS,
            )

            conversation.append(response.message)

            return response.message.content

        conversation.append(assistant_message)
        return assistant_message.content

    except Exception as error:
        return f"Unable to get an answer. Details: {error}"


def main():

    print("\n===== Linux Hardware Q&A Assistant =====")
    print("Ask about CPU, RAM, storage, or GPU.")
    print("Type 'exit' to quit.\n")

    conversation = []

    while True:

        question = input("You: ").strip()

        if question.lower() in ["exit", "quit"]:
            print("Assistant: Goodbye!")
            break

        if not question:
            continue

        answer = answer_question(question, conversation)

        print("Assistant:", answer)


if __name__ == "__main__":
    main()
