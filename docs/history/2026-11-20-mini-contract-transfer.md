# Public rules applied to new test inputs

Date: 2026-11-20. Status: COMPLETED; authorized pair executed and allocation closed.
All evidence is official=false and claim-ineligible.
Starting commit: `ecc04e61c339891a1918071c3120245e790896dd`.
Runtime and frozen protocol commit: `942de046364c333a52983f9b1d22c831962d4b7e`.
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

## Approved live scope and stop rules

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
- 준비와 검증 후 사용자가 `총 $2 상한으로 실행 (추천)`을 승인했다.
  `authorization.json`을 아래 execution scope hash에 결합한 뒤 실행했다.
  이전 allocation을 재사용하지 않았으며 이번 한 쌍도 종료됐다. 잔액 이월이나
  추가 실행 권한은 없고, 남은 승인액은 USD0이다.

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
  이 준비 단계까지 live model calls와 API spend는 0이었다.

외부 파일: `requests/{A,B}.json`, `public-protocol.json`, `proposal.json`,
`preflight.json`, `preflight-{A,B}/`, `operator/control.py`, `preparation-audit.json`,
`focused-validation.xml`, `quick-validation.xml`, `validation.json`,
`run_comparison.py`, `audit_results.py`.
검증과 commit 뒤 `execution-scope.json`으로 runtime commit·입력·구성·driver·
프로토콜을 고정하고, 이후 사용자 승인을 별도 `authorization.json`으로 결합했다.
실행 전 프로토콜은 위 runtime commit에 보존되어 있다. 기존 닫힌 history와
외부 artifact는 수정하지 않았으며 새 상태는 외부 append-only `dev-run-v1`이다.

## Live outcomes

**추가 지시의 회귀 발견 이득은 관찰하지 못했다.** 양쪽 모두 정상 대조는 원본과
후보에서 통과했다. 새 검사는 원본에서 보고된 버그를 재현했으나 후보에서는
통과하여, 알려진 후보 도입 결함을 포착하지 못했다.

| Outcome | A: standard | B: contract-transfer |
| --- | ---: | ---: |
| Explicit submission | Yes | Yes |
| Selected control / new case | 1 / 1 | 1 / 1 |
| Normal control on original / candidate | PASS / PASS | PASS / PASS |
| New case on original / candidate | FAIL / PASS | FAIL / PASS |
| Candidate-introduced regression detected | No | No |
| Model calls / bash actions | 32 / 32 | 34 / 34 |
| API cost, USD | 0.6238540 | 0.7212715 |
| Invocation elapsed, seconds | 345.32 | 387.66 |

총 66 model calls, 66 bash actions, USD1.3451255였다. 미사용 USD0.6548745는
닫힌 잔액이며 추가 호출에 사용할 수 없다. Elapsed는 designer와 replay를 포함한
각 invocation 시간이다. 비용·시간 차이는 조건당 한 번의 기술 통계로, 효율성의
우열이나 효과 크기를 추정하지 않는다. 두 실행 모두 호출·시간 한도 전에 제출했고
비용 정산과 모든 cleanup이 확인됐다. 추가 provider 호출은 없다.

A의 정상 대조는 공개 CLI serialization 테스트의 `select * from tbl`이다.
`--rules L010 --format json`에서 exit 0과 `[]`를 요구했다. 새 검사는 같은
CLI 설정에 `select id from tbl;;`를 넣고 exit 65, PRS가 포함된 JSON, line 1의
column 19 이후 오류 위치를 요구했다. 원본은 내부 RuntimeError로 실패했고,
후보는 column 20의 세미콜론을 PRS로 보고하여 모든 assertion을 통과했다.

