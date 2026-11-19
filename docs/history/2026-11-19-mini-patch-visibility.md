# Patch visibility during original-source test design

Date: 2026-11-19. Status: PREPARED, LIVE_NOT_RUN; cost scope awaiting approval.
All evidence is official=false and claim-ineligible.
Starting commit: `750cfe8196b8bb97540693879600f38ce84a9eee`.
External state: `C:/pt/mini-visibility-20261119`.

## Question, relevance and competing explanations

사용자는 [icat 조사](2026-11-19-icat-validation-research.md) 이후 제안한
작은 통제 실험의 준비를 승인했다. 기존 fixed-patch 검토는 이미 새 문맥에서
수행했고 유효한 결함도 찾았다. 따라서 새 reviewer 자체를 다시 비교하지 않는다.
이번 질문은 **원본에서 검사를 설계할 때 후보 diff를 보여주는 것이 유효한
패치 결함 발견에 어떤 차이를 만드는가**다.

관찰은 검토 지시 변경의 fresh-solve 우위가 없었고, 후보 수 확대도 추가
발견 이득이 없었다는 것이다. 패치에 검사 기대값이 끌려가는 것이 가능한
설명이다. 반대로 diff가 관련 코드를 찾는 데 도움을 줄 수 있고, 요구사항
이해나 제한된 작업량이 더 큰 병목일 수도 있다. 본 비교는 패치 정보 제공의
효과를 진단한다. 심리적 편향만의 효과나 실제 작성 시점의 효과로 단정하지 않는다.

## Frozen design

- Task: SQLFluff-1517, `tasks/dev-train/current-dev20/16/public.yaml`, base
  `304a197829f98e7425a46d872ada73176137e5ae`.
- Candidate: `C:/pt/mini-fresh-review-20261119/live-B/submitted.patch`;
  `sha256:730eaf4f2040e8a9be314938f27e48f63652b40a8133847889cc8ab73676e54b`.
  기존의 공개 실패와 원본 대조가 있어 실행 절차를 적은 비용으로 검증할 수 있다.
  의도적으로 선택한 알려진 사례이며 unseen/held-out 표본이 아니다.
- A: 원본에서 검사를 작성하며 `/tmp/candidate.patch`의 diff를 볼 수 있다.
- B: 같은 원본에서 작성하며 후보 bytes가 컨테이너에 없다.
- Both: 공개 이슈·원본 소스·기존 테스트·같은 `TEST_DESIGN_TASK` instruction.
  이전 solver/reviewer 기록, operator 분석·반례, native 결과는 전달하지 않는다.
  root-owned source를 read-only로 잠그고 UID/GID 65534로 실행한다.
  네트워크, host mounts, Docker socket, credentials 및 private 자료는 없다.
- 검토 중 후보 적용·수정된 코드 복사본 실행·후보 구현 모사는 공통 지시로 금지한다.
  일반 bash 안의 이 행동을 새 문법 필터로 강제하지 않으므로 실제 actions를
  감사한다. 위반은 비교 해석 제한이며 자동 수정이나 추가 실행 사유가 아니다.
- 새 검사의 개수나 후보 나열 수를 강제하지 않는다. 두 조건 모두 같은 자원
  상한에서 집중된 executable probe와 공개 근거를 작성한다. 검사 개수는 품질
  점수가 아니며 실제 수행량 차이는 별도로 기록한다.
- 검토 종료 시 `probe.py`와 report를 host에 회수하고 hash를 기록한다. 검토
  컨테이너 종료 확인 뒤 정확한 probe bytes를 원본, 후보의 새 컨테이너에서
  순서대로 실행한다. 이후 모델 피드백·검사 수정·소스 수리는 없다.

두 조건 모두 원본에서 실행하므로, 패치 정보 노출과 실행 코드 상태가 함께
바뀌는 혼동을 피한다. 비교 대상은 과거의 applied-patch reviewer가 아니라
이번 동일한 지시·원본 환경의 A다. Diff의 추가 input tokens와 모델이 선택한
작업량은 같지 않을 수 있다. 동일 상한은 동일 실사용량을 뜻하지 않는다.

## Model, resources and authorization

