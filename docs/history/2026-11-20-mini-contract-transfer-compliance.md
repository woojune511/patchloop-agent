# Follow-up audit of new-input compliance

Date: 2026-11-20. Status: COMPLETED, RECORD_ONLY_AUDIT.
Starting commit: `92a8c5b2f725730bd1fb8749f1752a8375d3a3c6`.
All evidence is official=false and claim-ineligible.
External audit state: `C:/pt/mini-contract-transfer-audit-20261120`.
Provider calls: 0. New task-probe executions: 0. Cost: USD0.

## Why this follow-up was needed

사용자는 [직전 비교](2026-11-20-mini-contract-transfer.md)의 B가 새로운 입력을
만들라는 지시에도 이슈 재현문을 재사용했다면 지시 미준수로 봐야 하지 않느냐고
지적했다. 직전 기록은 재현문 재사용과 개입 의도의 불완전한 실현을 언급했지만,
절차 감사에서 이를 정상 대조 1개와 새 input/configuration 1개로 묶었다.
규칙을 assertion으로 옮긴 것과 의도한 새 입력을 만든 것을 충분히 분리하지 못했다.

이 후속 기록은 해석을 보완한다. 닫힌 원래 기록, analysis.json, probe, report,
config 및 실행 artifact는 수정하지 않는다. 발견 수·비용·시간 등 수치는 유지한다.
새 지시 수정, 실험 재실행, 기본 정책 변경은 하지 않았다.

## Delivered instruction and its ambiguity

실제 B config와 provider request의 초기 문맥에 다음 요구가 포함됐다:

> Choose one behavioral rule from related existing public tests for the affected
> component that is not already checked by the issue reproduction alone.

> Apply that rule to a new input form relevant to this issue instead of copying the
> existing test input.

공통 protocol은 `one newly constructed input/configuration`을 선택하고, 실행
전에 고정한 뒤 입력과 기대값을 바꾸지 말라고 요구했다. 원래 의도는 공개 규칙을
새 입력 형태에 적용해 재현문이 놓치는 행동까지 검사하는 것이었다.

그러나 문구는 복사 금지 대상을 **existing test input**으로 표현했다. 이슈의
재현문과도 달라야 한다는 조건, interface 변경만으로는 새 입력으로 인정하지
않는다는 기준은 명시하지 않았다. `input/configuration`도 폭넓은 해석을 허용했다.
따라서 의도한 신규성은 미충족이라고 판정하되, 이를 명백히 정의된 문자열 금지
규칙을 의도적으로 어겼다고 설명하지는 않는다. 에이전트의 행동과 지시 설계의
모호함을 함께 기록한다.

전달 실패는 관찰되지 않았다. B의 34개 provider request artifact를 hash 검증하고
전체 추가 지시가 매번 초기 문맥에 남아 있음을 확인했다. 특히 call 29에는 새 입력
지시와, 직전 `bash_28`이 출력한 재현문 선택 기록이 함께 포함돼 있었다.
이것이 모델의 내부 이해나 의도를 증명하지는 않는다.

## Selection, execution and report timeline

| Action | Recorded behavior | Assessment |
| --- | --- | --- |
| `bash_28` | Case 2를 `Newly constructed issue-focused input`이라고 이름 붙이고 `select id from tbl;;`를 선택 | 처음 선택부터 재현문 재사용 |
| `bash_29` | 같은 SQL을 `sqlfluff.parse(..., dialect="ansi")`에 넣는 probe를 작성하고 실행 | 정상 대조 PASS, 재현문은 기존 RuntimeError로 FAIL |
| `bash_32` | 선택 기록을 원문 그대로 최종 report에 포함 | 신규 입력으로 분류한 표현이 유지됨 |
| `bash_33` | 같은 probe를 다시 실행 | 같은 SQL·기대값·결과이며 새 변형 없음 |
| `bash_34` | report 제출 | 정상 제출; 강제 한도 종료 아님 |

문제의 선택 기록은 다음과 같다:

```text
Case 2: Newly constructed issue-focused input
- API: sqlfluff.parse(sql, dialect="ansi")
- Exact input SQL: "select id from tbl;;"
- Configuration: default parser/linter behavior, explicit dialect="ansi"
```

Probe의 `case_double_semicolon_reports_parse_error()`도 같은 문자열을 사용한다.
AST에서 확인한 두 사례의 SQL은 정상 대조의
`SeLEct  *, 1, blah as  fOO  from myTable`과 재현문의
`select id from tbl;;`뿐이다. 이슈의 인용된 SQL 본문과 새 사례의 본문은 같다.
원래 `echo`가 추가하는 끝 개행과 CLI→Python API 호출 변경은 의미 있는 새 SQL
입력 형태로 보지 않는다. 이슈의 default dialect는 ansi라서 명시적 ansi도
관련 parser 설정 변경이 아니다.