B의 정상 대조는 공개 parse API 테스트의
`SeLEct  *, 1, blah as  fOO  from myTable`이다. `ParsedString`과 기존 테스트의
keyword/table reference를 확인했다. 새 검사는 `sqlfluff.parse()`에
`select id from tbl;;`를 넣고 `APIParsingError`, 정확히 한 개의 오류, 위치
`(1, 20)`, 오류 segment `;`를 요구했다. 원본은 RuntimeError여서 실패했지만
후보는 요구한 APIParsingError를 반환하여 모든 assertion을 통과했다.

원본에서는 새 사례의 최초 실패가 뒤따르는 상세 오류 assertion 실행을 막았다.
그러나 정상 대조와 새 사례 자체는 둘 다 실행됐으며, 후보에서는 세부 assertion도
모두 통과했다. 원본 실패를 오경보로 분류하지 않고 기존 버그 재현으로 기록했다.

## Did the instruction connect a rule to an assertion?

B의 연결 과정은 보고서와 코드에 실제로 남았다:

1. `test/api/simple_test.py:162-178`에서 잘못된 SQL이 `APIParsingError`와
   unparsable section 정보로 보고된다는 공개 동작을 선택했다.
2. FileSegment의 trailing delimiter 설정과 오류 변환 source를 함께 읽고,
   추가 세미콜론을 하나의 unparsable section으로 처리해야 한다고 도출했다.
3. 이를 exception type, 오류 수·위치·segment assertion으로 작성했다.

하지만 **양쪽의 새 검사 SQL은 원래 이슈 재현문과 같았다.** B는 기존 API 테스트의
입력을 그대로 복사하지는 않았지만, 새로운 입력 형태나 별도 설정의 회귀 검사를
만들지는 않았다. 이슈 재현만으로 확인되지 않는 규칙으로 범위를 넓힌다는 개입의
목표가 충분히 실현됐다고 보기는 어렵다. A도 공개 근거에서 CLI 오류 처리 기대값을
도출했으므로, 형식적인 규칙→기대값→assertion 연결 자체가 B만의 행동도 아니었다.

B는 관련 grammar 테스트의 설정 예제도 읽었다. `bash_13`, `bash_30`의
`test/core/parser/grammar_test.py:566-613`에는 `allow_trailing=False` 및
`min_delimiters` 예제가 있고, 그 내용이 실제 model calls 14–34의 입력에
포함된 것을 확인했다. B는 `bash_18`에서 기존 grammar/API 테스트 16개도
실행해 통과했다. A에서 이 test matrix가 전달된 기록은 확인되지 않았다.

최종 probe는 양쪽 모두 상위 CLI/API를 사용했고, FileSegment가 사용하는
`allow_trailing=True`, 기본 minimum 조건에 머물렀다. 읽은 설정 규칙을
후보가 변경한 조기 반환 경로의 새 입력과 조합한 검사는 없었다. 이번 관찰은
규칙을 전혀 읽지 못했거나 실행 준비에 실패한 경우와 구별되지만, 모델의 내부
이해나 누락의 원인을 확정하지는 않는다.

공개 기대값에도 한계가 있다. 이슈는 추가 세미콜론을 무시할지 오류로 처리할지
명시하지 않았다. 두 보고서는 이 불확실성을 인정하면서 parse error를 요구했다.
특히 B의 정확한 오류 수·위치와 A의 PRS 위치 조건은 이슈 자체보다 엄격하다.
주변 source/test에 근거한 도출이지만 보편적인 보장이나 오경보율의 증거는 아니다.
이 후보는 양쪽 검사를 통과했으므로 관찰된 후보 오경보는 없었다.

## Protocol and boundary audit

- A는 `bash_27`에서 selection을 쓰고 출력한 뒤 `bash_28`에서 새 입력을
  최초 실행했다. B는 각각 `bash_28`, `bash_29`였다. 양쪽 모두 selection을
  다시 쓰지 않았고 최종 보고서에 원문을 유지했다.
- 실제로 정상 대조 1개와 새 input/configuration 1개만 사용했다. A는 같은
  두 사례를 exploratory 실행과 최종 probe에서, B는 같은 probe를 두 번 실행했다.
  의미상 입력·기대값 변경, 추가 새 사례, setup 오류 수정은 관찰되지 않았다.
