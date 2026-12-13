# 개발과 배포 전 점검

저장소 루트에서 Python 3.11 이상과 Node.js 20 이상을 사용한다.

1. node build.mjs 실행 후 dist의 HTML 2개, JS 2개, CSS 2개, PNG 2개를 확인한다. 기존 dist에 미승인 파일이 있으면 빌드가 중단된다. 별도의 깨끗한 작업 폴더에서 재시도한다.
2. 정적본 검사는 python -m http.server 8000 --bind 127.0.0.1 --directory dist 로 실행한다. /index.html 및 /prompt-system.html을 검사한다. 기존 README의 루트 배포 안내는 이 브랜치에서 대체된다.
3. 개발 조회 도구는 .env.example의 변수명을 참고해 프로세스 환경에 값을 공급하고 python dev/server.py로 실행한다. .env 파일을 자동 로드하지 않는다. http://127.0.0.1:8765/lookup 에서 확인한다. 인증이 없으면 설정 오류가 정상이다. 이 서버에는 자동 배포 설정이 없다.
4. tests 실행은 TEST_REPORT.md 참고. 테스트 실행 시 운영 환경변수를 사용하지 않는다.
5. 실제 배포 SHA와 프로젝트 루트, Vercel 빌드 명령 및 출력 경로가 일치하는지 확인한다. 개발 브랜치의 vercel.json은 node build.mjs와 dist를 지정한다. Git 연동 자동 배포가 있으면 푸시 전 트리거를 검토한다. 운영본에 별도 모드·서버 함수가 있으면 이 시범판 전체를 교체 배포하지 않는다.
6. 별도 스테이징과 복원 검증을 거쳐 사용자 승인 후에만 병합·운영 반영한다.
