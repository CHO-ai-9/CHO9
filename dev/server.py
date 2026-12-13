"""실행 위치는 저장소 루트. 127.0.0.1만 허용."""
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from services import Service, Failure, keywords, request, setting

HOST='127.0.0.1:8765'


def role():
    # 개발용 Supabase CLI 기본 주소만 허용. 사용자 JWT로 RLS 적용.
    rows=json.loads(request('http://127.0.0.1:54321/rest/v1/platform_roles',
                            {'select':'role_name'},
                            {'apikey':setting('LOCAL_ANON_KEY'),
                             'Authorization':'Bearer '+setting('LOCAL_USER_JWT')}))
    return {'role':rows[0]['role_name'] if len(rows)==1 else None}


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def reply(self, data, mime='application/json', status=200):
        if not isinstance(data,bytes):
            data=json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get('Host')!=HOST or self.headers.get('Sec-Fetch-Site')=='cross-site':
            return self.reply({},status=403)
        url=urlsplit(self.path)
        name=url.path[1:] or 'index.html'
        if name=='lookup':
            return self.reply(Path('dev/lookup.html').read_bytes(),'text/html; charset=utf-8')
        if name=='api':
            if self.headers.get('X-Local')!='1':
                return self.reply({},status=403)
            try:
                args={k:v[0] for k,v in parse_qs(url.query).items()}
                kind=args.get('kind')
                if kind=='role':
                    return self.reply(role())
                if kind=='options':
                    return self.reply({'keys':keywords()})
                result=self.server.service.get(kind,args.get('q',''),int(args.get('page',1)),args.get('id',''))
                return self.reply(result)
            except Failure as e:
                return self.reply({'error':str(e)},status=400)
            except Exception:
                return self.reply({'error':'개발 설정 또는 입력 확인 필요'},status=400)
        if name not in ('index.html','prompt-system.html'):
            return self.reply({},status=404)
        html=Path(name).read_text()
        html=html.replace('<button class="text-btn" id="aboutBtn">',
            '<a href="/lookup">개발용 조례·뉴스 조회</a><button class="text-btn" id="aboutBtn">')
        self.reply(html.encode(),'text/html; charset=utf-8')


if __name__=='__main__':
    server=HTTPServer(('127.0.0.1',8765),Handler)
    server.service=Service()
    server.serve_forever()
