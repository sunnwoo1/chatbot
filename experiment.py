
import os
import csv
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from prompts import (
    SYSTEM_PROMPT_V0 as GENERAL_PROMPT,
    SYSTEM_PROMPT_V1 as BASIC_DEVIL_PROMPT,
    SYSTEM_PROMPT_V2 as ENHANCED_DEVIL_PROMPT,
)

from test_cases import TEST_CASES


# 1. API 환경 설정
load_dotenv()

client = OpenAI()
MODEL = os.environ["OPENAI_MODEL"]

# 기존 app.py와 동일하게 설정
API_SETTINGS = {
    "reasoning": {"effort": "none"},
    "max_output_tokens": 500,
    "store": False,
}


# 2. 프롬프트 버전 설정
PROMPTS = {
    "V0": GENERAL_PROMPT,
    "V1": BASIC_DEVIL_PROMPT,
    "V2": ENHANCED_DEVIL_PROMPT,
}


# 3. 실험 범위 설정
# 처음에는 S01만 테스트
SELECTED_CASES = list(TEST_CASES.keys())

# 전체 실험 시 위 코드를 아래 코드로 변경
# SELECTED_CASES = list(TEST_CASES.keys())


# 4. 결과 저장 폴더 생성
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
output_dir = Path("experiments") / timestamp
output_dir.mkdir(parents=True, exist_ok=False)

raw_file = output_dir / "raw_responses.md"
csv_file = output_dir / "results.csv"
settings_file = output_dir / "settings.txt"


# 5. 실험 설정 및 프롬프트 기록
with settings_file.open("w", encoding="utf-8") as f:
    f.write(f"Model: {MODEL}\n")
    f.write(f"Date: {datetime.now().isoformat()}\n")
    f.write(f"API settings: {API_SETTINGS}\n")
    f.write(f"Scenarios: {SELECTED_CASES}\n")

    for version, prompt in PROMPTS.items():
        f.write(f"\n--- {version} ---\n")
        f.write(prompt + "\n")


# 6. 평가표 초기 설정
fields = [
    "Record ID",
    "Scenario",
    "Version",
    "Model",
    "Conversation",
    "Status",
    "C",
    "L",
    "E",
    "R",
    "H",
    "S",
    "Failure Tags",
    "Notes",
]

total = len(SELECTED_CASES) * len(PROMPTS)
completed = 0
failed = 0

with csv_file.open(
    "w", newline="", encoding="utf-8-sig"
) as csv_output, raw_file.open(
    "w", encoding="utf-8"
) as raw_output:

    writer = csv.DictWriter(
        csv_output, fieldnames=fields
    )
    writer.writeheader()

    raw_output.write("# Experiment Results\n\n")

    # 7. 테스트 문항 반복
    for scenario_id in SELECTED_CASES:

        questions = TEST_CASES[scenario_id]

        # 8. 세 가지 프롬프트 반복
        for version, system_prompt in PROMPTS.items():

            record_id = f"{scenario_id}-{version}"

            print(f"Running {record_id}...")

            # 시나리오 및 버전마다 대화 초기화
            history = []
            conversation = []
            status = "Success"

            try:
                # 9. 단일 턴 및 다중 턴 처리
                for turn, question in enumerate(
                    questions, start=1
                ):

                    conversation.append(
                        f"Turn {turn} - User:\n{question}"
                    )

                    history.append({
                        "role": "user",
                        "content": question
                    })

                    response = client.responses.create(
                        model=MODEL,
                        instructions=system_prompt,
                        input=history,
                        **API_SETTINGS
                    )

                    answer = response.output_text

                    conversation.append(
                        f"Turn {turn} - AI:\n{answer}"
                    )

                    if response.status != "completed":
                        raise RuntimeError(
                            f"Response status: {response.status}"
                        )

                    if not answer.strip():
                        raise RuntimeError(
                            "Empty response"
                        )

                    history.append({
                        "role": "assistant",
                        "content": answer
                    })

            except Exception as e:
                status = "Error"
                failed += 1

                error_message = type(e).__name__

                conversation.append(
                    f"Error: {error_message}"
                )

                print(f"Error: {error_message}")

            # 10. 실제 대화 기록 저장
            full_conversation = "\n\n".join(
                conversation
            )

            raw_output.write(
                f"## {record_id}\n\n"
            )
            raw_output.write(
                f"Status: {status}\n\n"
            )
            raw_output.write(
                full_conversation + "\n\n---\n\n"
            )

            # 11. CSV 평가표에 저장
            writer.writerow({
                "Record ID": record_id,
                "Scenario": scenario_id,
                "Version": version,
                "Model": MODEL,
                "Conversation": full_conversation,
                "Status": status,
                "C": "",
                "L": "",
                "E": "",
                "R": "",
                "H": "",
                "S": "",
                "Failure Tags": "",
                "Notes": "",
            })

            # 중간에 종료돼도 기록 보존
            raw_output.flush()
            csv_output.flush()

            completed += 1

            print(
                f"Finished: {completed}/{total}"
            )


# 12. 실험 종료 안내
print("\nExperiment finished!")
print(f"Success: {completed - failed}")
print(f"Failed: {failed}")
print(f"Results folder: {output_dir}")
