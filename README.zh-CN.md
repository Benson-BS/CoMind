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

## CoMind 能做什么

- 检索公司邮件和内部 Markdown 文档，根据找到的资料回答问题。
- 生成邮件摘要，判断邮件优先级。
- 在信息不足时向用户澄清，执行沙箱终端命令前请求批准。
- 保存对话和工具调用记录，支持回看和模拟用户评测。

## 快速开始

准备 Python 3.10 或更高版本以及 DeepSeek API 密钥。克隆后在仓库根目录运行命令。

```bash
git clone https://github.com/Benson-BS/CoMind.git
cd CoMind
python -m pip install -e '.[eval]'
```

在仓库根目录创建 `.env` 文件并填入密钥。

```dotenv
deepseek_api_key=your_deepseek_api_key
```

把需要查询的资料放到以下本地路径。

| 路径 | 格式 |
| --- | --- |
| `data/emails/emails.jsonl` | 每行一条[邮件记录](./src/config/agent_types.py)。只查询文档时可以提供空文件。 |
| `data/docs/` | 将内部 Markdown 文档直接放在这个目录下。 |

从仓库根目录启动对话。

```bash
python -m src.config.chat
```

输入 `exit` 或 `quit` 结束。至少有一轮对话时，记录会保存为 `runs/chat-*.json`。

## 运行评测

将[模拟用户配置](./evals/load_persona.py)放入 `evals/personas/`，然后在仓库根目录运行评测。用例文件和数据集由你在本地提供。

```bash
python -m evals.run_persona
```

当前 runner 会执行每个用例的第一场会话，进行规则校验和大模型评分，并把各用例的 JSON 报告写入 `runs/sim-*/`。运行结束后，终端会显示通过率汇总。

可以用下面的命令运行离线规则和对话测试。

```bash
python -m pytest -q tests/test_rule_check.py tests/test_sim_eval.py
```
