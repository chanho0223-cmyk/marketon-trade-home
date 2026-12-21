# 마켓온 트레이드 · MARKETON TRADE 홈페이지

AI 자동매매 소프트웨어 **마켓온 트레이드**의 공식 소개 페이지입니다.
PC·모바일 공용 반응형 웹이며, 홈 화면에 설치해 앱처럼 쓰는 PWA입니다.

- 도입·이용권 문의 **010-2573-0260** (전화·문자)
- 국내주식(키움증권) · 코인 현물(업비트) · 코인 선물(바이낸스 선물)

## 구성

```
marketon-trade/
├── index.html                # 랜딩 페이지 (히어로 · 핵심기능 · 3대 시장 · 폰 뷰어 · 이용권 · 유의사항 · 문의)
├── manifest.webmanifest      # PWA 이름·색상·아이콘
├── sw.js                     # 오프라인 캐시 (v1.0.2)
├── assets/
│   ├── css/style.css         # 전체 스타일 (딥네이비 #020B26 · 시안 #00F5C4 · 블루 #00B4FF · 골드 #F5B82E)
│   ├── js/main.js            # 시작 화면(1.2s) · 모바일 메뉴 · 홈 화면 설치 안내 · 서비스워커 등록
│   └── img/
│       ├── icon-192.png · icon-512.png · icon-maskable-512.png
│       ├── icon-180.png (애플 터치) · favicon.png
│       └── splash.webp (900px) · splash-small.webp (560px)
└── scripts/
    ├── make-assets.py        # 원본 이미지 → 아이콘·스플래시 재생성 (Pillow)
    └── verify.py             # Playwright 검증 (PC 1440×900 · 모바일 390×844)
```

## 로컬에서 보기

```bash
cd marketon-trade
python3 -m http.server 8123
# http://127.0.0.1:8123/
```

`file://`로 열면 서비스워커·매니페스트가 동작하지 않으므로 로컬 서버로 확인하세요.

## 검증

```bash
python3 scripts/verify.py
```

- 콘솔 에러·페이지 예외·요청 실패 0건
- 이미지·매니페스트·아이콘 200 확인
- 1440 / 390 / 360 / 768 / 320px 가로 넘침 없음
- `tel:01025730260` · `sms:01025730260` 링크, 섹션 앵커, 모바일 하단 액션바, 시작 화면 1.2초 자동 닫힘
- 스크린샷: `../work/marketon-preview-desktop.png`, `../work/marketon-preview-mobile.png`
  (저장소에는 넣지 않습니다. 결과 요약은 `../work/marketon-check.json`)

## 아이콘·스플래시 다시 만들기

원본은 사용자가 준 두 이미지입니다.

- 아이콘 `attachments/2026-12-05/4955-4e3486fa2db14424b318cba65a8e5a84.jpg`
- 시작 화면 `attachments/2026-12-05/4954-f870b23c6d734101bf0a6dc1848302d1.jpg`

```bash
python3 scripts/make-assets.py
```

둥근 모서리 밖의 흰 여백은 딥네이비로 채워 아이콘이 캔버스를 꽉 채우게 했고,
마스커블 아이콘은 안드로이드 원형 마스크에서도 로고가 잘리지 않도록 80% 크기로 배치했습니다.

## 배포

정적 파일만 있으므로 어디든 올릴 수 있습니다.

- **GitHub Pages**: 저장소 → Settings → Pages → Source `Deploy from a branch` → `main` / `root`
- **Netlify / Vercel**: 빌드 명령 없이 루트 디렉터리를 그대로 배포
- 배포 후 HTTPS 주소에서 접속하면 안드로이드 크롬은 설치 배너, 아이폰 사파리는
  `공유 → 홈 화면에 추가`로 앱처럼 설치됩니다.

## 통합 플랫폼 링크 (2026-12-05)
홈페이지의 「운용프로그램 들어가기」·「로그인」·「대리점 라이선스」 버튼은 통합 플랫폼으로 연결됩니다.

- 로그인: https://moaon-invest-viewer.vercel.app/login
- 회원가입 / 대리점 라이선스: https://moaon-invest-viewer.vercel.app/signup (대리점: `?type=agency`)
- 회원 대시보드·정산: https://moaon-invest-viewer.vercel.app/dashboard
- 대리점 대시보드: https://moaon-invest-viewer.vercel.app/agency