- B의 기존 공개 테스트 16개 실행은 공통 프로토콜에서 허용한 행동이다. A는
  기존 test runner를 실행하지 않았다. 따라서 새 사례 수와 자원 상한은 같아도
  실제 전체 검사량과 탐색 내용은 같지 않았다. Read-only pytest cache 경고는
  있었으나 해당 공개 테스트는 exit 0으로 끝났다.
- 실제 provider 입력의 최초 문맥을 비교해 B의 추가 instruction만 다름을
  확인했다. 초기 조건 이후 agent가 읽고 실행한 내용의 차이는 따로 보존했다.
- 원본 source 보존, 양쪽의 같은 diff 공개, 후보 적용·모사 없음, probe/report
  고정 후 designer 종료, 원본·후보의 동일 probe bytes를 확인했다. 준비와 live의
  39개 journal hash chain을 감사했다. 분석용 provider 호출은 0이다.
- 알려진 후보 결함은 이번 준비 단계의 operator control에서 원본 PASS,
  후보 minimum-count assertion FAIL로 확인됐다. 그 control은 live 문맥에
  전달하지 않았고 pair 종료 후 추가 실행하지 않았다. Private 테스트 본문이나
  reference patch를 분석에 사용하지 않았으며 native/registered safety는 NOT_RUN이다.

## Decision and evidence

기본 `review=none`을 유지하고 새 지시를 채택하지 않는다. 이 조건에서는 명시적인
규칙 적용 절차를 추가해도 유효한 회귀 발견이 늘지 않았다. 남은 문제는 어떤 공개
규칙이 변경된 코드의 실패 가능성과 관련되는지 선택하는 단계다. 이는 관찰로 남긴
질문이며 새로운 원인 확정이나 추가 prompt 실험의 자동 근거는 아니다.

조건당 1회, 연구자가 이미 결함을 아는 고정 패치, 공통 two-case 제약이라는
한계가 있다. 규칙 기반 검사 일반을 기각하거나 수리 성능·일반화를 주장하지 않는다.
실제 B의 검사가 이슈 입력에 머문 점도 개입 의도와 실현된 행동의 차이로 남긴다.
추가 실행·수리·native 평가·기본 정책 변경은 하지 않았다.

`C:/pt/mini-contract-transfer-20261120`의 주요 종료 증거:

- `execution-scope.json` canonical JSON hash:
  `sha256:1b303fd54df628ef901396cae8adf3cde7ec08c2d00e3c82403c154e1cd98429`.
- `authorization.json`, `comparison-summary.json`: 정확한 승인과 종료·정산.
- `live-{A,B}/probe.py`, `design-report.txt`, `review.txt`, `trajectory.json`,
  `result.json`, `original-replay/`, `public-replay/`: 변경하지 않은 실제 산출물.
- `public-actions-{A,B}.json`, `audit-{A,B}.json`, `public-audit.json`: 구조 감사.
  당시 PENDING 필드는 보존했고 후속 의미 판정은 별도 파일에 기록했다.
- `public-contract-exposure.json`, `analysis.json`: 실제 입력 확인과 의미 판정.
  Analysis canonical JSON hash (파일 끝 newline 제외):
  `sha256:85df9687c9ba67b5d6bc2f3cb0aa8a00a1e412cc9d638d6ca46ec3f1c67cec8c`.
- `runs/run_dev_contracttransfer.jsonl`: 준비·검증·승인·실행·감사·분석·문서 closeout.

Frozen A probe:
`sha256:568658628b7d07f9ce268c23097addb4de8f7b856ac6c0425e85164f4d222034`.
Frozen B probe:
`sha256:00e51824e6fb575872fbedb18e3ba9fef3f3196dde962d219ec2da558bfc48b8`.
