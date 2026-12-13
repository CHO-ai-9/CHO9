# 개발 브랜치 변경 이력

기준 cb6bca9 → 진단 f51a520 → dev/platform-stabilization

|커밋|변경 파일|영향|
|---|---|---|
|ccb362f|index.html|검색 상태, 검색 색인 및 즐겨찾기 배지|
|902b66a|index.html, prompt-system.html, vercel.json, 신규 build.mjs, .gitignore, .env.example|출력 경로 dist, 정적 자산 분리, 안내와 키보드 초점|
|18f5540|신규 supabase/002_platform_access.sql, tests/db.mjs|개발 DB 열 권한·RLS·즐겨찾기·작업 이력|
|2f4fb22|신규 dev/services.py|외부 요청 처리와 데이터 변환|
|7114ea2|신규 dev/server.py, dev/lookup.html, dev/job.py 및 .env.example|개발용 웹 조회, 역할 확인과 단발 작업|
|3782190|index.html|모바일 목록, 날짜 출력, 전역 검색|
|a65d73d|신규 tests/browser.py, local.py, services_test.py, package.json, package-lock.json (모두 tests 아래)|회귀 테스트와 DB 테스트 의존성|
|문서 커밋|신규 SYSTEM_ANALYSIS.md, DIAGNOSIS_RESULT.md, CHANGELOG.md, SECURITY_REVIEW.md, DATABASE_GUIDE.md, API_INTEGRATION_GUIDE.md, TEST_REPORT.md, DEPLOYMENT_GUIDE.md, ROLLBACK_GUIDE.md, DEVELOPMENT_ROADMAP.md|설계·검증·운영 및 복구 가이드|

기존 001 SQL, 이전 진단과 시범판 기록은 보존했다. 이력 확인은 git log --oneline f51a520..HEAD로 수행한다.
