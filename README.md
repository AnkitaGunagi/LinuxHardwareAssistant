

\# Linux Hardware Q\&A Assistant



An AI-powered Linux hardware assistant that answers questions about CPU, RAM, storage, and GPU using real system information.



\## Features



\- Natural-language hardware questions.

\- Local AI model using Ollama and Qwen 2.5.

\- CPU information using `lscpu`.

\- RAM information using `free`.

\- Storage information using `lsblk`.

\- GPU information using `lspci`.

\- Structured hardware output parsing.

\- Conversation context for follow-up questions.

\- Safe execution through predefined, read-only commands.

\- Handles missing Linux utilities and unavailable information.



\## Technology Stack



\- Python

\- Ollama

\- Qwen 2.5 (1.5B)

\- Linux system commands

\- Python unittest



\## Project Structure



```text

LinuxHardwareAssistant/

├── app/

│   ├── \_\_init\_\_.py

│   ├── hardware.py

│   ├── tools.py

│   └── main.py

├── tests/

│   ├── test\_hardware.py

│   └── test\_tools.py

├── .gitignore

└── README.md

```



\## Requirements



\- Python 3

\- Ubuntu or another Linux distribution

\- Ollama

\- Qwen 2.5 model

\- lscpu, free, lsblk and lspci utilities



\## Installation



\### 1. Clone the repository



```bash

git clone YOUR\_REPOSITORY\_URL

cd LinuxHardwareAssistant

```



\### 2. Create a virtual environment



```bash

python3 -m venv .venv

source .venv/bin/activate

```



\### 3. Install Python dependency



```bash

pip install ollama

```



\### 4. Install Ollama



Follow the official installation instructions:



https://ollama.com/download



\### 5. Download the model



```bash

ollama pull qwen2.5:1.5b

```



\### 6. Run the application



```bash

python -m app.main

```



\## Example Questions



\- What CPU does my laptop have?

\- How much RAM is available?

\- What storage devices are connected?

\- What GPU does my laptop have?

\- And what about GPU information?



\## Safety



\- Only predefined hardware tools are allowed.

\- Shell commands are stored in a fixed allowlist.

\- Commands run without shell execution.

\- No arbitrary commands are accepted from the AI model.

\- System inspection uses read-only commands.

\- Command execution has a timeout.



\## Privacy



The Qwen model runs locally through Ollama. Hardware information is processed locally by the application. An internet connection is required to download Ollama and the model, but local inference can work offline afterwards.



\## Limitations



\- WSL may report virtual hardware instead of physical laptop hardware.

\- Some hardware information may be unavailable without additional permissions or utilities.

\- GPU detection depends on Linux device visibility.

\- Results depend on the information exposed by the operating system.



\## Running Tests



```bash

python -m unittest discover -s tests -v

```



\## License



Add your preferred open-source license before publishing.



