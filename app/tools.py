
import platform
import subprocess


# Only these pre-approved Linux commands are allowed.
ALLOWED_TOOLS = {
    "get_cpu_info": ["lscpu"],
    "get_memory_info": ["free", "-b"],
    "get_block_devices": [
        "lsblk", "-J",
        "-o", "NAME,SIZE,TYPE,MOUNTPOINT,MODEL,ROTA,TRAN"
    ],
    "get_gpu_info": ["lspci"]
}


# Sample Linux output for testing on Windows.
# These are demonstration values, not your actual laptop specifications.
SAMPLE_OUTPUTS = {
    "get_cpu_info": """
Architecture: x86_64
CPU(s): 8
Model name: Intel(R) Core(TM) i5 CPU
""",
    "get_memory_info": """
               total        used        free
Mem:     16777216000  4000000000  12000000000
Swap:     2000000000           0   2000000000
""",
    "get_block_devices": """
{
  "blockdevices": [
    {
      "name": "nvme0n1",
      "size": "512G",
      "type": "disk",
      "model": "Sample NVMe SSD",
      "tran": "nvme"
    }
  ]
}
""",
    "get_gpu_info": """
00:02.0 VGA compatible controller: Intel Corporation Integrated Graphics
"""
}


def execute_system_tool(tool_name: str) -> str:
    """Execute an approved Linux command safely."""

    if tool_name not in ALLOWED_TOOLS:
        raise ValueError("This system tool is not allowed.")

    # Use sample data when developing on Windows.
    if platform.system() == "Windows":
        return SAMPLE_OUTPUTS[tool_name]

    # Run actual Linux commands without using a shell.
    command = ALLOWED_TOOLS[tool_name]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
            shell=False
        )
        return result.stdout

    except subprocess.TimeoutExpired:
        return "ERROR: System command timed out."

    except FileNotFoundError:
        return "ERROR: Required Linux tool is not installed."

    except subprocess.CalledProcessError:
        return "ERROR: System command failed."
