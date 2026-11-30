<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./docs/assets/comind-logo-dark.svg">
    <img src="./docs/assets/comind-logo.svg" alt="CoMind" width="380">
  </picture>
</p>

<p align="center">A terminal assistant that answers work questions using company emails and internal documents.</p>

<p align="center">
  <a href="./pyproject.toml"><img src="https://img.shields.io/badge/version-v0.1.0-427827?style=flat-square" alt="Project version v0.1.0"></a>
  <a href="#quick-start"><img src="https://img.shields.io/badge/Python-3.10%2B-31688e?style=flat-square" alt="Python 3.10 or later"></a>
  <a href="#evaluate"><img src="https://img.shields.io/badge/evaluation-persona-58676f?style=flat-square" alt="Persona evaluation"></a>
</p>

<p align="center">
  <strong>English</strong> · <a href="./README.zh-CN.md" lang="zh-CN">简体中文</a>
</p>

<p align="center">
  <img src="./docs/assets/terminal-preview.svg" alt="Illustrative CoMind terminal session showing an answer based on an expense policy document" width="760">
</p>

## What CoMind does

- Searches company emails and internal Markdown documents to answer questions using the available evidence.
- Summarizes emails and classifies them by priority.
- Asks for missing details and requests approval before running sandboxed terminal commands.
- Saves chat and tool activity for review and persona-based evaluation.

## Quick start

Use Python 3.10 or later and a DeepSeek API key. Run the commands from the repository root after cloning.

```bash
git clone https://github.com/Benson-BS/CoMind.git
cd CoMind
python -m pip install -e '.[eval]'
```

Create a `.env` file in the repository root with your key.

```dotenv
deepseek_api_key=your_deepseek_api_key
```

Place the data you want to query in these local paths.

| Path | Format |
| --- | --- |
| `data/emails/emails.jsonl` | One [email record](./src/config/agent_types.py) per line. An empty file works for document-only use. |
| `data/docs/` | Internal Markdown files placed directly in this directory. |

Start the chat from the repository root.

```bash
python -m src.config.chat
```

Type `exit` or `quit` to finish. Conversations with at least one exchange are saved as `runs/chat-*.json`.

## Evaluate

Put your [persona configurations](./evals/load_persona.py) in `evals/personas/` and run the evaluator from the repository root. Persona files and the data corpus are local inputs that you supply.

```bash
python -m evals.run_persona
```

The runner evaluates the first session in each persona, applies rule checks and LLM scoring, and writes one JSON report per persona under `runs/sim-*/`. It prints a pass-rate summary at the end.

Run the offline rule and conversation tests with the following command.

```bash
python -m pytest -q tests/test_rule_check.py tests/test_sim_eval.py
```
