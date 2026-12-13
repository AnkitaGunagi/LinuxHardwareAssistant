# Linux Hardware Q&A Assistant

An AI-powered Linux hardware assistant that answers natural-language questions about CPU, RAM, storage, and GPU using actual system information.

## Features

- Natural-language hardware questions.
- Local AI model using Ollama and Qwen 2.5.
- CPU information using `lscpu`.
- RAM information using `free`.
- Storage information using `lsblk`.
- GPU information using `lspci`.
- Structured hardware output parsing.
- Conversation context for follow-up questions.
- Safe execution through predefined, read-only commands.
- Handles missing Linux utilities and unavailable information.

## Technology Stack

- Python
- Ollama
- Qwen 2.5 (1.5B)
- Linux system commands
- Python unittest

## Project Structure

```text
LinuxHardwareAssistant/
├── app/
│   ├── __init__.py
│   ├── hardware.py
│   ├── tools.py
│   └── main.py
├── tests/
│   ├── test_hardware.py
│   └── test_tools.py
├── .gitignore
└── README.md
```

## Requirements

- Python 3
- Ubuntu or another Linux distribution
- Ollama
- Qwen 2.5 (1.5B) model
- Linux utilities: `lscpu`, `free`, `lsblk`, and `lspci`

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/AnkitaGunagi/LinuxHardwareAssistant.git
cd LinuxHardwareAssistant
```

### 2. Install Linux utilities

On Ubuntu:

```bash
sudo apt update
sudo apt install pciutils util-linux procps
```

### 3. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install Python dependency

```bash
pip install ollama
```

### 5. Install Ollama

Follow the official installation instructions:

https://ollama.com/download

### 6. Download the model

```bash
ollama pull qwen2.5:1.5b
```

### 7. Run the application

```bash
python -m app.main
```

## Example Questions

- What CPU does my laptop have?
- How much RAM is available?
- What storage devices are available?
- What GPU does my laptop have?
- Who is its manufacturer?
- What about its size?

## Safety

- Only predefined hardware tools are allowed.
- System commands are stored in a fixed allowlist.
- Commands run without shell execution.
- No arbitrary commands are accepted from the AI model.
- System inspection uses read-only commands.
- Command execution has a timeout.

## Privacy

The Qwen model runs locally through Ollama. Hardware information is processed locally by the application.

An internet connection is required to download Ollama and the model. After installation, local inference can work offline.

## Limitations

- WSL may report virtual hardware instead of physical laptop hardware.
- Storage devices exposed by WSL may be virtual devices.
- Some hardware information may be unavailable.
- GPU detection depends on Linux device visibility.
- Results depend on the information exposed by the operating system.

## Running Tests

Run the automated tests using:

```bash
python -m unittest discover -s tests -v
```

## Test Results

The project includes automated tests for hardware parsing and tool security.

Current test status: 9 tests passed.

## License

No open-source license has been selected yet.
