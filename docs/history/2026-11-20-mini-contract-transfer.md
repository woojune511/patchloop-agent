# Public rules applied to new test inputs

Date: 2026-11-20. Status: PREPARED; LIVE_NOT_RUN, cost approval pending.
All evidence is official=false and claim-ineligible.
Starting commit: `ecc04e61c339891a1918071c3120245e790896dd`.
External state: `C:/pt/mini-contract-transfer-20261120`.

## Question, observations and alternatives

사용자가 SQLFluff의 같은 패치를 고정하고 기존 지시와 새 지시를 비교하는 작은
실험을 요청했다. 직전 [visibility 비교](2026-11-19-mini-patch-visibility.md)에서
두 모델 모두 관련 공개 테스트의 동작 규칙을 입력으로 받았지만, 최종 검사에
그 설정을 포함하지 못했다. 원래 버그 재현은 성공했으나 후보의 알려진 회귀를
놓쳤다. 이처럼 검증을 수행해도 잘못된 후보를 통과시키는 문제가 선택 이유다.

질문: **기존 테스트에서 규칙과 적용 조건을 추출해 이슈와 관련된 새로운 입력에
적용하도록 지시하면, 같은 검사 수에서 유효한 후보 회귀 발견이 나아지는가?**
새 문맥·반례 후보 수·diff 비공개 자체를 다시 비교하는 실험이 아니다.

가설은 규칙을 읽는 것과 구체적인 검사로 만드는 것 사이의 선택 단계를 지정하면
누락을 줄일 수 있다는 것이다. 규칙 이해 자체가 부족하거나, 다른 유효한 규칙을
선택하거나, 우연한 탐색 차이가 더 중요할 수도 있다. B가 절차를 따라도 결함을
놓치면 절차 준수만으로는 부족하다는 증거다. A도 찾으면 이 사례에서 추가 지시의
필요성이 약해진다. 원인을 미리 확정하거나 성공을 전제하지 않는다.

## Frozen comparison design

- Task: SQLFluff-1517, `tasks/dev-train/current-dev20/16/public.yaml`, base
  `304a197829f98e7425a46d872ada73176137e5ae`.
- Candidate: `C:/pt/mini-fresh-review-20261119/live-B/submitted.patch`;
  `sha256:730eaf4f2040e8a9be314938f27e48f63652b40a8133847889cc8ab73676e54b`.
  직전과 같은 선택된 공개 실패 사례다. Unseen 표본이나 일반화 검사가 아니다.
- Both: 새 upstream agent 문맥, read-only 원본 소스, `patch_visibility=shown`.
  같은 후보 diff를 `/tmp/candidate.patch`에 제공한다. 후보 적용·모사·수정한
  task 코드 실행은 금지한다. 기존 solver/reviewer 기록, operator 분석·반례,
  private 테스트·reference patch·native 결과는 제공하지 않는다.
- A: 기존 `TEST_DESIGN_TASK`와 공통 two-case protocol;
  `test_design_strategy=standard`.
- B: A와 같은 내용에 `CONTRACT_TRANSFER_INSTRUCTION`만 추가;
  `test_design_strategy=contract-transfer`.
- 양쪽 모두 기존 공개 테스트가 뒷받침하는 정상 대조 1개와 새 input/configuration
  1개를 선택한다. 새 입력을 실행하기 전에 정확한 두 입력·설정·기대값·공개 근거를
  `selection.txt`에 쓰고 출력한다. 이후 의미상 입력과 기대값을 바꾸지 않는다.
  Source 읽기와 기존 공개 테스트 실행, 같은 case의 setup 수정은 허용한다.
  추가 새 입력이나 sweep은 금지한다. Probe는 두 사례를 모두 실행하고 결과를
  구분한다. 이 공통 제약은 직전의 자유로운 focused-check 조건과 다르므로 당시
  결과를 이번 A로 재사용하지 않는다. 실제 준수 여부는 actions로 감사한다.
- B의 새 지시는 관련 기존 테스트에서 이슈 재현만으로 확인되지 않는 동작 규칙
  하나를 골라 근거 위치·적용 조건·기대 결과를 명시하고, 이슈 관련 새 입력에
  조합한 뒤 assertion으로 연결하라는 내용이다. 특정 함수·옵션·입력·알려진
  실패 원인을 넣지 않는다. A/B 모두 같은 정상 대조 예산을 가진다.
- 같은 입력 수는 같은 reasoning/token 사용량을 보장하지 않는다. 지시의 길이와
  구조도 intervention의 일부다. 검사 실행량·setup 실패·공개 테스트 사용량과
  비용·시간을 별도로 기록한다.
- 종료 시 probe/report를 고정하고 designer cleanup 확인 후 정확히 같은 bytes를
  원본과 후보의 별도 container에서 실행한다. 이후 모델 피드백·수리는 없다.

## Exact proposed live scope and stop rules

