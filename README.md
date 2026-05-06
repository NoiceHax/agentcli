# 🤖 AI Agent CLI Tool

A conversational CLI agent built in Python that reasons through tasks step-by-step, generates code, and produces working websites — directly from your terminal.

Built as an assignment for Scaler Academy's Generative AI module.

---

## ✨ Features

- **Interactive chat loop** — talk to the agent in natural language
- **Step-by-step reasoning** — follows a structured `START → THINK → TOOL → OBSERVE → OUTPUT` loop
- **File generation** — creates HTML, CSS, and JS files from instructions
- **Command execution** — runs shell commands on your machine
- **Browser preview** — opens generated pages in your default browser
- **Colorized terminal output** — clearly formatted steps with icons and colors

## 📦 Project Structure

```
agentcli/
├── agent.py              # CLI entry point (run this)
├── core/
│   ├── __init__.py
│   ├── engine.py         # Agent reasoning loop + Groq integration
│   └── tools.py          # Tool functions (file I/O, commands, browser)
├── output/               # Generated website files appear here
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 🚀 Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/Noicehax/agentcli.git
cd agentcli
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set your Groq API key

```bash
# Windows
set GROQ_API_KEY=gsk_your_key_here

# Or create a .env file
cp .env.example .env
```

### 4. Run the agent

```bash
python agent.py
```

### 5. Try it out

```
You ▸ Clone the Scaler Academy website with a header, hero section, and footer
```

The agent will reason through the task, create files in `output/`, and open the result in your browser.

## 🔧 Available Tools

| Tool | Description |
|------|-------------|
| `create_file(path, content)` | Create/overwrite a file |
| `read_file(path)` | Read a file's contents |
| `list_files(directory)` | List files in a directory |
| `execute_command(cmd)` | Run a shell command |
| `open_browser(file_path)` | Open a file in the browser |

## 🧠 How the Agent Loop Works

The agent follows a strict reasoning cycle:

1. **START** — Understands the user's request
2. **THINK** — Reasons about what to do next (multiple think steps)
3. **TOOL** — Calls a tool to take action
4. **OBSERVE** — Receives the tool's result
5. Repeat THINK → TOOL → OBSERVE as needed
6. **OUTPUT** — Delivers the final summary

This ensures the agent never rushes to a solution — it plans, acts, observes, and iterates.

## 🎓 Assignment Info

- **Course**: Scaler Academy — Generative AI
- **Task**: Build a conversational CLI agent that clones the Scaler website
- **Model**: LLaMA 3.3 70B (via Groq API)
- **Language**: Python

## 📝 License

MIT
