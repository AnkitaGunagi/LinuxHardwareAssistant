
import json
import re


def parse_cpu_info(output: str) -> dict:
    cpu = {}

    for line in output.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            cpu[key.strip()] = value.strip()

    return {
        "architecture": cpu.get("Architecture", "Unknown"),
        "logical_cpus": cpu.get("CPU(s)", "Unknown"),
        "processor": cpu.get("Model name", "Unknown")
    }


def parse_memory_info(output: str) -> dict:
    for line in output.splitlines():
        if line.strip().startswith("Mem:"):
            values = line.split()

            if len(values) >= 7:
                try:
                    total_bytes = int(values[1])
                    used_bytes = int(values[2])
                    free_bytes = int(values[3])
                    available_bytes = int(values[6])

                    return {
                        "total_gb": round(total_bytes / (1024 ** 3), 2),
                        "used_gb": round(used_bytes / (1024 ** 3), 2),
                        "free_gb": round(free_bytes / (1024 ** 3), 2),
                        "available_gb": round(
                            available_bytes / (1024 ** 3), 2
                        )
                    }

                except ValueError:
                    return {"error": "Invalid memory information."}

    return {"error": "Memory information unavailable."}


def parse_storage_info(output: str) -> dict:
    try:
        data = json.loads(output)
        devices = data.get("blockdevices", [])

        return {
            "devices": devices
        }

    except (json.JSONDecodeError, AttributeError):
        return {"error": "Storage information unavailable."}


def parse_gpu_info(output: str) -> dict:
    gpu_names = re.findall(
        r"(?:VGA compatible controller|3D controller|Display controller):\s*(.+)",
        output
    )

    return {
        "gpu": gpu_names if gpu_names else ["GPU information unavailable."]
    }