- mini-SWE-agent v2.4.6, revision `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
- Model `gpt-5.4-2026-03-05`, xhigh, desired output 25,000, input bound 250,000.
- Credential file `C:/Users/geonj/Documents/PatchLoop/.env`, host only.
- A then B, one fresh invocation each, USD1 per arm, USD2 total. Each: 40 model
  calls, 80 bash actions, 900 designer seconds; each later replay 180 seconds.
- Network none, no host mounts/socket/credentials/private data, read-only source,
  UID/GID 65534, 2 GiB memory, two CPUs, PID limit 128 and dropped capabilities.
  Use existing pinned images only; no automatic pull/build.
- Count immediately before dispatch; zero SDK retries. Stop remaining arms on
  count/transport/billing/cleanup uncertainty, runtime/input drift or replay
  infrastructure failure. Known limits are incomplete outcomes, not retry reasons.
- 이전 allocation은 모두 닫혔다. 준비와 검증이 끝난 후 정확한 새 scope hash에
  사용자 비용 승인을 결합해야 live 호출할 수 있다. 잔액 이월·자동 추가 실행은 없다.

## Outcomes, audit and decision

Primary: 공개 근거가 있는 동일 assertion이 원본에서 통과하고 후보에서 실패하여
후보 도입 결함을 드러내는가. 원본의 보고된 버그 재현은 별도 결과다. 단순 nonzero,
setup 오류, 실행 출력의 무조건 복사, 근거 없는 기대값은 발견 성공이 아니다.
두 사례가 모두 실행됐는지, 어떤 assertion이 실패했는지까지 확인한다.

과정 증거로 규칙의 출처·적용 조건·새 입력 조합·기대값·assertion 연결을 감사한다.
그 형식을 채우거나 검사 수를 맞춘 것만으로 품질 향상이라고 판단하지 않는다.
정보 노출, 원본 소스 보존, 사전 selection 고정, 두-case 제한과 setup-only 수정도
감사한다. 위반 시 비교 해석의 한계로 기록하며 보충 실행하지 않는다.

- B only: 이 알려진 고정 패치에서 지시의 국소 이득을 지지. 기본 정책 채택 아님.
- A only: 이 조건에서 추가 지시의 이득을 지지하지 않음; 실패 과정을 분석.
- Both: 이 조건에서 추가 발견 이득 없음.
- Neither: 규칙 선택·적용 가능성 판단·입력 조합·assertion 중 어디까지 수행됐는지
  확인. 절차 준수 여부와 결함 발견을 분리하며 추가 실험을 자동 진행하지 않음.

조건당 1회이며 알려진 결함에 대한 개발용 비교다. 효과 크기·확률·수리 성공률이나
held-out 일반화를 추정하지 않는다. Operator가 이미 결함을 알고 설계한 만큼
사후적 설계의 한계도 남는다. Native 및 registered-tool safety는 NOT_RUN이다.
기본 full-solving `review=none`과 기존 workflow는 유지한다.

## Implementation and preparation evidence

`ReviewRequest.test_design_strategy`는 원본 design에만 적용된다. 미지정 시
기존 visibility 진단은 그대로이며 full-solving loop에는 변경이 없다.

- Focused source checks 55개와 documentation checks 6개, 총 61개가 3.702초에
  통과했다. 새 strategy와 source mode의 잘못된 조합, 기존 모드 보존, 실제
  prepare/config/public-private 경계와 replay 순서를 포함한다.
- Ruff (`patchloop`, `tests`, 변경 diagnostic), 변경 로컬 문서 링크,
  `git diff --check`, 외부 driver syntax 검증을 통과했다.
- 각 조건 5회의 scripted call로 원본 source의 쓰기 금지, 같은 diff 공개,
  selection 출력, probe/report 고정과 designer 종료 후 두 replay를 확인했다.
  정상 대조는 원본·후보 모두 통과했고 operator의 공개 회귀 control은 원본에서
  통과, 후보에서 실패했다. 양쪽 모두 정확히 같은 probe bytes를 replay했고
  모든 container cleanup이 확인됐다. 이는 실행 경로 검증이며 발견 성능이 아니다.
- 실제 A/B config를 비교해 추가 instruction 외 차이가 없음을 확인했다.
  A template 411 words, B 528 words이며 공통 two-case protocol은 각각 한 번만
  포함됐다. 이는 task text 대입 전 word 수이며 실제 token 사용량은 아니다.
- Config A: `sha256:0093f01548dd255f3acd9d2b57f14d50bb958ef9387f9b032fd549a5e426cbb7`.
  Config B: `sha256:5f51757e16d2acae1aea9894e65bb0cbe7b61ac360a9f783ddb285400cca9773`.
- 19개 preparation journal의 hash chain과 capture→cleanup→replay 순서를
  감사했다. Live 요청에는 scripted commands나 operator control이 없다.
- Fast suite: 1,345 passed, one skipped in 388.424 seconds.
  Live model calls와 API spend는 0이다.

외부 파일: `requests/{A,B}.json`, `public-protocol.json`, `proposal.json`,
`preflight.json`, `preflight-{A,B}/`, `operator/control.py`, `preparation-audit.json`,
`focused-validation.xml`, `quick-validation.xml`, `validation.json`,
`run_comparison.py`, `audit_results.py`.
검증과 commit 뒤 `execution-scope.json`으로 runtime commit·입력·구성·driver·
프로토콜을 고정하고, 이후 사용자 승인을 별도 `authorization.json`으로 결합한다.
이 열린 기록에 준비를 마친 후 live 결과를 기록한다. 기존 닫힌 history와 외부
artifact는 수정하지 않으며 새 상태는 외부 append-only `dev-run-v1`에 남긴다.
