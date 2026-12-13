# 영도구의회 의정지원 플랫폼 구조 · 2026-12-13

GitHub 연결에서 CHO-ai-9/CHO9 한 곳과 원격 main cb6bca9adb9345b85503a24686d46ff716d1cdaf를 확인했다. 로컬 dev/diagnosis f51a520의 보고서와 재현 코드에서 dev/platform-stabilization을 분기했다. GitHub 해당 SHA의 결합 상태 목록은 비어 있었고 Vercel 인증 재시도에도 팀 목록이 반환되지 않았다. 실제 배포 SHA와 운영 서버 위치는 미확정이다.

## 실행 경로
1. index.html의 공개 CONFIG → 검색 문자열 사전 계산 → 화면별 검색값과 전역 샘플 표시 설정 적용 → 6건씩 목록 또는 카드 표시. 즐겨찾기는 기존 localStorage 키를 유지한다. 발언 초안은 브라우저 메모리에서 조립한다.
2. prompt-system.html은 기존 독립 도구다. 5개 작업 유형과 설정 JSON 입출력을 유지한다. 두 HTML 모두 단독 원본으로 편집한다.
3. node build.mjs → dist의 HTML 두 개, CSS 두 개, JS 두 개, PNG 두 개. 정적 배포에는 API·SQL·보고서가 없다. dist 직접 수정 금지. 원본 내 스크립트가 길어 편집이 어려운 한계가 남는다.
4. python dev/server.py → 루프백 /lookup → /api → dev/services.py → 공식 서비스. 기존 시범 화면에는 개발 서버에서만 이동 링크를 추가한다. 운영 메뉴·백엔드가 확인되지 않아 개발 도구는 분리했다.
5. SQL은 별도 개발안이다. 로컬 Supabase 사용자 역할 조회 외에 정적 화면은 Postgres를 호출하지 않는다. 로컬 SQLite는 뉴스 작업 결과 시각과 상태만 보관한다.
