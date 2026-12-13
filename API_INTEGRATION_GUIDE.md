# 개발용 조회 설정

공식 문서 확인일 2026-12-13

- [법제처 목록](https://open.law.go.kr/LSO/openApi/guideResult.do?htmlName=ordinListGuide) · [본문](https://open.law.go.kr/LSO/openApi/guideResult.do?htmlName=ordinInfoGuide)
- [네이버 뉴스](https://developers.naver.com/docs/serviceapi/search/news/news.md) · [이용약관](https://developers.naver.com/products/terms/)

## 자치법규
서버 프로세스에 승인된 LAW_OC와 공식 코드표에서 확인한 부산광역시 LAW_ORG, 영도구 LAW_SBORG를 공급한다. 실제 코드와 신청 승인 여부 미확인으로 기본값을 비웠다. 법제처 DRF lawSearch.do의 target=ordin, nw=1, knd=30001, query, page, display=20을 사용한다. 현재 범위는 현행 조례로 한정한다. 연혁·폐지 목록과 규칙은 조회하지 않는다. lawService.do는 자치법규ID를 ID에 전달한다. 인증값을 원문 링크에 싣지 않는다. 제개정 구분, 시행일과 공포일, 제목 기반 공식 링크를 현행 원문과 수동 대조한 후 도입한다. JSON 우선, XML 응답도 처리하며 예상 필드가 없으면 오류로 표시한다. 목록과 상세는 최대 16개 키, 5분 메모리 캐시를 쓴다.

## 네이버 뉴스
NAVER_CLIENT_ID와 NAVER_CLIENT_SECRET을 서버 프로세스에 설정한다. NEWS_KEYWORDS는 쉼표 구분이며 중복 키워드를 제거한다. 관련성은 등록된 지역 검색어로 정한다. search/news.json에 sort=date와 페이지당 20건을 요청한다. 화면은 원문 호스트·링크·게시일을 제공한다. 2.1~2.4항에 따라 원순서를 유지하고 날짜 선택 시 그날 첫 항목으로 이동한다. 결과 행을 제거하는 날짜 필터·중복 기사 삭제·DB 적재는 적용하지 않았다. 재조회는 기존 목록을 교체한다. 같은 질의 실패 시 현재 화면만 유지하고 새 질의 또는 24시간 경과 시 지운다. 공식 BI 표기 적합성은 공개 전 확인한다. 검색결과를 AI에 전달하지 않는다.

dev/job.py는 외부 스케줄러가 호출할 단발 진입점이다. 기본 비활성이며 ENABLE_DEV_JOB=yes에서만 실행하도록 작성했다. 운영 작업은 등록하지 않았다. 키워드마다 조회 후 결과를 버리고 runs.sqlite에 시각과 성공·실패·제한 상태만 남긴다. 실제 예약 활성화 전에 활용 목적과 약관 적합성, 일일 한도 및 중복 실행 잠금을 확인한다. 화면과 예약 작업의 호출 제한은 프로세스별이다.

두 API 모두 연결 시간 제한 6초, 일시적 연결 오류·5xx에 한 번 재시도, 429 수신 시 같은 프로세스에서 60초 대기 제한을 적용한다. 인증 실패는 즉시 중단한다. 개발 서버 재시작 시 메모리 상태가 초기화된다.
