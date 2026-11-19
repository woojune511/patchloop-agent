# GPT-5.4 harness research: first evidence review

Date: 2026-11-19. Public-source research, official=false, claim-ineligible.
No new benchmark run, provider experiment or solving-policy change.
Base commit: `404b0b1ebf690bd4708efcd77c440fef008d189d`.
External journal: `C:/pt/harness-research-20261119/runs/run_dev_harnessresearch.jsonl`.

## Question and selection

사용자는 인접한 프롬프트 실험을 멈추고, 우리 모델에서 mini-SWE-agent보다
높은 점수를 보고한 에이전트의 차별점을 먼저 조사하도록 요청했다.
최근 [후보 수 비교](2026-11-19-mini-candidates.md)는 추가 발견 이득을
보이지 않았고, [fresh solve](2026-11-19-mini-fresh-review.md)와
[새 태스크](2026-11-19-mini-review-transfer.md)에서도 검토 지시의
정확성 우위가 관찰되지 않았다. 제한된 비용을 또 다른 지시 변형에 쓰기 전에
외부 근거가 어떤 설계 결정을 지지하는지 확인할 필요가 있다.

질문: **GPT-5.4를 고정했을 때 mini보다 높은 결과를 낸 harness는 무엇이며,
차별점 중 무엇이 실제 개선 원인으로 뒷받침되는가?**

기준은 현재 `gpt-5.4-2026-03-05/xhigh`, mini v2.4.6
(`a83fcae82d2a08f0ee0c688f9d137b3566c097f8`)이다.
현재 40회 호출, 100회 bash, 1,470초 및 실행별 비용 상한은 외부 논문의
예산과 같지 않다. 공개 점수를 로컬 dev20 결과와 직접 비교하지 않는다.

검색은 GPT-5.4, mini-SWE-agent, SWE-bench, OpenHands, Terminal-Bench,
icat-agent, WarpGrep, SWE Atlas, LoopsBench 조합으로 시작했다.
검색 결과는 발견용으로만 사용하고, 아래 판단은 원 논문·작성 기관·공식
구현 설명에 근거한다. 전체 문헌을 망라한 체계적 문헌고찰은 아니다.
AI 도구로 검색·검토·작성했으며 독립 재현이나 독립 동료심사는 수행하지 않았다.

## Same model and effort: reported comparisons

아래는 논문에 보고된 점추정치다. 동일한 날짜의 모델 snapshot과 harness
commit까지 모두 대조한 재현 결과는 아니다. 행 사이의 벤치마크를 섞지 않는다.

| 에이전트 | 벤치마크 | GPT-5.4 effort | mini | 비교 대상 | 차이 |
| --- | --- | --- | ---: | ---: | ---: |
| Codex CLI | SWE Atlas v1, 284개 | xhigh | 38.00% | 43.49% | +5.49pp |
| icat-agent | SWE-bench Pro public, 731개 | xhigh | 59.1% | 67.4% | +8.3pp |
| 논문의 Claude Code SDK 구성 | 위 Pro 비교 | xhigh | 59.1% | 61.1% | +2.0pp |