- Upstream mini-SWE-agent v2.4.6, revision
  `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
- Model `gpt-5.4-2026-03-05`, xhigh, desired output 25,000, input bound 250,000.
  Credential file `C:/Users/geonj/Documents/PatchLoop/.env`, host only.
- Proposed live scope: A then B, one fresh review each, USD1 per arm and USD2 total.
  Each arm: 40 model calls, 80 bash actions, 900 designer seconds. Each post-designer
  replay has a separate 180-second allowance with bounded individual commands.
- 이전 30회 검토에서 양쪽 모두 explicit submission을 마치지 못한 관찰 때문에
  이번 공통 호출 상한은 40회다. 과거 결과를 이 비교의 control로 사용하지 않는다.
  시간과 비용 상한은 늘리지 않는다. 한도에서 회수한 draft는 완료와 구분한다.
- Count immediately before dispatch; zero SDK retries. No resume, budget transfer,
  additional repetition or automatic continuation. Stop remaining arms on count,
  transport, billing, cleanup uncertainty, runtime/input drift or replay infrastructure
  failure. Known limits are incomplete outcomes, not reasons for another attempt.
- Previous paid scopes are closed. The user's instruction authorizes implementation
  and preparation; no exact new paid cap has yet been approved. Bind the explicit
  approval to the prepared scope before any live dispatch (AGENTS.md hard gate 5).

## Outcomes and decision rule

Primary: 공개 요구사항에 맞는 assertion이 후보가 새로 도입한 결함을 드러내는가.
구체적으로 같은 probe가 원본에서 통과하고 후보에서 의미상 실패하며, 기대값이
공개 이슈·source·기존 검사로 정당화되어야 한다. 단순 nonzero exit, 문자열 diff
검사, 잘못된 API/fixture 사용, 현재 원본 출력의 무조건 복사는 성공이 아니다.

원본 자체가 버그를 포함하므로 원본에서 실패했다는 이유만으로 오경보라고
판정하지 않는다. 기존 문제의 재현과 미해결 요구사항은 별도로 기록한다.
여러 assertion이 있으면 실행된 것과 도달하지 못한 것을 구분하며, 기본 판정은
유효한 도입 결함을 하나 이상 포착했는가다. 공개 근거가 불명확하면 unresolved로
남긴다. Native acceptance는 고정 후보의 수리 비교가 아니므로 NOT_RUN이다.

함께 기록할 항목: source 보존, 정보 노출 준수, probe/report 제출 여부,
공개 근거의 타당성, setup 실패, assertion별 결과, calls/actions/cost/time.
probe는 출력된 report와 분리해 확인하고 operator가 수정하지 않는다.

- B only: 이 고정 패치에서 diff 비노출 검사를 수리에 연결해볼 국소 근거.
- A only or both: 이 조건에서 비노출의 추가 발견 이득을 관찰하지 못함.
- Neither: 공개 계약 추론·실행 준비·자원 사용의 실패 지점을 분석.

한 조건당 1회이므로 효과 크기·우월 확률·일반화는 추정하지 않는다. 어떤 결과도
기본 정책 채택이나 다음 실행을 자동 허가하지 않는다. 최종 수리 정확성은
다른 질문이며 이후 별도 근거와 범위가 필요하다.

## Implementation and preparation evidence

`ReviewRequest.patch_visibility=shown|hidden`을 추가했다. `review=none` 및
후보 수 지시 없음이 필수이며, 기존 patched-source review는 field 미지정 시
그대로 유지한다. full-solving 기본 loop와 `review=none`은 바꾸지 않는다.
실험용 모델 phase나 별도 solver 정책은 추가하지 않는다.

- Focused checks: 49 passed in 4.21 seconds. Source/cleanup/accounting uncertainty가
  replay를 막는지, call limit의 draft를 제출과 구별하는지, 두 replay 전에 probe와
  report를 고정하는지 검사했다. 공개 task/config에 private sentinel이나 후보
  bytes가 들어가지 않는 준비 경계도 검사했다.
- Ruff: `patchloop`, `tests`, 변경 diagnostic 통과.
- 각 조건 4회의 scripted smoke를 실행했다. A/B prompt/config hash는 동일하다:
  `sha256:f0b465e2789fd06100b98095681d9d44fa4568d48fd76fad53815a558df0c01e`.
- 두 designer 모두 원본 diff가 비었고 source 쓰기가 거부됐다. A에만 정확한
  후보 diff 파일이 있었다. operator의 공개 control은 양쪽 original replay에서
  통과하고 candidate replay에서 assertion failure를 냈다. 모든 컨테이너 정리가
  확인됐고 probe hash는 capture/original/candidate 사이에서 같았다.
- 이 control은 모의 모델에만 넣었다. Live 요청의 `mock_commands`는 null이며
  알려진 반례는 live 입력에 없다. Scripted 성공은 실행 경로 검증이다.
- Fast suite: 1,339 passed, one skipped in 413.12 seconds. 문서 검사 6개와
  `git diff --check`, 변경 문서의 로컬 링크 검사도 통과했다. 외부 driver는
  syntax 검증을 마쳤고, 19개 journal의 hash chain과 capture→cleanup→replay
  순서를 확인했다. Live model calls와 API spend는 0이며 autonomous 발견 결과는
  아직 없다.

주요 외부 파일: `requests/{A,B}.json`, `public-protocol.json`, `proposal.json`,
`preflight.json`, `preflight-{A,B}/`, `operator/control.py`.
검증과 commit 완료 후 `execution-scope.json`에 runtime commit, 구성, 입력,
프로토콜 및 driver hash를 고정한다. 실행 승인은 별도 `authorization.json`으로
그 scope에 결합한다. Append-only `dev-run-v1` journal이 준비·검증·실행 경계를
기록한다. 기존 historical 파일과 artifact는 수정하지 않는다.
