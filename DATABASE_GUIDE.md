# 개발 DB와 역할 설계

운영 적용 금지. 신규 격리 Supabase 프로젝트에서만 001_platform_schema.sql → 002_platform_access.sql 순으로 한 번씩 검토 실행한다. 기존 운영 환경은 우선 스키마·정책·기존 grants·백업·버킷 상태를 별도로 대조한다. 버킷이 비공개가 아니면 002는 중단한다. 테스트 자료는 tests/db.mjs의 임시 메모리에서만 생성한다.

## 재사용 및 권한
문서·발언·조례는 platform_documents의 유형과 날짜를 사용한다. 감사·예산은 platform_followups, 파일은 platform_attachments와 yd-documents, 관리자는 platform_admins를 재사용한다. 002는 platform_roles, platform_favorites, platform_runs를 추가한다. 개별 기사와 법령 전문 저장 테이블은 만들지 않았다.

|구분|현재 SQL 허용 범위|향후 승인 대상|
|---|---|---|
|익명|공개 자료 및 제한된 첨부 메타데이터|공개 파일 제공 방식|
|의원 member|인증 사용자 기본 권한과 본인 역할·즐겨찾기|개인 업무 홈과 배정된 후속조치 열람|
|실무자 staff|의원과 동일한 기본 권한|담당 범위별 초안·분류·파일·회신 관리|
|기존 관리자|자료 관리·후속관리·비공개 파일·작업 기록 조회|별도 관리 UI와 변경 이력|

일반 인증 사용자의 본인 즐겨찾기도 허용한다. 공개 쿼리에서 select * 대신 002가 허용하는 열을 명시한다. created_by, storage_path, file_name은 관리자 클라이언트에서도 직접 조회할 수 없다. 운영 서버 경유 접근 설계가 필요하다. 역할 부여 SQL은 포함하지 않았다. 화면의 모드 선택은 권한 증명이 될 수 없다.

로컬 Supabase CLI가 별도로 실행되는 경우 LOCAL_ANON_KEY와 LOCAL_USER_JWT에 개발용 값만 제공한다. /api?kind=role에 X-Local 헤더 값 1로 요청하면 로컬 54321의 사용자 RLS를 거친다. 운영 키와 관리자 키는 사용하지 않는다. 기존 브라우저 즐겨찾기는 자동 이관하지 않는다. 백업과 복구는 ROLLBACK_GUIDE.md 참고.
