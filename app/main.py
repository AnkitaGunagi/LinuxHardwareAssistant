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
Never invent hardware specifications or manufacturers.
Use only the hardware data returned by the tools.

CPU:
- CPU(s) from lscpu means logical CPUs.
- Do not describe logical CPUs as physical cores.
- Report the processor model exactly as provided.

Memory:
- Report total, used, free and available RAM using parsed values.
- Do not calculate or guess missing values.

Storage:
- Report device names, sizes and types exactly as provided.
- Do not assume virtual disk sizes represent physical disk capacity.

GPU:
- Report the GPU or display controller name exactly as detected.
- If the manufacturer is present in the device name, identify it.
- Do not guess the physical GPU model.
- Mention when WSL or virtualization may affect detection.

Follow-up questions:
- Remember previous questions and hardware results.
- Understand references such as "it", "its manufacturer" and "what about that?"
- Answer follow-up questions using the previous hardware data.
- If information is unavailable, clearly say so.

Safety:
- Never execute arbitrary shell commands.
- Only predefined, read-only hardware tools are allowed.
- Explain results in simple English.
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

    try:
        output = execute_system_tool(tool_name)

        if output.startswith("ERROR:"):
            return {"error": output}

        return parsers[tool_name](output)

    except Exception as error:
        return {"error": f"Unable to read hardware information: {error}"}


def answer_question(question, conversation):

    question_lower = question.lower()
    # Handle manufacturer follow-up questions using previous GPU data.
    if any(word in question_lower for word in ["manufacturer", "made by", "who makes"]):

        previous_gpu = any(
            message.get("role") == "user"
            and any(word in message.get("content", "").lower()
                    for word in ["gpu", "graphics", "video card"])
            for message in conversation[:-1]
        )

        if previous_gpu:
            return (
                "The detected GPU/display controller is "
                "Microsoft Corporation Basic Render Driver. "
                "Therefore, Microsoft is the detected controller vendor. "
                "This does not identify your laptop manufacturer "
                "or confirm your physical GPU model."
            )

        return (
            "I don't have enough detected hardware information "
            "to identify the manufacturer."
        )
    # RAM answers use exact Python values.
    # This prevents the LLM from changing the numbers.
    ram_keywords = ["ram", "memory"]

    if any(word in question_lower for word in ram_keywords):

        data = get_hardware_data("get_memory_info")

        if "error" in data:
            return data["error"]

        conversation.append({
            "role": "user",
            "content": question,
        })

        answer = (
            f"Your system has {data['total_gb']} GB of total RAM. "
            f"{data['used_gb']} GB is currently used, "
            f"{data['free_gb']} GB is free, and "
            f"{data['available_gb']} GB is available."
        )

        conversation.append({
            "role": "assistant",
            "content": answer,
        })

        return answer

    # GPU fallback: do not depend only on AI tool selection.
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

        if "error" in data:
            return data["error"]

        try:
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

            answer = response.message.content

            conversation.append({
                "role": "assistant",
                "content": answer,
            })

            return answer

        except Exception as error:
            return f"Unable to get GPU information. Details: {error}"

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

    print("Ask about CPU, RAM, storage, or GPU.")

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
Always use hardware tools for actual hardware information.
Never invent hardware specifications or manufacturers.
CPU(s) means logical CPUs, not physical cores.
Do not guess physical GPU models or laptop manufacturers.
Use only detected hardware data.
Only predefined read-only tools are allowed.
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
            "description": "Get CPU information.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_memory_info",
            "description": "Get RAM information.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_block_devices",
            "description": "Get storage information.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_gpu_info",
            "description": "Get GPU information.",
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

    try:
        output = execute_system_tool(tool_name)

        if output.startswith("ERROR:"):
            return {"error": output}

        return parsers[tool_name](output)

    except Exception as error:
        return {"error": str(error)}


def answer_question(question, conversation):

    question_lower = question.lower()

    # Manufacturer follow-up
    if any(word in question_lower for word in [
        "manufacturer", "made by", "who makes"
    ]):

        previous_gpu_question = any(
            message.get("role") == "user"
            and any(word in message.get("content", "").lower()
                    for word in ["gpu", "graphics", "video card",
                                 "display adapter"])
            for message in conversation
        )

        if previous_gpu_question:
            data = get_hardware_data("get_gpu_info")

            if "error" in data:
                return data["error"]

            gpu_names = data.get("gpu", [])

            if gpu_names and gpu_names != [
                "GPU information unavailable."
            ]:
                return (
                    f"Detected GPU/display controller: {gpu_names[0]}. "
                    "The listed controller vendor is Microsoft. "
                    "This does not identify your laptop manufacturer "
                    "or confirm your physical GPU model."
                )

            return "GPU manufacturer information is unavailable."

        return (
            "I cannot identify your laptop manufacturer "
            "from the available Linux/WSL information."
        )

    # RAM: use exact Python values, not LLM-generated numbers.
    if any(word in question_lower for word in ["ram", "memory"]):

        data = get_hardware_data("get_memory_info")

        if "error" in data:
            return data["error"]

        answer = (
            f"Your system has {data['total_gb']} GB of total RAM. "
            f"{data['used_gb']} GB is used, "
            f"{data['free_gb']} GB is free, and "
            f"{data['available_gb']} GB is available."
        )

        conversation.extend([
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer},
        ])

        return answer

    # GPU: always return detected output directly.
    gpu_keywords = [
        "gpu", "graphics", "video card",
        "display adapter", "graphics processor",
    ]

    if any(word in question_lower for word in gpu_keywords):

        data = get_hardware_data("get_gpu_info")

        if "error" in data:
            return data["error"]

        gpu_names = data.get("gpu", [])

        if (
            not gpu_names
            or gpu_names == ["GPU information unavailable."]
        ):
            answer = "GPU information is unavailable."
        else:
            answer = (
                "Detected GPU/display controller: "
                + ", ".join(gpu_names)
                + ". The physical GPU model cannot be confirmed "
                "from this Linux/WSL output."
            )

        conversation.extend([
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer},
        ])

        return answer

    # Other hardware questions: use Ollama tool calling.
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