앱 주소가 바뀌면 `index.html` 의 `moaon-invest-viewer.vercel.app` 를 한 번에 바꾸면 됩니다(5곳).

## 홈 공개 문구 정리 (2026-12-05)
- 「대리점이 하는 일」·「이윤 배분 예시」 카드 삭제(대리점 라이선스는 신청·로그인만 남김)
- 공개 홈에서 이윤·수익 배분 비율(70:30, 60:40, 마진 20%/30%) 문구 삭제
- 이용권 섹션 안내를 "운영관리회원은 월 사용료 없이 성과 기반으로 정산"으로 수정
- 서비스워커 캐시 `marketon-trade-v1.0.9` (이전 캐시 자동 정리)

## 통합 홈페이지 버튼 (2026-12-06)
소개 페이지에서 통합 플랫폼(`https://moaon-invest-viewer.vercel.app`)으로 바로 갈 수 있게 연결했습니다.

- 히어로 버튼 줄에 금색 「🌐 통합 홈페이지 바로가기」 버튼 추가
- 버튼 바로 아래 안내 박스: `회원가입 · 대리점 라이선스 신청 · 실시간 거래내역 · 월결산 확인` 안내 + `moaon-invest-viewer.vercel.app` 주소 표기
- 3대 시장 「거래내역 확인」 바 옆에 「통합 홈페이지에서 전체 보기 →」 링크
- 대리점 섹션에 통합 홈페이지 안내 문구, 푸터 바로가기에 「통합 홈페이지」 추가
- 스타일: `.btn-unified` · `.unified-note` · `.history-cta-link` · `.agency-unified`
- 서비스워커 캐시 `marketon-trade-v1.1.0`, `style.css?v=1.1.0`

## 회원 직접 운영·레버리지 1·2·3배 선택·대리점 노출 삭제 (2026-12-22)
- 히어로·3대 시장·폰 뷰어·이용권·유의사항 문구를 **"본사가 대신 운용하는 것이 아니라, 회원이 본인 계좌·API 키로 직접 설정하고 직접 운영하는 프로그램"**으로 수정
- 바이낸스 선물 카드: `레버리지 · 증거금 관리` → `레버리지 1·2·3배 회원 직접 선택` + `증거금 · 설정 회원 직접 조절`
- `승인회원`·`대리점` 공개 노출 삭제: 상단 메뉴·푸터의 「대리점」 링크, `#agency`(대리점 라이선스) 섹션, 통합 홈페이지 안내의 `대리점 라이선스 신청`, `운용프로그램 들어가기 (회원·대리점 로그인)` → `자동매매 프로그램 들어가기 (회원 로그인)`, `운영관리회원` 문구
- 서비스워커 캐시 `marketon-trade-v1.1.2`

## 요금제 추후 공개 문구 삭제 (2026-12-22)
- 이용권 카드 4장(1·3·6·12개월)의 `요금제 추후 공개` 문구 삭제
- `전화 문의`·`문자 문의` 버튼과 푸터·CTA의 전화/문자 안내는 그대로 유지
- 서비스워커 캐시 `marketon-trade-v1.1.3`

## 네이버 카페 가기 버튼 (2026-12-22)
- 히어로 버튼 줄에 네이버 그린 「☕ 네이버 카페 가기」 버튼(`.btn-cafe`) 추가
- 문의 CTA 카드 버튼 줄과 푸터 「바로가기」에도 네이버 카페 링크 추가
- 링크: https://cafe.naver.com/marketontrade (새 창, `target="_blank" rel="noopener noreferrer"`)
- 서비스워커 캐시 `marketon-trade-v1.1.4`, `style.css?v=1.1.1`

## 아직 정해지지 않은 것

- **이용권 요금**: 사장님 지시에 따라 금액은 넣지 않았습니다. 카드 틀(1·3·6·12개월)만 잡아 두고
  전화·문자 문의로 연결했습니다. 2026-12-22 `요금제 추후 공개` 문구는 삭제했습니다.
  요금이 정해지면 `index.html`의 `.plan-desc`를 바꾸면 됩니다.
- 사업자등록번호·주소·이메일은 확인되지 않아 넣지 않았습니다.
