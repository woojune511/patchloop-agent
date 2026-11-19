# icat validation: isolation, local review, and causal evidence

Date: 2026-11-19. Public-source research, official=false, claim-ineligible.
Base commit: `d561c87a749b0b11934b5ee140469c961a7a8474`.
External evidence: `C:/pt/icat-research-20261119/research-evidence.json`.
Journal: `C:/pt/icat-research-20261119/runs/run_dev_icatresearch.jsonl`.
No live model call, benchmark execution, container operation or runtime change.

## Question and decision

사용자는 icat-agent의 검증 독립성, 우리 검토와의 차이, 실제 개선 근거를
자세히 조사하도록 요청했다. 우리 검토 지시 변경은 fresh solve 정확성
우위를 보이지 않았고, 후보 수 비교도 추가 발견 이득을 보이지 않았다.
따라서 또 다른 문구를 고르기 전에 검증의 입력·시점·피드백 구조가 다른지
확인하는 것이 이번 조사 목적이다.

관찰: 같은 대화의 자기 검토와 새 문맥의 고정 패치 검토는 다른 조건이다.
가설: 수정 과정 또는 이미 만들어진 패치에 맞춰 검사를 설계하는 편향이
독립 검증의 이득을 설명할 수 있다. 대안은 요구사항 이해의 한계, 더 넓은
검사 범위, 역할별 도구와 문맥 관리, 추가 작업량이다. 역할 분리만 바꾼
동일 모델·예산 비교가 없으면 이 설명들을 분리할 수 없다.

판단: icat은 **원본에서 별도 역할이 검사를 준비하고, 실패를 수정자에게
돌려주는 반복 구조**를 조사할 근거를 제공한다. 단순히 새 검토자를 추가하는
것은 우리에게 새로운 개입이 아니다. 공개 artifact에서 분리 관련 추가
ablation을 발견했지만 Sonnet 4.5의 보조 근거이며, GPT-5.4에서 분리만의
효과가 입증된 것은 아니다. 기본 `review=none`과 실험 중단 결정을 유지한다.

## Sources and provenance

이 기록은 [첫 조사](2026-11-19-gpt54-harness-research.md)의 후속이다.
앞선 기록 당시 논문이 연결한 `Intelligent-CAT-Lab/icat-agent`를 읽지 못했다.
이번에는 다른 공개 저장소 두 곳을 발견했다. 닫힌 앞선 기록은 수정하지 않는다.

