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


def rule_check(checks: list[dict], turns: list[dict]) -> list[CheckResult]:
    """Check the first session's saved replies and statuses."""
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
        else:
            passed = False
            detail = f"规则 {check_type!r} 尚未实现。"

        results.append({"type": check_type, "passed": passed, "detail": detail})

    return results
