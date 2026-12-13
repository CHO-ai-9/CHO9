"""외부 스케줄러용 단발 진입점. 등록·반복 실행은 하지 않는다."""
import os
import time
from services import Service, keywords, Failure


def run(service):
    for key in keywords():
        service.get('news',key)
        time.sleep(1)


if __name__=='__main__':
    if os.getenv('ENABLE_DEV_JOB')!='yes':
        raise SystemExit('예약 작업 비활성')
    try:
        run(Service())
    except Failure as error:
        raise SystemExit(str(error))
