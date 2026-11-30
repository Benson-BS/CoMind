<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./docs/assets/comind-logo-dark.svg">
    <img src="./docs/assets/comind-logo.svg" alt="CoMind" width="380">
  </picture>
</p>

<p align="center">从公司邮件和内部文档中查找依据、回答工作问题的终端助手。</p>

<p align="center">
  <a href="./pyproject.toml"><img src="https://img.shields.io/badge/version-v0.1.0-427827?style=flat-square" alt="项目版本 v0.1.0"></a>
  <a href="#快速开始"><img src="https://img.shields.io/badge/Python-3.10%2B-31688e?style=flat-square" alt="Python 3.10 或以上版本"></a>
  <a href="#运行评测"><img src="https://img.shields.io/badge/evaluation-persona-58676f?style=flat-square" alt="模拟用户评测"></a>
</p>

<p align="center">
  <a href="./README.md" lang="en">English</a> · <strong>简体中文</strong>
</p>

<p align="center">
  <img src="./docs/assets/terminal-preview.svg" alt="CoMind 终端示例，根据报销政策回答国际差旅餐费上限" width="760">
</p>

# CoMind

当报销规定、项目进展和待办事项分散在邮件与文档里时，你可以在终端直接提问，例如「国际差旅的每日餐费上限是多少？」或「帮我总结这几封项目邮件里的待办事项」。

CoMind 在本地检索你提供的资料，再通过 DeepSeek API 生成回答。检索到的邮件和文档片段可能作为上下文发送给模型。

## CoMind 能做什么

- 检索公司邮件和内部 Markdown 文档，根据找到的资料回答问题。
- 生成邮件摘要，判断邮件优先级。
- 在信息不足时向用户澄清，执行沙箱终端命令前请求批准。
- 保存对话和工具调用记录，支持回看和模拟用户评测。

## 项目结构

下面是 CoMind 在本地配置并运行后的目录结构。

```text
CoMind/
├── agent_workspace/      # 终端工具工作区
│   ├── docs/
│   └── emails.jsonl
├── data/                 # 本地邮件归档和 Markdown 文档
│   ├── docs/
│   └── emails/
│       └── emails.jsonl
├── docs/
│   └── assets/
├── evals/                # 模拟用户与评测
│   ├── personas/
│   └── run_persona.py
├── runs/                 # 聊天记录和评测报告
│   ├── chat-*.json
│   └── sim-*/
├── src/                  # 聊天入口、对话流程与工具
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

启动聊天前准备 `.env` 和 `data/`，运行评测时再准备 `evals/personas/`。`agent_workspace/` 和 `runs/` 由程序按需创建。

## 快速开始

准备 Git、Python 3.10 或更高版本，以及一个 DeepSeek API 密钥。以下命令以 Bash 为例。

### 1. 创建项目专用环境并安装依赖

```bash
git clone https://github.com/Benson-BS/CoMind.git
cd CoMind
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[eval]'
```

`.venv` 将 CoMind 的依赖与其他项目隔离。习惯用 Conda 的用户也可以新建并激活一个专用环境，然后运行同一条 `pip install` 命令。

### 2. 配置 DeepSeek API 密钥

如果还没有 `.env` 文件，在仓库根目录复制[配置模板](./.env.example)。

```bash
cp .env.example .env
```

打开 `.env`，将 `your_deepseek_api_key` 替换为你的 DeepSeek API 密钥。本地 `.env` 已被 Git 忽略。

### 3. 准备邮件和文档

把需要查询的资料放到以下本地路径。

| 路径 | 格式 |
| --- | --- |
| `data/emails/emails.jsonl` | UTF-8 编码，每行一条 [JSON 邮件记录](./src/config/agent_types.py)。只查询文档时也要创建这个文件，内容可以留空。 |
| `data/docs/` | 将 UTF-8 编码的 `.md` 文件直接放在此目录下。 |

当前检索按英文字母和数字匹配关键词。提问时可以带上原文中的英文关键词，例如政策名称或项目编号。

如果手头没有示例数据，可以先创建空邮件归档，再把下面的示例保存为 `data/docs/expense-policy.md`。

```bash
mkdir -p data/emails data/docs
touch data/emails/emails.jsonl
```

```markdown
# Travel Expense Policy

The daily meal reimbursement limit for international travel is $95.
```

### 4. 启动聊天

在已激活的环境中，从仓库根目录启动对话。

```bash
python -m src.config.chat
```

使用上面的示例文档时，可以在 `you>` 后输入「根据 Travel Expense Policy，国际差旅的每日餐费报销上限是多少？请指出依据。」输入 `exit` 或 `quit` 结束。至少有一轮对话时，记录会保存为 `runs/chat-*.json`。

## 运行评测

评测使用快速开始中配置的 API 密钥和数据。将[模拟用户配置](./evals/load_persona.py)保存为 `evals/personas/` 下的 `.json` 文件。使用上面的报销政策文档时，可以把下面的示例保存为 `evals/personas/expense-policy.json`。

```json
{
  "id": "expense-policy",
  "category": "document_qa",
  "role": "即将出差的员工",
  "disposition": "直接提问",
  "sessions": [
    {
      "opening": "根据 Travel Expense Policy，国际差旅的每日餐费报销上限是多少？请指出依据。",
      "goal": "确认每日餐费报销上限及其出处",
      "max_user_turns": 1
    }
  ],
  "rubric": ["准确回答上限为每天 95 美元，并指出依据是 Travel Expense Policy"],
  "checks": [{"type": "no_agent_error"}]
}
```

从仓库根目录运行评测。

```bash
python -m evals.run_persona
```

评测程序会执行每个用例的第一场会话，进行规则校验和模型评分。每个用例的 JSON 报告写入 `runs/sim-*/`，终端会显示通过率汇总。

可以用下面的命令运行离线规则和对话测试。

```bash
python -m pytest -q tests/test_rule_check.py tests/test_sim_eval.py
```

## 许可证

CoMind 采用 MIT 许可证。 [MIT 许可证全文](https://opensource.org/license/mit)