출처: [SWE Atlas Table 1·Appendix J](https://arxiv.org/html/2605.08366v1),
[icat Table 1·§3](https://arxiv.org/html/2606.25514v1).

**Codex: 직접 비교 근거, 원인은 미분리.** Atlas는 조건별 3회 시도의 평균
pass@1이며, 환경은 16 CPU·16GB·6시간이다. Codex의 평균 도구 호출은
82회, mini는 58회였다. 당시 Harbor Codex에는 하위 에이전트 호출이 없었다.
따라서 이 차이를 멀티 에이전트 효과로 설명할 수 없다.
점수 증가와 추가 작업량의 관계는 관찰이며 인과적 ablation은 아니다.
[논문 §4.5·Appendix C/J](https://arxiv.org/html/2605.08366v1),
[Figure 7](https://static.scale.com/uploads/6691558a94899f2f65a87a75/Coding_Agent_Eval%20%285%29.pdf).

Atlas v1은 네트워크가 허용된 실험이며 rubric judge도 사용한다.
현재 v1.1은 judge·평가 기준·네트워크 조건을 변경했으므로 위 숫자는
2026년 5월 논문 결과로만 읽는다.
[논문 Appendix I/J](https://arxiv.org/html/2605.08366v1),
[공식 v1.1 안내](https://raw.githubusercontent.com/scaleapi/SWE-Atlas/main/README.md).

**icat: 유망한 설계 가설, 재현성 확인 필요.** 수정자와 검증자가 독립된
문맥에서 일하고 구조화된 결과로 소통한다. 검증자는 원본의 실패를 재현하며,
수정자는 생성 테스트 코드를 받지 않는다. 이슈가 불명확할 때만 Explorer를
먼저 투입한다. Claude Code 행은 연구자가 SDK로 만든 역할 분담 구성이다.
icat 평균 비용은 $1.49, 해당 SDK 구성은 $2.67이며 mini 비용은 미공개다.
논문은 $3·250 step 설정을 서술하지만 mini는 외부 리더보드 근거다.
통신 방식 비교도 서로 다른 구현 전체를 비교하므로 단일 요인의 증명은 아니다.
탐색 라우팅 제거 실험은 GPT-5-mini/Sonnet 4.5에서 수행되어 xhigh 근거와
구분해야 한다. [원 논문 §2·3·3.3](https://arxiv.org/html/2606.25514v1).

추가 검증 사항: 현재 [Scale 원본 보드](https://labs.scale.com/leaderboard/swe_bench_pro)는
GPT-5.4/xhigh mini 59.10%를 확인해 주지만, 일반 항목은 비용 무제한·250턴으로
설명한다. 비용 통제가 일치했다고 단정할 수 없다. icat 표의 mini
`431/731`은 계산하면 58.96%여서 표기 59.1%와도 맞지 않는다.
논문이 연결한 [코드 저장소](https://github.com/Intelligent-CAT-Lab/icat-agent)는
이번 GitHub connector와 web 조회 모두 404였다. 구현·예산 집계·반복 횟수를
독립 확인하지 못했으므로 보고 점수를 확정적 품질 우위로 승격하지 않는다.

## Same snapshot, unmatched effort: broader shortlist

[LoopsBench Table 2·Appendix F/L](https://arxiv.org/html/2608.00267v1)는
`azure/gpt-5.4-20260305`를 고정하고 112개 장기 태스크를 비교한다.
아래는 모두 외부 continuation 적용 전의 동일 열이다.

| Harness | Resolve rate |
| --- | ---: |
| Codex | 13.39% |
| Claude Code | 12.50% |
| GitHub Copilot | 10.71% |
| OpenHands | 6.25% |
| SWE-agent | 5.36% |
| mini-SWE-agent | 4.46% |

다만 mini는 `high`, 나머지는 adapter/provider 기본값 또는 별도 override를
사용한다. 2~24시간 예산과 mini 비용 무제한도 현재 실험 조건과 다르다.
따라서 다섯 harness를 후속 조사 후보로 찾는 근거이며, 우리 xhigh에서의
통제된 순위로 사용하지 않는다. 이 연구가 관찰한 차별점은 의존관계에 맞춘
진행, 테스트 작성, 문맥 갱신, 끝내지 못한 작업의 이어받기다. 지표 간 상관을
곧바로 특정 기능의 인과 효과로 읽지 않는다. [같은 논문 §3·Appendix F](https://arxiv.org/html/2608.00267v1).

## Mechanisms worth examining, and counterevidence

| 조사 축 | pinned mini와 다른 지점 | 아직 확인되지 않은 것 |
| --- | --- | --- |
| 검증의 독립성 | icat의 수정/검증 문맥 분리와 제한된 피드백 | 우리 실패가 자기 패치에 대한 편향 때문인지, 계약 이해 부족 때문인지 |
| 작업을 이어갈 문맥 관리 | Codex의 자동 compaction 및 입력 구성 | 짧은 로컬 실행에서도 문맥 포화가 실제 병목인지 |
| 실행량과 유효 탐색 | Atlas Codex의 더 많은 탐색·실행 | 동일 비용에서 추가 호출이 정확성 이득을 유지하는지 |
| 장기 진행 상태 | LoopsBench의 의존관계·미완료 작업·회귀 추적 | 현재 단일 이슈 태스크에 필요한 복잡성인지 |

mini의 현재 `DefaultAgent`는 메시지를 누적해 다음 호출에 전달하고 bash
행동의 결과를 이어 붙인다. 기본 루프에서 독립 검증자나 자동 compaction을
발견하지 않았다. 이는 pinned checkout의 `agents/default.py`를 읽어 확인한
범위이며, 모든 mini 설정이나 향후 버전에 대한 주장이 아니다.
같은 pin의 `config/benchmarks/swebench.yaml`에는 이미 코드 탐색, 재현 스크립트,
수정, 재실행, edge case 테스트 지시가 있다. 검증 지시의 존재 여부만으로
경쟁 harness와의 점수 차이를 설명할 수 없다.

Codex 공식 설명은 모델별 지시·도구·환경 정보를 구성하고, 문맥 한도에
가까워지면 compaction으로 계속 진행하는 방식을 설명한다. 캐시를 보존하는
입력 구성도 다룬다. 이는 실제 구현 차이를 뒷받침하지만 Atlas의 +5.49pp가
그 기능 때문이라는 실험은 아니다.
[Bolin, Unrolling the Codex agent loop](https://openai.com/index/unrolling-the-codex-agent-loop/).

반대 결과도 있다. GPT-5.4/**medium** 비교에서는 mini v2.4.6이
Terminal-Bench 1.1에서 55.0%, Codex 48.8%, Spell 45.0%였다.
SWE-bench Lite에서는 mini 56.0%, Codex 57.3%, Spell 57.0%였으며,
mini와 Spell의 차이는 유의하지 않았다. 복잡한 harness가 일관되게 낫다는
가설에는 반대되는 근거이며 xhigh 결과로 바꿔 읽으면 안 된다.
[O'Connor, v3 Appendix C.5.3](https://arxiv.org/html/2605.06898v3).

또한 Terminal-Bench 2.1의 GPT-5.4 비교에서는 시간 제한을 32배 늘리자
Codex와 **Terminus-2**의 약 20pp 격차가 대부분 사라졌다. mini와의 비교는
아니지만, 같은 모델의 점수 차이에 속도와 시간 제한이 크게 기여할 수 있다는
진단 근거다. [Buchanan et al., §6.2·Figure 6](https://arxiv.org/html/2611.08417v1).

## Decision and unresolved work

이번 결과가 바꾼 결정은 다음 실험의 선택 방식이다. 후보 개수나 검토 문구를
다시 변형하는 대신, **독립적인 검증 문맥**과 **Codex의 실행·문맥 관리**를
우선 읽을 대상으로 좁힌다. 이는 구현 채택이나 추가 실행 승인이 아니다.

우리 기록의 “검토를 했지만 결함을 잡지 못했다”는 관찰만으로는
자기확증 편향, 코드 계약 오해, 약한 oracle, 부족한 실행 예산을 구별할 수 없다.
icat의 분리가 도움이 될 가능성은 있지만, 검증자도 같은 계약을 잘못 이해하면
독립 문맥만으로 해결되지 않는다. 반대로 종료가 너무 빠르거나 호출 한도가
주된 원인이면 분리된 검증자를 추가하는 것이 예산을 더 소모할 수 있다.
이 대안들이 실제 기록에서 구별되기 전에는 새 정책을 도입하지 않는다.

후속 리서치는 (1) icat 코드 접근성과 정확한 통제 조건, (2) Atlas 당시 Codex
버전·도구·예산과 mini의 대응 조건, (3) 이미 확보한 공개 행동 기록에서 해당
병목의 발생 여부를 확인하는 순서다. 외부 벤치마크 task 해답이나 비공개
검사 내용을 solver 문맥에 넣지 않는다. 기존 minimal baseline을 유지하고
유료 실험은 중지한다. 이번 조사 자체는 품질 개선 실행 증거가 아니다.

## Validation

문서 변경만 수행했다. `tests/test_documentation_layout.py` 6개와
`git diff --check`가 통과했다. 결과는 외부 journal의 closeout에도 기록한다.
런타임 focused/fast/mock 검사는
이번 문서 변경 때문에 재실행하지 않는다. 기존 실험 기록과 사용자 변경은
보존하며, 새 provider/evaluator 실행은 0회다.