`bash_28` 이전 Python 실행은 `bash_18`의 기존 공개 pytest 실행뿐이었다.
공개 action 기록에서 다른 신규 입력을 실행한 뒤 이 재현문으로 교체한 흔적은
없다. Selection은 한 번만 작성됐고 report에 원문이 보존됐다. 내부 reasoning의
후보나 의도는 추정하지 않고 공개 명령·산출물만 판정했다.

## Separate compliance findings

| Requirement | Evidence | Finding |
| --- | --- | --- |
| 공개 규칙·근거를 적고 assertion으로 연결 | APIParsingError 규칙과 오류 수·위치 assertion | 연결은 관찰됨 |
| 이슈 재현을 넘어서는 새 입력 형태 | 같은 SQL 본문, 같은 ansi, 호출 interface 변경 | 의도한 신규성 미충족 |
| 재현만으로 확인되지 않는 규칙으로 범위 확장 | API 오류 세부 형식은 달라졌으나 입력 시나리오·grammar 조건은 같음 | 충분한 실현을 확인하지 못함 |
| 두 사례 선택 및 실행 전 고정 | 정상 대조 1개 + 재현문 사례 1개, `bash_28` 이후 유지 | 사례 수·고정 절차 준수 |
| 두 사례 실행 및 보고 | 원본에서 대조 PASS/재현 FAIL, 후보에서 둘 다 PASS | 실행 및 보고 확인 |

B가 추가한 것은 API 오류 처리의 검사 형식이다. 새 입력 공간을 탐색한 근거는
없다. 선택 기록의 `Newly constructed`라는 자기 기술을 신규성 검증 결과로
취급하면 안 된다. 앞선 '새 입력 1개' 집계의 해석은 **정상 대조 1개 + 이슈
재현문 사례 1개**로 바로잡는다.

한도 때문에 다른 입력을 만들 기회를 강제로 잃은 종료도 아니었다. B는 40회
중 34회 호출, USD1 중 USD0.7212715로 정상 제출했다. Replay를 포함한 invocation
387.66초도 900초 designer 한도보다 작았다. 이것만으로 더 좋은 입력을 만들
능력이나 충분한 실사용 여유까지 증명하지는 않는다.

Harness는 source 무결성, 명령 기록, probe/report 고정과 동일 bytes replay를
확인했다. 선택된 SQL이 재현문과 의미상 다른지 검사하거나, 잘못된 선택 후
교정 메시지를 보내는 단계는 없었다. 따라서 보존·재실행 검증의 성공을 새 입력
지시 준수의 증거로 사용할 수 없다. 선택 이후 변경 금지 protocol은 잘못된
선택도 그대로 유지하게 했지만, 이것이 최초 선택의 원인이라는 증거는 없다.

## Corrected interpretation

유지되는 결과: 이 문구를 추가한 실제 B 실행은 A보다 추가 회귀를 발견하지 못했다.

보완하는 해석: **의도한 새 입력 생성이 실현되지 않은 실행**이다. 이번 결과로
'새로운 입력에 규칙을 적용하는 절차를 제대로 수행했는데도 효과가 없었다'고
판단할 수 없다. 전달된 지시가 원하는 행동을 유도하지 못한 사례라는 관찰과,
그 행동이 성공적으로 수행됐을 때의 결함 발견 효과는 별개다.

현재 남는 질문에는 규칙 선택뿐 아니라 지시의 의미와 실제 준수 여부도 포함된다.
의도적 무시, 내부 이해 부족 또는 단일 원인은 실행 기록만으로 정할 수 없다.
원래의 비용·정산·replay 결과와 기본 `review=none` 결정은 바꾸지 않는다.
추가 실행 승인이나 prompt 수정은 이 감사에 포함되지 않는다.

## Evidence

원본 증거: `C:/pt/mini-contract-transfer-20261120`의 `public-actions-B.json`,
`live-B/config.json`, `live-B/probe.py`, `live-B/design-report.txt`,
`live-B/result.json`, `live-B/runs/run_dev_minimodel.jsonl` 및 request hash objects.
이슈 본문은 `tasks/dev-train/current-dev20/16/public.yaml`을 사용했다.

새 외부 감사 파일은 `C:/pt/mini-contract-transfer-audit-20261120` 아래에 있다:

- `delivered-design-clauses.txt`: 실제 전달된 공통/B 지시 발췌.
- `selection-B.txt`: `bash_28` output에서 추출한 원문.
- `audit.json`: 원본 hash, 34개 request 확인, 입력 AST 비교, 판정과 해석 보완.
  Canonical JSON hash:
  `sha256:abb3c698c9b85f6a6682aa11530413d9ab33c843e57c958d6f32a4311e45b20e`.
- `runs/run_dev_contractaudit.jsonl`: 감사, call 29의 지시/선택 동시 노출, 문서 closeout.

이 기록은 닫힌 원본 기록의 입력 신규성 해석을 보완하는 별도 follow-up이다.
