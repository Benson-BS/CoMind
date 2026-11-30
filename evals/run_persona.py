"""运行第 01 号用例并保存会话记录。"""

import json
from pathlib import Path
from tempfile import mkdtemp

from openai import APIError

from evals.llm_eval import JudgeResult, llm_eval
from evals.load_persona import load_personas
from evals.persona import PersonaUser
from evals.rule_check import rule_check
from src.agent.session import Session
from src.config.agent_types import AgentConfig


def main() -> None:
    #personas = list(load_personas())[:1]
    personas = list(load_personas())
    if not personas:
        return

    runs_dir = Path("runs")
    runs_dir.mkdir(exist_ok=True)
    output_dir = Path(mkdtemp(prefix="sim-", dir=runs_dir))
    passed_count = 0
    failed_count = 0
    for i, persona in enumerate(personas):
        session_data = persona.sessions[0]
        persona_user = PersonaUser(persona)
        session = Session(AgentConfig(user=persona_user))
        checks = persona.checks
        question = session_data["opening"]
        max_user_turns = session_data.get("max_user_turns", 6)
        turns = []

        for user_turn in range(1, max_user_turns + 1):
            print(f"用户{i}：{question}", flush=True)
            result = session.send(question)
            turns.append({
                "user": question,
                "agent": result.content,
                "status": result.status,
            })
            print(f"智能体：{result.content}\n", flush=True)

            if user_turn == max_user_turns:
                break

            question = persona_user.next_message(result.content)
            if question is None or question == '[END]':
                break

        check_results = rule_check(checks, turns, transcript=session.transcript)
        checks_passed = all(result["passed"] for result in check_results)
        
        judge_result: JudgeResult | None = None
        if turns:
            judge_result = llm_eval(
                role=persona.role,
                goal=session_data["goal"],
                rubric=persona.rubric,
                turns=turns,
                transcript=session.transcript,
            )
            

        passed = checks_passed and judge_result is not None and judge_result["passed"]
        if passed:
            passed_count += 1
        else:
            failed_count += 1
        output_path = output_dir / f"{persona.id}.json"
        record = {
            "persona_id": persona.id,
            "turns": turns,
            "transcript": session.transcript,
            "checks": check_results,
            "checks_passed": checks_passed,
            "judge": judge_result,
            "passed": passed,
        }
        output_path.write_text(
            json.dumps(record, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )
        print(f"会话记录已保存到 {output_path}", flush=True)
        print("规则校验通过" if checks_passed else "规则校验未通过", flush=True)
        for check_result in check_results:
            if not check_result["passed"]:
                print(check_result["detail"], flush=True)
        if judge_result is not None:
            print("大模型评分通过" if judge_result["passed"] else "大模型评分未通过", flush=True)
            
    total = len(personas)
    print(
        f"共 {total} 个用例 · 通过 {passed_count} · 未通过 {failed_count} · "
        f"通过率 {passed_count / total:.1%}",
        flush=True,
    )    



if __name__ == "__main__":
    main()
