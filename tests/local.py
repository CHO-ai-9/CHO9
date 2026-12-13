import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler
from urllib.error import HTTPError
import json

client=build_opener(ProxyHandler({}))
url='http://127.0.0.1:8765/'
with tempfile.TemporaryDirectory() as tmp:
    for name in ['index.html','prompt-system.html','dev']:
        (Path(tmp)/name).symlink_to(Path(name).resolve())
    proc=subprocess.Popen([sys.executable,'dev/server.py'],cwd=tmp,env={'PATH':os.environ['PATH']})
    try:
        for _ in range(40):
            if proc.poll() is not None:
                raise RuntimeError('서버 시작 실패')
            try:
                assert b'/lookup' in client.open(url,timeout=2).read()
                break
            except OSError:
                time.sleep(.1)
        else:
            raise RuntimeError('서버 연결 실패')
        for path,status in [('lookup',200),('api?kind=options',403),('supabase/001_platform_schema.sql',404),
                            ('api?kind=law',400),('api?kind=news&q=%EC%98%81%EB%8F%84%EA%B5%AC',400),('api?kind=role',400)]:
            time.sleep(.55)
            try:
                res=client.open(Request(url+path,headers={} if status==403 else {'X-Local':'1'}))
                assert res.status==status
            except HTTPError as e:
                assert e.code==status
                if status==400:
                    assert '설정' in json.load(e)['error']
        print('로컬 HTTP PASS')
    finally:
        proc.terminate()
        proc.wait()
