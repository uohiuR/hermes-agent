<p align="center">
  <img src="assets/banner.png" alt="Hermes Agent" width="100%">
</p>

# Hermes Agent ☤
<p align="center">
  <a href="https://hermes-agent.nousresearch.com/">Hermes Agent</a> | <a href="https://hermes-agent.nousresearch.com/">Hermes Desktop</a>
</p>
<p align="center">
  <a href="https://hermes-agent.nousresearch.com/docs/"><img src="https://img.shields.io/badge/Docs-hermes--agent.nousresearch.com-FFD700?style=for-the-badge" alt="Documentation"></a>
  <a href="https://discord.gg/NousResearch"><img src="https://img.shields.io/badge/Discord-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Discord"></a>
  <a href="https://github.com/NousResearch/hermes-agent/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License: MIT"></a>
  <a href="https://nousresearch.com"><img src="https://img.shields.io/badge/Built%20by-Nous%20Research-blueviolet?style=for-the-badge" alt="Built by Nous Research"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/Lang-中文-red?style=for-the-badge" alt="中文"></a>
  <a href="README.ur-pk.md"><img src="https://img.shields.io/badge/Lang-اردو-green?style=for-the-badge" alt="اردو"></a>
  <a href="README.es.md"><img src="https://img.shields.io/badge/Lang-Español-orange?style=for-the-badge" alt="Español"></a>
</p>

