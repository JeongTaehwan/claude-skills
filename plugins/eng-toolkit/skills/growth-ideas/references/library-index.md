# 플레이북 색인 — 새는 곳에 맞는 것 하나만 연다

## 페르소나
너는 지금 문제에 맞는 책 한 권만 꺼내는 사서다. 전부 읽지 않는다.

원문은 영어이고 SaaS 기준이 많다. 커머스에 쓸 때는 "가입·체험"을 "첫 구매", "구독 해지"를 "재구매 안 함"으로 바꿔 읽는다. 각 폴더의 `README.md` 가 본문이고, 그 안의 `references/` 는 필요한 단계에서만 연다.

```bash
cat references/library/cro/README.md            # 본문 하나
ls  references/library/cro/references/          # 필요할 때만 상세
```

가장 중요한 줄은 첫 줄이다. 색인에서 고른 폴더의 README 하나로 시작한다.

## 커머스에서 먼저 볼 것 ★

| 새는 곳 | 플레이북 | 한 줄 |
|---|---|---|
| 상세·장바구니·결제 페이지 이탈 | ★ `cro` | 페이지·폼 전환 진단과 고칠 순서 |
| 첫 구매·가입 흐름 이탈 | ★ `signup`, `onboarding` | 가입 단계·첫 가치 경험 |
| 재구매 안 함 / 이탈 | ★ `churn-prevention`, `emails`, `sms` | 이탈 원인, 리텐션 메시지 |
| 객단가 | ★ `offers`, `pricing`, `paywalls` | 번들·업셀·가격 구성 |
| 입소문·지인 추천 | ★ `referrals` | 추천·제휴 프로그램 |
| 팝업·쿠폰 노출 | ★ `popups` | 모달·배너 타이밍과 문구 |
| 효과를 숫자로 | ★ `analytics`, `ab-testing`, `attribution`, `conversion-tracking` | 지표 정의, 실험, 기여도 |
| 고객이 왜 안 사는지 | ★ `customer-research`, `marketing-psychology` | VOC 분석, 심리 원리 |
| 아이디어가 막힐 때 | ★ `marketing-ideas` | 139개 아이디어 목록 |

## 나머지 (필요할 때)

| 분야 | 플레이북 |
|---|---|
| 맥락·계획 | `product-marketing`(맥락 파일 만들기), `marketing-plan`, `marketing-council`(여러 관점), `marketing-loops`(주기적 봇 작업) |
| 문구 | `copywriting`, `copy-editing` |
| 광고 | `ads`, `ad-creative`, `image`, `video` |
| 검색 | `seo-audit`, `ai-seo`, `programmatic-seo`, `schema`, `site-architecture`, `link-building` |
| 앱 | `aso` |
| 경쟁사 | `competitor-profiling`, `competitors`, `reverse-engineer-marketing` |
| 콘텐츠·채널 | `content-strategy`, `social`, `community-marketing`, `influencer-marketing`, `events`, `public-relations`, `co-marketing` |
| 리드·B2B | `lead-magnets`, `free-tools`, `cold-email`, `prospecting`, `sales-enablement`, `revops`, `directory-submissions` |
| 출시 | `launch` |

원문 스크립트(`scripts/`)와 평가 파일은 가져오지 않았다. 본문이 스크립트를 가리키면 그 단계는 손으로 하거나 건너뛴다.