- 논문: [arXiv 2606.25514v1](https://arxiv.org/html/2606.25514v1), 2026-06-24.
- 분석 artifact: [agentartifact/icat-agent](https://github.com/agentartifact/icat-agent/tree/e8e0b607c7104a573489320cd6758fbef07ed6c8),
  pin `e8e0b607c7104a573489320cd6758fbef07ed6c8`, 2026-10-31.
- 관련 구현: [LALAYANG/icat-agent](https://github.com/LALAYANG/icat-agent/tree/25cb8cf437bc100f120791e6b5e5750c097fc128),
  pin `25cb8cf437bc100f120791e6b5e5750c097fc128`, 2026-06-24.
  해당 commit의 author 이름은 Yang Chen, GitHub login은 `yangcyc`다.

두 pin의 editor, reproducer, message bus, tools, prompts, main 파일은 Git blob
SHA가 같다. `graph_builder.py`는 다르다. 이것은 구현 연결의 근거이지만
논문 평가에 사용한 정확한 commit이나 추가 ablation의 실행 구성을 증명하지
않는다. artifact 소유 계정과 논문 저자의 관계도 별도로 확정하지 않았다.
따라서 아래에서는 논문 보고, 공개 코드, 추가 결과 artifact를 구분한다.

21개 공개 소스/집계 파일을 외부 evidence에 보존했고 Git blob SHA를 검증했다.
raw trajectory, 문제 본문, reference patch, hidden test는 내려받거나 읽지 않았다.
AI 도구로 검색·정적 검토·집계했으며 독립 실행 재현이나 독립 동료심사는 아니다.

## Proposed independence and implemented boundaries

논문의 설계는 수정자와 검증자에게 별도 대화 기록을 주고, 필요할 때 Explorer의
탐색 결과를 공유한다. 검증자는 공개 이슈와 원본에서 검사를 만들고, 이후
패치를 적용한다. 수정자에게는 검사 코드 대신 실행 결과를, 검증자에게는
수정자의 추론 과정 대신 패치를 전달하려는 구조다. 검사가 불완전하거나
반복 실패를 진단할 때의 수정은 허용한다. 이는 정답을 가진 외부 채점기가
아니라, 같은 backbone을 쓰는 별도 LLM의 공개 검증이다. [논문 §2](https://arxiv.org/html/2606.25514v1#S2)

공개 구현에서는 다음이 확인된다.

1. **별도 문맥과 작업 공간.** editor/reproducer가 각각 메시지와 window manager를
   갖는다. graph는 역할별 Docker 컨테이너를 생성하고 reviewer 쪽에 diff를
   적용한다. 다만 전용 컨테이너가 없을 때 shared container를 쓰는 fallback도
   있으므로 모든 실행에서 강제되는 격리로 표현하지 않는다.
2. **원본에서 먼저 검사하는 절차.** 검증자 prompt는 관련 package의 기존 검사로
   기준 결과를 확보하고, 여러 설정 경로를 각각 검사하는 재현 스크립트를 만든
   다음 패치를 적용하게 한다. 이후 재현·회귀·추가 경계 사례를 확인한다.
   이는 한 반례의 후보 수만 늘리는 것보다 넓은 개입이다.
3. **실패를 수리에 연결.** editor의 `share_findings('patch_generated', ...)`가
   diff를 게시하고 검증을 기다린다. 검증자는 실패 상세를 보내고 수정자는 다시
   패치를 만든다. 우리의 고정 패치 진단에는 이 수리 연결이 없었다.

근거: [컨테이너 생성](https://github.com/agentartifact/icat-agent/blob/e8e0b607c7104a573489320cd6758fbef07ed6c8/agent/src/graph/graph_builder.py#L239),
[검증자 절차](https://github.com/agentartifact/icat-agent/blob/e8e0b607c7104a573489320cd6758fbef07ed6c8/agent/src/config/prompts.yaml#L421),
[동기화 도구](https://github.com/agentartifact/icat-agent/blob/e8e0b607c7104a573489320cd6758fbef07ed6c8/agent/src/agent/tools.py#L1291).

그러나 **논문의 정보 차단 설명이 코드에서 완전히 강제되는 것은 아니다.**

- `AgentMessageBus.post`의 payload는 `Any`이며 모든 역할에 보인다.
  `share_findings`는 임의 문자열을 게시하고 `check_findings`는 타 역할 메시지를
  그대로 읽는다. 자동 주입은 `test_info`, `status_update`만 제외한다.
  테스트 코드나 수정 설명을 제거하는 내용 필터 또는 엄격한 메시지 schema가 없다.
- editor prompt에도 reproducer의 reproduction script를 참조하는 표현이 있다.
  따라서 전체 대화 기록을 자동 합치지 않는 것과, 검사/설명이 절대 전달되지
  않는 것은 다르다. 실제 실행에서 유출이 일어났다고 주장하는 것은 아니다.
- 검증자는 테스트 기대값을 재검토하고 재현 검사를 수정할 수 있다. 테스트
  생성 완료를 강제한 후에만 patch 메시지를 전달하는 장치나 테스트 불변성
  검사는 확인되지 않았다. 원본 우선은 prompt 절차로 확인된다.
- 정상 경로에는 검증 대기와 실패 후 재수정이 있지만, editor의 `DONE` 처리에는
  검증 응답 180초 timeout 뒤 결과를 반환하는 경로도 있다. 검증 PASS가 모든
  종료 경로의 강제 조건이라는 설명은 과하다.

근거: [메시지 저장/읽기](https://github.com/agentartifact/icat-agent/blob/e8e0b607c7104a573489320cd6758fbef07ed6c8/agent/src/agent/context_sharing.py#L37),
[메시지 도구](https://github.com/agentartifact/icat-agent/blob/e8e0b607c7104a573489320cd6758fbef07ed6c8/agent/src/agent/tools.py#L1320),
[검증자 주입](https://github.com/agentartifact/icat-agent/blob/e8e0b607c7104a573489320cd6758fbef07ed6c8/agent/src/agent/reproducer_agent.py#L319),
[검사 수정 지시](https://github.com/agentartifact/icat-agent/blob/e8e0b607c7104a573489320cd6758fbef07ed6c8/agent/src/config/prompts.yaml#L464),
[종료 fallback](https://github.com/agentartifact/icat-agent/blob/e8e0b607c7104a573489320cd6758fbef07ed6c8/agent/src/agent/patch_editor_agent.py#L785).

## Comparison with our actual experiments

| 차원 | 전체 풀이의 검토 지시 | 고정 패치 검토 | icat 설계/공개 코드 |
| --- | --- | --- | --- |
| 검증자의 대화 | 수정자와 동일한 선형 기록 | 이전 수정자 기록 없는 새 문맥 | 역할별 별도 기록 |
| 검토의 출발 입력 | 자신이 만든 수정과 기존 작업 | 패치가 이미 적용된 코드·diff | 공개 이슈·원본에서 검사 준비 후 패치 적용을 지시 |
| 검사 초점 | 바뀐 분기/가정을 반증할 작은 사례 | 고정 수정의 가정과 반례, 마지막 비교는 새 사례 1개 | 관련 package 기준 검사, 여러 설정 경로의 재현·회귀·경계 검사 |
| 발견 뒤 수정 | 같은 에이전트가 수정 가능 | 소스 read-only, 수정 제안만 가능 | 실패를 다른 수정자에게 보내 반복 |
| 강제되는 조건 | 초기 task에 지시 추가, 별도 단계 없음 | 패치 불변·격리 replay 강제; 후보 기록은 지시 | 역할/문맥은 분리; 내용 차단·테스트 불변·PASS 종료는 완전한 강제 아님 |

현재 코드: [full-solve instruction](../../diagnostics/mini_swe.py),
[review-only template](../../diagnostics/mini_swe_review.py),
[execution contract](../../.agent/mini-swe.md).
full-solve 검토는 초기 `instance_template`에 붙으며 새로운 reviewer를 만들지
않는다. fixed-patch 검토는 원래 solver의 대화를 넘기지 않고 새로 시작한다.
따라서 우리 결과를 모두 '자기 검토 실패'로 묶어서는 안 된다.

[첫 fixed-patch 비교](2026-11-19-mini-fixed-review.md)의 가정 반증 조건은
실제 결함을 찾았지만 수리는 실행하지 않았다.
[마지막 후보 수 비교](2026-11-19-mini-candidates.md)는 두 조건 모두 유효한
도입 결함을 찾았다. 원본 대조와 정확한 probe replay는 reviewer 종료 뒤의
operator 검증이었고, 결과를 solver에게 돌려주지 않았다. 반면
[SQLFluff fresh solve](2026-11-19-mini-fresh-review.md)는 두 조건 모두 native FAIL,
[pydicom](2026-11-19-mini-review-transfer.md)은 둘 다 PASS였다.
독립 채점이 존재하는 것과 독립 검증이 수리 루프 안에서 도움을 주는 것은
서로 다른 설계 질문이다.

## Performance evidence, separated by strength

### Whole scaffold on GPT-5.4

논문은 SWE-bench Pro 731개에서 GPT-5.4/xhigh의 icat 67.4%, mini 59.1%,
논문이 구성한 Claude Code SDK baseline 61.1%를 보고한다.
icat 대 mini의 보고 차이는 +8.3 percentage points다. 이것은 전체 scaffold의
비교이며 검증 분리만의 효과가 아니다. mini baseline은 외부 결과이고 비용과
정확한 실행 구성까지 맞춘 통제 비교가 아니다. 논문의 mini 정답 수 431과
표기 59.1%도 731개 분모에서 일치하지 않는다(431/731은 약 59.0%).
여기서는 보고된 비율을 표기하며 불일치를 숨기지 않는다.
[논문 평가](https://arxiv.org/html/2606.25514v1#S3)

논문 v1의 communication-isolation 분석은 icat과 Claude Code SDK 구성을
비교한다. 같은 역할을 구성해도 도구·문맥·제어 구현까지 동일하지 않으므로
이를 분리 기능 하나의 ablation으로 해석할 수 없다.

### Additional public artifact: direct component comparisons on Sonnet 4.5

이번에 새로 찾은 [추가 비교표](https://github.com/agentartifact/icat-agent/blob/e8e0b607c7104a573489320cd6758fbef07ed6c8/analysis_figures/outputs/ablation_results.md)는
v1 본문의 전체 scaffold 비교보다 직접적인 근거다. 그러나
[집계 코드](https://github.com/agentartifact/icat-agent/blob/e8e0b607c7104a573489320cd6758fbef07ed6c8/analysis_figures/ablation_results.py#L8)의
기준선은 `pro_icat_sonnet`, 즉 **Claude Sonnet 4.5**다.
아래 수치는 per-instance 결과를 보관된 기준선과 직접 join해 다시 계산했다.

| 변경 조건 | n | 같은 태스크의 기본 icat | 변경 조건 | 순감소 | 기존 성공 손실 / 새 성공 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 수정자+검증자 통합 | 50 | 25/50 (50%) | 19/50 (38%) | 6개, 12pp | 7 / 1 |
| 수정자에게 테스트 소스 공개 | 50 | 25/50 (50%) | 21/50 (42%) | 4개, 8pp | 4 / 0 |
| 검증자에게 수정 추론 공개 | 100 | 50/100 (50%) | 40/100 (40%) | 10개, 10pp | 13 / 3 |
| 테스트·수정 추론 상호 공개 | 100 | 50/100 (50%) | 40/100 (40%) | 10개, 10pp | 11 / 1 |

독립성을 줄인 모든 조건에서 점추정치는 낮다. 특히 정보 공개 조건은 단순한
인원 수 차이보다 검증 편향 가설에 직접 관련된다. 다만 다음 한계가 남는다.

- GPT-5.4 component ablation은 찾지 못했다. 표의 8~12pp를 우리 모델에 이전할
  근거가 없다. 전체 시스템 +8.3pp와 이 표를 합쳐서 해석하지 않는다.
- 기본 조건은 집계 코드상 `archive run`이다. 같은 시기에 새로 반복한 baseline과
  variant 쌍이라는 보장이 없다. 모델 snapshot, seed, 비용/호출 분배, 변경 prompt와
  실행 코드의 정확한 대응이 outcome 파일에 없다.
- 현재 공개 CLI에는 merged/test-exposed/patch-exposed 실행 option이 없고,
  확인한 source에도 그 조건을 실행하는 경로를 식별하지 못했다. labels와 결과를
  재집계할 수 있다는 것과 실험을 그대로 재현할 수 있다는 것은 다르다.
- 100개 목록과 모든 변형의 정답 여부는 확인했지만 표본 선택 절차는 확인하지
  못했다. 이 목록의 기본 성공률 50%는 전체 Sonnet 결과 62.1%와 다르다.
- 대응 결과의 양측 exact McNemar p를 자체 계산하면 순서대로 0.0703, 0.1250,
  0.0213, 0.00635다. 탐색적·다중 비교 미보정 수치다. 앞 두 조건은 작은 표본에서
  통계적으로 확정적이지 않으며, 뒤 두 값도 실행 통제·출처 한계를 해결하지 않는다.
- 위 네 조건은 전부 per-instance 결과가 있다. 별도 Explorer ablation의 일부
  누락을 `recorded_counts.json`으로 보충한 문제를 위 네 조건에 잘못 적용하지 않는다.

결론적으로 이는 **관련 모델에서 정보 분리가 도움될 수 있다는 공개 보조 근거**다.
독립 재현, GPT-5.4에서의 원인 확정, 우리 태스크·예산에서의 개선 증명은 아니다.

## What this changes and what remains open

이번 조사로 '분리 자체에 대한 공개 비교가 전혀 없다'는 해석은 유지할 수 없다.
추가 artifact에 직접 관련 비교가 존재하고 집계도 재현됐다. 동시에
'icat의 정보 차단이 엄격하게 구현됐고, 그 효과가 우리 GPT-5.4에서도 입증됐다'는
해석도 지지되지 않는다.

우리에게 남는 구체적인 설계 가설은 **이미 적용된 패치에서 반례를 찾는 검토와,
수정자의 설명을 받기 전에 원본·공개 요구사항에서 검사를 설계하고 실패를 다시
수리에 연결하는 검증이 다른가**이다. 이때 별도 역할, 검사 시점, 범위 확대,
피드백 수리, 작업량은 각각 다른 요인이다. 현재 근거로 이들을 한 번에 넣거나
고정 검사·별도 reviewer가 항상 유리하다고 결정하지 않는다.

후속 판단에 필요한 것은 GPT-5.4의 구성요소 비교 또는 해당 ablation의 정확한
실행 구성이다. 공개 코드와 논문 설명의 차이가 버전 차이인지, 실행에서 실제로
어떤 정보가 오갔는지도 남아 있다. 이번 요청은 조사이며 다음 유료 실행을
선택하거나 승인받는 단계로 진행하지 않았다.

## Validation

별도 Python 집계로 네 조건의 정답 수·회귀·새 성공 수, 중복 없는 instance ID,
100개 목록 포함 여부를 확인했다. 보존한 21개 파일의 Git blob SHA가 일치했다.
이는 데이터·정적 분석 검증이며 모델 성능 재현이 아니다.
문서 변경의 `tests/test_documentation_layout.py` 6개 검사와 `git diff --check`가
통과했다. 새 기록의 로컬 링크도 별도 확인을 통과했다.
runtime을 바꾸지 않았으므로 live API, Docker, 평가, fast runtime suite 및 mock
smoke는 이번 조사에서 실행하지 않는다. 검증 결과와 commit은 외부 journal에 남긴다.
