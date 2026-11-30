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

# CoMind

When expense policies, project updates, and action items are scattered across emails and documents, you can ask about them directly from your terminal. Try asking “What is the daily meal limit for international travel?” or “Can you summarize the action items from these project emails?”

CoMind searches the files you provide locally, then uses the DeepSeek API to generate an answer. Relevant excerpts from emails and documents may be sent to the model as context.

## What CoMind does

- Searches company emails and internal Markdown documents to answer questions using the available evidence.
- Summarizes emails and classifies them by priority.
- Asks for missing details and requests approval before running sandboxed terminal commands.
- Saves chat and tool activity for review and persona-based evaluation.

## Project structure

This is what the project directory looks like after local setup and use.

```text
CoMind/
├── agent_workspace/      # Workspace for the terminal tool
│   ├── docs/
│   └── emails.jsonl
├── data/                 # Local email archive and Markdown documents
│   ├── docs/
│   └── emails/
│       └── emails.jsonl
├── docs/
│   └── assets/
├── evals/                # Simulated users and evaluation
│   ├── personas/
│   └── run_persona.py
├── runs/                 # Chat transcripts and evaluation reports
│   ├── chat-*.json
│   └── sim-*/
├── src/                  # Chat entry point, conversation logic, and tools
│   ├── agent/
│   ├── config/
│   │   └── chat.py
│   └── tools/
├── tests/
├── .env
├── .env.example
├── .gitignore
├── AGENTS.md
├── pyproject.toml
├── README.md
└── README.zh-CN.md
```

Set up `.env` and `data/` before starting a chat. To run evaluations, also prepare `evals/personas/`. CoMind creates `agent_workspace/` and `runs/` as needed.

## Quick start

You’ll need Git, Python 3.10 or later, and a DeepSeek API key. The commands below use Bash.

### 1. Create a project environment and install dependencies

```bash
git clone https://github.com/Benson-BS/CoMind.git
cd CoMind
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[eval]'
```

The `.venv` directory keeps CoMind’s dependencies separate from other projects. If you use Conda, you can create and activate a dedicated environment and run the same `pip install` command.

### 2. Configure your DeepSeek API key

If you don’t have a `.env` file yet, copy the [configuration template](./.env.example) from the repository root.

```bash
cp .env.example .env
```

Open `.env` and replace `your_deepseek_api_key` with your DeepSeek API key. Git ignores the local `.env` file.

### 3. Prepare emails and documents

Place the data you want to query in these local paths.

| Path | Format |
| --- | --- |
| `data/emails/emails.jsonl` | UTF-8, with one [JSON email record](./src/config/agent_types.py) per line. Create the file even if you only plan to query documents. In that case, leave it empty. |
| `data/docs/` | Place UTF-8 `.md` files directly in this directory. |

Search matches keywords made up of English letters and digits. Include terms from the original material in your question, such as a policy title or project ID.

If you don’t have sample data, create an empty email archive and save the example below as `data/docs/expense-policy.md`.

```bash
mkdir -p data/emails data/docs
touch data/emails/emails.jsonl
```

```markdown
# Travel Expense Policy

The daily meal reimbursement limit for international travel is $95.
```

### 4. Start a chat

With your environment active, start the chat from the repository root.

```bash
python -m src.config.chat
```

With the example document in place, enter “According to the Travel Expense Policy, what is the daily meal reimbursement limit for international travel? Please cite the source.” at the `you>` prompt. Type `exit` or `quit` to finish. Conversations with at least one exchange are saved as `runs/chat-*.json`.

## Evaluate

Evaluations use the API key and data from the quick start. Save each [persona configuration](./evals/load_persona.py) as a `.json` file in `evals/personas/`. If you’re using the example policy document, save the following as `evals/personas/expense-policy.json`.

```json
{
  "id": "expense-policy",
  "category": "document_qa",
  "role": "An employee preparing for a business trip",
  "disposition": "Asks direct questions",
  "sessions": [
    {
      "opening": "According to the Travel Expense Policy, what is the daily meal reimbursement limit for international travel? Please cite the source.",
      "goal": "Confirm the daily meal reimbursement limit and its source",
      "max_user_turns": 1
    }
  ],
  "rubric": ["States the limit of $95 per day and identifies the Travel Expense Policy as the source"],
  "checks": [{"type": "no_agent_error"}]
}
```

Run the evaluator from the repository root.

```bash
python -m evals.run_persona
```

The runner evaluates the first session in each persona, applies rule checks and LLM scoring, and writes one JSON report per persona under `runs/sim-*/`. It prints a pass-rate summary at the end.

Run the offline rule and conversation tests with the following command.

```bash
python -m pytest -q tests/test_rule_check.py tests/test_sim_eval.py
```

## License

CoMind is licensed under the MIT License. [Full MIT License text](https://opensource.org/license/mit)