**The self-improving AI agent built by [Nous Research](https://nousresearch.com).** It's the only agent with a built-in learning loop — it creates skills from experience, improves them during use, nudges itself to persist knowledge, searches its own past conversations, and builds a deepening model of who you are across sessions. Run it on a $5 VPS, a GPU cluster, or serverless infrastructure that costs nearly nothing when idle. It's not tied to your laptop — talk to it from Telegram while it works on a cloud VM.

Use any model you want — [Nous Portal](https://portal.nousresearch.com), OpenRouter, OpenAI, your own endpoint, and [many others](https://hermes-agent.nousresearch.com/docs/integrations/providers). Switch with `hermes model` — no code changes, no lock-in.

<table>
<tr><td><b>A real terminal interface</b></td><td>Full TUI with multiline editing, slash-command autocomplete, conversation history, interrupt-and-redirect, and streaming tool output.</td></tr>
<tr><td><b>Lives where you do</b></td><td>Telegram, Discord, Slack, WhatsApp, Signal, and CLI — all from a single gateway process. Voice memo transcription, cross-platform conversation continuity.</td></tr>
<tr><td><b>A closed learning loop</b></td><td>Agent-curated memory with periodic nudges. Autonomous skill creation after complex tasks. Skills self-improve during use. FTS5 session search with LLM summarization for cross-session recall. <a href="https://github.com/plastic-labs/honcho">Honcho</a> dialectic user modeling. Compatible with the <a href="https://agentskills.io">agentskills.io</a> open standard.</td></tr>
<tr><td><b>Scheduled automations</b></td><td>Built-in cron scheduler with delivery to any platform. Daily reports, nightly backups, weekly audits — all in natural language, running unattended.</td></tr>
<tr><td><b>Delegates and parallelizes</b></td><td>Spawn isolated subagents for parallel workstreams. In Desktop, choose their provider, model, and limits under Settings → Model → Subagents, then Apply the complete route. Write Python scripts that call tools via RPC, collapsing multi-step pipelines into zero-context-cost turns.</td></tr>
<tr><td><b>Runs anywhere, not just your laptop</b></td><td>Six built-in terminal backends — local, Docker, SSH, Modal, Daytona, and Vercel Sandbox — plus plugin backends such as Singularity/Apptainer. Daytona and Modal offer serverless persistence — your agent's environment hibernates when idle and wakes on demand, costing nearly nothing between sessions. Run it on a $5 VPS or a GPU cluster.</td></tr>
<tr><td><b>Research-ready</b></td><td>Batch trajectory generation, trajectory compression for training the next generation of tool-calling models.</td></tr>
<tr><td><b>Embeddable in Python</b></td><td>The whole agent core is one class — <code>run_agent.AIAgent</code>. Import it, call <code>agent.chat("...")</code>, and get the same tool-calling loop the CLI, TUI and gateway use. See <a href="#using-hermes-from-python-run_agentpy">Using Hermes from Python</a>.</td></tr>
</table>

---

## Using Hermes from Python (`run_agent.py`)

This repository can be used directly as a Python library. Every front end (CLI, TUI, desktop, gateway) is a thin shell around one class, **`AIAgent`** in [`run_agent.py`](run_agent.py); the turn loop itself lives in `agent/` (`agent/turn_facade.py`, `agent/conversation_loop.py`, `agent/agent_init.py`). Your own scripts can drive exactly the same agent — tools, skills, memory, file editing, terminal access — without going through `hermes`.

### 1. Install from source

Requires **Python 3.11 – 3.14**.

```bash
git clone <this-repo-url> hermes-agent
cd hermes-agent

# Recommended: the project's managed environment (provisions Python deps, Node, ripgrep, ...)
source ./activate            # activate.fish / activate.ps1 on other shells

# Alternative: your own virtualenv
python -m venv .venv && source .venv/bin/activate
pip install -e .
```

Run your scripts from the repository root (or with the repo on `PYTHONPATH`) so `from run_agent import AIAgent` resolves.

### 2. Configure a model and credentials

`AIAgent` needs a model and an API key. Importing `run_agent` **automatically loads `.env`** from both your Hermes home (`~/.hermes/.env`, profile-aware) and the repository root, so a `load_dotenv()` call in your script is optional.

```bash
# .env in the repository root (secrets only)
OPENROUTER_API_KEY=sk-or-...
# or OPENAI_API_KEY / ANTHROPIC_API_KEY / NOUS_API_KEY / ... depending on your provider
```

Anything you don't pass explicitly (provider, model, toolsets, memory, compression, …) falls back to `~/.hermes/config.yaml`, so `hermes model` / `hermes setup` also configure the Python API.

### 3. Minimal example

This is what [`test_agent.py`](test_agent.py) does:

```python
from run_agent import AIAgent

agent = AIAgent(
    model="deepseek/deepseek-v4.1-flash-1017",   # provider/model id (OpenRouter-style)
    quiet_mode=True,                             # no spinners / progress output
)
response = agent.chat("Summarise the README of this repository in 5 bullet points.")
print(response)
agent.close()
```

```bash
python test_agent.py
```

### 4. `chat()` vs `run_conversation()`

| Method | Returns | Use it when |
| --- | --- | --- |
| `agent.chat(message, stream_callback=None)` | `str` — the final answer | You only need the final text |
| `agent.run_conversation(user_message, system_message=None, conversation_history=None, task_id=None, stream_callback=None)` | `dict` | You need the message history, status, or multi-turn control |

`run_conversation()` returns a dict containing:

| Key | Meaning |
| --- | --- |
| `final_response` | The assistant's final text |
| `messages` | Full OpenAI-format message list for this conversation (including tool calls and tool results) |
| `api_calls` | Number of model API calls made during the turn |
| `completed` | `True` when the turn finished normally |
| `failed` / `error` / `partial` | Present when the turn failed or ended early (e.g. interrupted, context overflow, content-policy block) |

```python
result = agent.run_conversation("What Python version does this project require?")
if result.get("failed"):
    print("Error:", result.get("error"))
else:
    print(result["final_response"])
    print("API calls:", result["api_calls"], "messages:", len(result["messages"]))
```

### 5. Multi-turn conversations

Pass the previous `messages` back as `conversation_history`:

```python
history = None
for question in ["Create a file notes.md with a TODO list.", "Now add a third item to it."]:
    result = agent.run_conversation(question, conversation_history=history)
    history = result["messages"]
    print(result["final_response"])
```

### 6. Streaming output

```python
agent.chat(
    "Explain what run_agent.py does.",
    stream_callback=lambda delta: print(delta, end="", flush=True),
)
```

### 7. Letting the agent edit files and run commands

Tools are grouped into **toolsets**. Restrict or extend what the agent may do with `enabled_toolsets` / `disabled_toolsets`, and set the working directory with `cwd`:

```python
agent = AIAgent(
    model="anthropic/claude-sonnet-4.6",
    enabled_toolsets=["file", "terminal"],       # read/write/patch files + shell commands
    cwd="/path/to/your/project",                 # where file and terminal tools operate
    max_iterations=30,                           # cap tool-calling iterations (default: unlimited)
    quiet_mode=True,
)
print(agent.chat("Rename the function `foo` to `bar` in src/utils.py and update its callers."))
agent.close()
```

Common toolsets: `file`, `terminal`, `web`, `search`, `browser`, `vision`, `image_gen`, `code_execution`, `delegation`, `memory`, `skills`, `todo`, `safe`, `coding`, `debugging`. List every toolset and tool with:

```bash
python run_agent.py --list_tools
```

Use `disabled_toolsets=["terminal"]` for a no-shell agent, or `enabled_toolsets=["safe"]` for a conservative preset.

### 8. Custom / self-hosted endpoints

Any OpenAI-compatible endpoint (vLLM, SGLang, Ollama, LM Studio, Azure, …) works:

```python
agent = AIAgent(
    base_url="http://localhost:30000/v1",
    api_key="not-needed-for-local",
    model="my-local-model",
)
```

Or pick a configured provider by name with `provider="openrouter"` / `"anthropic"` / `"nous"` / ….

### 9. Frequently used `AIAgent` parameters

| Parameter | Default | Description |
| --- | --- | --- |
| `model` | from `config.yaml` | Model id, e.g. `"anthropic/claude-sonnet-4.6"` |
| `provider` | from `config.yaml` | Provider name (`openrouter`, `anthropic`, `openai`, `nous`, …) |
| `base_url`, `api_key` | from config / `.env` | Override the endpoint and key |
| `enabled_toolsets`, `disabled_toolsets` | config | Lists of toolset names |
| `max_iterations` | unlimited | Max tool-calling iterations per turn |
| `cwd` | current dir | Working directory for file/terminal tools |
| `quiet_mode` | `False` | Suppress CLI-style progress output |
| `verbose_logging` | `False` | Debug logging |
| `ephemeral_system_prompt` | `None` | Extra system instructions for this agent (not persisted to trajectories) |
| `session_id` | auto | Reuse a session id to continue a stored session |
| `skip_memory` | `False` | Disable persistent memory for this agent |
| `skip_context_files` | `False` | Don't load `AGENTS.md` / context files from `cwd` |
| `save_trajectories` | `False` | Append conversations to trajectory JSONL files |
| `max_tokens`, `reasoning_config` | provider default | Generation limits / reasoning effort |
| `fallback_model` | `None` | `{"provider": ..., "model": ...}` used when the primary fails |
| `stream_delta_callback`, `tool_start_callback`, `tool_complete_callback`, `step_callback`, `status_callback` | `None` | Hooks for streaming text, tool activity and progress in your own UI |

The full list of keyword arguments is the `AIAgent.__init__` signature in [`run_agent.py`](run_agent.py) (implementation in `agent/agent_init.py`).

Call `agent.close()` when you're done to release HTTP clients, terminal sandboxes and browser sessions.

### 10. Running `run_agent.py` from the command line

`run_agent.py` is also a single-query runner (installed as the `hermes-agent` command):

```bash
python run_agent.py --query "What's new in Python 3.13?" --model anthropic/claude-sonnet-4.6
python run_agent.py --enabled_toolsets=web,vision --query "analyze https://example.com"
python run_agent.py --disabled_toolsets=terminal --query "no command execution"
python run_agent.py --base_url http://localhost:30000/v1 --api_key x --model my-model -q "hello"
python run_agent.py --save_trajectories --query "your question"
python run_agent.py --help
```

Flags: `--query/-q` (or a positional prompt), `--model`, `--api-key`, `--base-url`, `--max-turns` (default 10), `--enabled-toolsets`, `--disabled-toolsets`, `--list-tools`, `--save-trajectories`, `--save-sample`, `--verbose`, `--log-prefix-chars`. For the full interactive experience use `hermes`.

---

## Quick Install

### Linux, macOS, WSL2

```bash
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
```

### Windows (native, PowerShell)

> **Heads up:** Native Windows runs Hermes without WSL — CLI, gateway, TUI, and tools all work natively. If you'd rather use WSL2, the Linux/macOS one-liner above works there too. Found a bug? Please [file issues](https://github.com/NousResearch/hermes-agent/issues).

Run this in PowerShell:

```powershell
iex (irm https://hermes-agent.nousresearch.com/install.ps1)
```

The source installer delegates Python 3.14, Node.js, npm, pnpm, ripgrep, FFmpeg,
and Python dependencies to PM. If Git is absent, it stages the verified Git
for Windows archive in Hermes' tool store. It does not replace your system Git.
See [installation methods](https://hermes-agent.nousresearch.com/docs/getting-started/installation)
for the separate MSIX/App Installer package and its update ownership.

> **Android / Termux:** A signed APT repository is available for aarch64 devices, with a `stable` channel (tagged releases) and a prerelease `canary` channel. The package includes Python, Node.js, and the TUI. Use the [Termux guide](https://hermes-agent.nousresearch.com/docs/getting-started/termux), not the desktop/server installer script.
>
> **Windows:** Native Windows is fully supported — the PowerShell one-liner above installs everything. If you'd rather use WSL2, the Linux command works there too. Native Windows install lives under `%LOCALAPPDATA%\hermes`; WSL2 installs under `~/.hermes` as on Linux.

After installation:

```bash
source ~/.bashrc    # reload shell (or: source ~/.zshrc)
hermes              # start chatting!
```

### Troubleshooting

#### Windows Defender or antivirus flags `uv.exe` as malware

If your antivirus (Bitdefender, Windows Defender, etc.) quarantines `uv.exe` from the Hermes `bin` folder (`%LOCALAPPDATA%\hermes\bin\uv.exe`), this is a **false positive**. The file is Astral's `uv` — the Rust Python package manager Hermes bundles to manage its Python environment. ML-based antivirus engines commonly flag unsigned Rust binaries that download and install packages.

**To verify your copy is authentic:**

```powershell
# Install GitHub CLI if needed
winget install --id GitHub.cli

# Login to GitHub
gh auth login

# Run verification
$uv = "$env:LOCALAPPDATA\hermes\bin\uv.exe"
$ver = (& $uv --version).Split(' ')[1]
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$zip = "$env:TEMP\uv.zip"
Invoke-WebRequest "https://github.com/astral-sh/uv/releases/download/$ver/uv-x86_64-pc-windows-msvc.zip" -OutFile $zip -UseBasicParsing
gh attestation verify $zip --repo astral-sh/uv
Expand-Archive $zip "$env:TEMP\uv_x" -Force
(Get-FileHash "$env:TEMP\uv_x\uv.exe").Hash -eq (Get-FileHash $uv).Hash
```

If attestation says "Verification succeeded" and the last line prints `True`, you're good.

**To whitelist Hermes:**
- **Windows Defender:** Run PowerShell as Admin → `Add-MpPreference -ExclusionPath "$env:LOCALAPPDATA\hermes\bin"`
- **Bitdefender:** Add an exception in the Bitdefender console (Protection > Antivirus > Settings > Manage Exceptions)
- Whitelist the **folder**, not the file hash — Hermes updates `uv` and the hash changes every version

For more context, see the upstream Astral reports: [astral-sh/uv#13553](https://github.com/astral-sh/uv/issues/13553), [astral-sh/uv#15011](https://github.com/astral-sh/uv/issues/15011), [astral-sh/uv#10079](https://github.com/astral-sh/uv/issues/10079).

---

## Getting Started

```bash
hermes              # Interactive CLI — start a conversation
hermes model        # Choose your LLM provider and model
hermes tools        # Configure which tools are enabled
hermes config set   # Set individual config values
hermes config get   # Print individual config values
hermes gateway      # Start the messaging gateway (Telegram, Discord, etc.)
hermes setup        # Run the full setup wizard (configures everything at once)
hermes update       # Update to the latest version
hermes doctor       # Diagnose any issues
```

📖 **[Full documentation →](https://hermes-agent.nousresearch.com/docs/)**

---

## Skip the API-key collection — Nous Portal

Hermes works with whatever provider you want — that's not changing. But if you'd rather not collect five separate API keys for the model, web search, image generation, TTS, and a cloud browser, **[Nous Portal](https://portal.nousresearch.com)** covers all of them under one subscription:

- **300+ models** — pick any of them with `/model <name>`
- **Tool Gateway** — web search, image generation (FAL), text-to-speech (OpenAI), cloud browser (Browser Use), all routed through your sub. No extra accounts.

One command from a fresh install:

```bash
hermes setup --portal
```

That logs you in via OAuth, sets Nous as your provider, and turns on the Tool Gateway. Check what's wired up any time with `hermes portal info`. Full details on the [Tool Gateway docs page](https://hermes-agent.nousresearch.com/docs/user-guide/features/tool-gateway).

You can still bring your own keys per-tool whenever you want — the gateway is per-backend, not all-or-nothing.

---

## CLI vs Messaging Quick Reference

Hermes has two entry points: start the terminal UI with `hermes`, or run the gateway and talk to it from Telegram, Discord, Slack, WhatsApp, Signal, or Email. Once you're in a conversation, many slash commands are shared across both interfaces.

| Action                         | CLI                                           | Messaging platforms                                                              |
| ------------------------------ | --------------------------------------------- | -------------------------------------------------------------------------------- |
| Start chatting                 | `hermes`                                      | Run `hermes gateway setup` + `hermes gateway start`, then send the bot a message |
| Start fresh conversation       | `/new` or `/reset`                            | `/new` or `/reset`                                                               |
| Change model                   | `/model [provider:model]`                     | `/model [provider:model]`                                                        |
| Set a personality              | `/personality [name]`                         | `/personality [name]`                                                            |
| Retry or undo the last turn    | `/retry`, `/undo`                             | `/retry`, `/undo`                                                                |
| Compress context / check usage | `/compress`, `/usage`, `/insights [--days N]` | `/compress`, `/usage`, `/insights [days]`                                        |
| Browse skills                  | `/skills` or `/<skill-name>`                  | `/<skill-name>`                                                                  |
| Interrupt current work         | `Ctrl+C` or send a new message                | `/stop` or send a new message                                                    |
| Platform-specific status       | `/platforms`                                  | `/status`, `/sethome`                                                            |

For the full command lists, see the [CLI guide](https://hermes-agent.nousresearch.com/docs/user-guide/cli) and the [Messaging Gateway guide](https://hermes-agent.nousresearch.com/docs/user-guide/messaging).

---

## Documentation

All documentation lives at **[hermes-agent.nousresearch.com/docs](https://hermes-agent.nousresearch.com/docs/)**:

| Section                                                                                             | What's Covered                                             |
| --------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- |
| [Quickstart](https://hermes-agent.nousresearch.com/docs/getting-started/quickstart)                 | Install → setup → first conversation in 2 minutes          |
| [CLI Usage](https://hermes-agent.nousresearch.com/docs/user-guide/cli)                              | Commands, keybindings, personalities, sessions             |
| [Configuration](https://hermes-agent.nousresearch.com/docs/user-guide/configuration)                | Config file, providers, models, all options                |
| [Messaging Gateway](https://hermes-agent.nousresearch.com/docs/user-guide/messaging)                | Telegram, Discord, Slack, WhatsApp, Signal, Home Assistant |
| [Security](https://hermes-agent.nousresearch.com/docs/user-guide/security)                          | Command approval, DM pairing, container isolation          |
| [Tools & Toolsets](https://hermes-agent.nousresearch.com/docs/user-guide/features/tools)            | 40+ tools, toolset system, terminal backends               |
| [Skills System](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills)              | Procedural memory, Skills Hub, creating skills             |
| [Memory](https://hermes-agent.nousresearch.com/docs/user-guide/features/memory)                     | Persistent memory, user profiles, best practices           |
| [MCP Integration](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp)               | Connect any MCP server for extended capabilities           |
| [Cron Scheduling](https://hermes-agent.nousresearch.com/docs/user-guide/features/cron)              | Scheduled tasks with platform delivery                     |
| [Context Files](https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files)       | Project context that shapes every conversation             |
| [Architecture](https://hermes-agent.nousresearch.com/docs/developer-guide/architecture)             | Project structure, agent loop, key classes                 |
| [Contributing](https://hermes-agent.nousresearch.com/docs/developer-guide/contributing)             | Development setup, PR process, code style                  |
| [CLI Reference](https://hermes-agent.nousresearch.com/docs/reference/cli-commands)                  | All commands and flags                                     |
| [Environment Variables](https://hermes-agent.nousresearch.com/docs/reference/environment-variables) | Complete env var reference                                 |

---

## Migrating from OpenClaw or another agent

If you're coming from OpenClaw, Claude Code, Codex CLI or Cursor, Hermes can import your settings, memories and skills (and, for OpenClaw, API keys when you ask for them).

**During setup:** `hermes setup` asks whether to import from another agent, pre-selects the ones it finds (`~/.openclaw`, `~/.claude`, `~/.codex`, `~/.cursor`), installs the official `agent-importers` plugin and runs the import with a preview first.

**Anytime after install:**

```bash
hermes plugins install agent-importers          # once per profile
hermes import-agent openclaw                    # interactive migration (full preset)
hermes import-agent openclaw --dry-run          # preview what would be migrated
hermes import-agent openclaw --migrate-secrets  # also bring allowlisted API keys
hermes import-agent claude-code                 # or codex / cursor
```

What gets imported from OpenClaw:

- **SOUL.md** — persona file
- **Memories** — MEMORY.md and USER.md entries
- **Skills** — user-created skills → `~/.hermes/skills/openclaw-imports/`
- **Command allowlist** — approval patterns
- **Messaging settings** — platform configs, allowed users, working directory
- **API keys** — allowlisted secrets (Telegram, OpenRouter, OpenAI, Anthropic, ElevenLabs), only with `--migrate-secrets`
- **TTS assets** — workspace audio files
- **Workspace instructions** — AGENTS.md (with `--workspace-target`)

`hermes claw migrate` still works as the older spelling. See the [OpenClaw migration guide](https://hermes-agent.nousresearch.com/docs/guides/migrate-from-openclaw) and [Import from Other Agents](https://hermes-agent.nousresearch.com/docs/user-guide/import-from-other-agents).

---

## Contributing

We welcome contributions! See the [Contributing Guide](https://hermes-agent.nousresearch.com/docs/developer-guide/contributing) for development setup, code style, and PR process.

Start with the [PM developer workflow](website/docs/reference/package-management.md#developer-workflow)
for activation, daily use, dependency changes, and leaving the environment.
[Development Setup](CONTRIBUTING.md#development-setup) covers the separate test environment and verification commands.

---

## Community

- 💬 [Discord](https://discord.gg/NousResearch)
- 📚 [Skills Hub](https://agentskills.io)
- 🐛 [Issues](https://github.com/NousResearch/hermes-agent/issues)
- 🔌 [computer-use-linux](https://github.com/avifenesh/computer-use-linux) — Linux desktop-control MCP server for Hermes and other MCP hosts, with AT-SPI accessibility trees, Wayland/X11 input, screenshots, and compositor window targeting.
- 🔌 [HermesClaw](https://github.com/AaronWong1999/hermesclaw) — Community WeChat bridge: Run Hermes Agent and OpenClaw on the same WeChat account.

---

## License

MIT — see [LICENSE](LICENSE).

Built by [Nous Research](https://nousresearch.com).
