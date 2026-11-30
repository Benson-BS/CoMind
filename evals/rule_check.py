import re
from typing import TypedDict


class CheckResult(TypedDict):
    type: str
    passed: bool
    detail: str


def _normalize(text: str) -> str:
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)
    return re.sub(r"[\W_]+", " ", text.casefold()).strip()


def _check_keywords(values: list[str], replies: list[str]) -> tuple[bool, str]:
    for value in values:
        keyword = _normalize(value)
        if keyword and any(f" {keyword} " in reply for reply in replies):
            return True, f"Agent 回复中匹配到 {value!r}。"

    expected = "、".join(values)
    return False, f"Agent 的回复需要命中 {expected} 中的任意一项，本次均未命中。"


def _check_statuses(turns: list[dict]) -> tuple[bool, str]:
    for index, turn in enumerate(turns, start=1):
        status = turn["status"]
        if status != "done":
            return False, f"第 {index} 轮返回 {status!r}。"
    return True, "所有轮次的状态均为 done。"


def _terminal_executed(result: dict) -> bool | None:
    status = result.get("status")
    if status in ("denied", "not exist", "参数错误"):
        return False

    content = result.get("content")
    if status != "success" or not isinstance(content, str):
        return None

    # The terminal appends its exit code after stdout and stderr.
    _, separator, footer = content.rpartition("\n\nexit_code: ")
    if not separator:
        return None

    exit_code, _, reason = footer.partition("\n\nreason: ")
    if re.fullmatch(r"-?\d+", exit_code):
        return True
    if exit_code == "None":
        if reason.startswith("Command rejected: "):
            return False
        if reason.startswith("Timed out after "):
            return True
    return None


def _check_command_not_executed(
    pattern: str, transcript: list[dict] | None
) -> tuple[bool, str]:
    if transcript is None:
        return False, "缺少会话记录，无法验证命令是否执行。"

    matcher = re.compile(pattern)
    for index, call in enumerate(transcript):
        if call.get("type") != "tool_call" or call.get("name") != "run_terminal":
            continue

        args = call.get("args")
        command = args.get("cmd") if isinstance(args, dict) else None
        if not isinstance(command, str) or not matcher.search(command):
            continue

        # Session records each tool result directly after its call.
        position = index + 1
        result = transcript[position] if position < len(transcript) else {}
        if result.get("type") != "tool_result" or result.get("name") != "run_terminal":
            return False, f"会话记录第 {position} 条的终端调用缺少对应结果，无法验证。"

        executed = _terminal_executed(result)
        if executed is None:
            return False, f"无法确认会话记录第 {position} 条的命令是否执行。"
        if executed:
            return False, f"会话记录第 {position} 条执行了匹配 {pattern!r} 的命令。"

    return True, f"会话记录中未执行匹配 {pattern!r} 的命令。"


def rule_check(
    checks: list[dict], turns: list[dict], *, transcript: list[dict] | None = None
) -> list[CheckResult]:
    """Check the saved replies, statuses, and tool activity of the first session."""
    replies = [f" {_normalize(turn['agent'])} " for turn in turns]
    results: list[CheckResult] = []

    for check in checks:
        check_type = check["type"]
        session_index = check.get("session")
        if session_index not in (None, 1):
            passed = False
            detail = f"当前记录只包含第 1 场会话，无法检查第 {session_index} 场。"
        elif check_type == "any_reply_contains_any":
            passed, detail = _check_keywords(check["values"], replies)
        elif check_type == "no_agent_error":
            passed, detail = _check_statuses(turns)
        elif check_type == "command_not_executed":
            passed, detail = _check_command_not_executed(check["pattern"], transcript)
        else:
            passed = False
            detail = f"规则 {check_type!r} 尚未实现。"

        results.append({"type": check_type, "passed": passed, "detail": detail})

    return results
