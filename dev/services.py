"""로컬 개발 전용. 요청 URL, 본문, 인증값은 기록하지 않는다."""
import html
import json
import os
import re
import sqlite3
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.parse import urlencode, urlsplit, quote
from urllib.request import build_opener, HTTPRedirectHandler, Request


class Failure(Exception):
    pass


def setting(key):
    value = os.getenv(key, '').strip()
    if not value:
        raise Failure('인증 또는 관할 설정 필요')
    return value


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request(url, params, headers):
    req = Request(url + '?' + urlencode(params), headers=headers)
    for attempt in range(2):
        try:
            with build_opener(NoRedirect).open(req, timeout=6) as res:
                raw = res.read(4_000_001)
                if len(raw) > 4_000_000:
                    raise Failure('응답 용량 초과')
                return raw.decode('utf-8-sig')
        except HTTPError as e:
            if e.code == 429:
                raise Failure('호출 제한')
            if e.code in (401, 403):
                raise Failure('인증 실패')
            if e.code < 500:
                raise Failure('요청 오류')
        except (OSError, TimeoutError):
            pass
        if not attempt:
            time.sleep(.4)
    raise Failure('외부 연결 실패 또는 시간 초과')


def parse(raw):
    if not raw.lstrip().startswith('<'):
        return json.loads(raw)
    if re.search(r'<!DOCTYPE|<!ENTITY', raw, re.I):
        raise Failure('지원하지 않는 문서')
    def convert(node):
        if not len(node):
            return node.text or ''
        obj = {}
        for child in node:
            name = child.tag
            value = convert(child)
            if name in obj:
                if not isinstance(obj[name], list):
                    obj[name] = [obj[name]]
                obj[name].append(value)
            else:
                obj[name] = value
        return obj
    return convert(ET.fromstring(raw))


def walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def ordin(q, page, ident=''):
    if ident and not re.fullmatch('[0-9]{1,20}', ident):
        raise Failure('자치법규 ID 확인 필요')
    params = dict(OC=setting('LAW_OC'), target='ordin', type='JSON')
    if ident:
        params.update(ID=ident)
    else:
        params.update(query=q or '*', nw=1, knd='30001', org=setting('LAW_ORG'),
                      sborg=setting('LAW_SBORG'), page=page, display=20)
    endpoint = 'lawService' if ident else 'lawSearch'
    data = parse(request('https://www.law.go.kr/DRF/'+endpoint+'.do', params, {}))
    nodes = list(walk(data))
    total = next((str(n['totalCnt']) for n in nodes if 'totalCnt' in n), None)
    rows = []
    for n in nodes:
        if '자치법규명' not in n:
            continue
        title = n['자치법규명']
        code = str(n.get('자치법규ID',''))
        if not re.fullmatch('[0-9]+',code) or (ident and code != ident):
            raise Failure('자치법규 식별 정보 불일치')
        if '영도구' not in str(n.get('지자체기관명','')) and '영도구' not in title:
            raise Failure('관할 확인 필요')
        rows.append(dict(title=title, id=code, published=n.get('공포일자',''),
                         effective=n.get('시행일자',''),
                         status=n.get('제개정구분명') or n.get('제개정정보',''),
                         link='https://www.law.go.kr/자치법규/'+quote(title,safe='')))
    if ident and rows:
        rows[0]['body']='\n'.join(str(n['조내용']) for n in nodes if '조내용' in n)
        if not rows[0]['body']:
            raise Failure('조문 형식 확인 필요')
    if not rows and (ident or total != '0'):
        raise Failure('법령 응답 확인 필요')
    return dict(rows=rows, total=total)


def keywords():
    return list(dict.fromkeys(s.strip() for s in os.getenv('NEWS_KEYWORDS',
        '영도구,부산 영도구,영도구청,영도구의회,영도구의원,영도구 주요 정책 현안').split(',') if s.strip()))


def news(q, page):
    if q not in keywords():
        raise Failure('등록 키워드 선택 필요')
    data = parse(request('https://openapi.naver.com/v1/search/news.json',
        dict(query=q, sort='date', display=20, start=1+20*(page-1)),
        {'X-Naver-Client-Id':setting('NAVER_CLIENT_ID'),
         'X-Naver-Client-Secret':setting('NAVER_CLIENT_SECRET')}))
    if not isinstance(data.get('items'),list) or 'total' not in data:
        raise Failure('뉴스 응답 확인 필요')
    rows=[]
    for item in data['items']:
        url=item.get('originallink') or item['link']
        parts=urlsplit(url)
        if parts.scheme not in ('http','https') or not parts.hostname or parts.username:
            raise Failure('뉴스 링크 확인 필요')
        rows.append(dict(title=html.unescape(re.sub('</?b>', '', item['title'])),
                         source=parts.hostname, link=url, published=item['pubDate']))
    return dict(rows=rows,total=data['total'])


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


class Service:
    # 단일 스레드 개발 서버에서만 사용
    def __init__(self, path='runs.sqlite'):
        self.db=sqlite3.connect(path)
        self.db.execute('create table if not exists runs(at text, outcome text)')
        self.cache={}
        self.after=0

    def get(self, kind, q='', page=1, ident=''):
        if kind not in ('law','news') or not 1<=page<=50 or len(q)>100:
            raise Failure('입력 범위 확인 필요')
        key=(q,page,ident)
        now=time.monotonic()
        if kind=='law' and key in self.cache and self.cache[key][0]>now:
            return self.cache[key][1]
        if now<self.after:
            raise Failure('호출 제한')
        self.after=now+.5
        outcome='failed'
        try:
            result=ordin(q,page,ident) if kind=='law' else news(q,page)
            result['at']=stamp()
            if kind=='law':
                if len(self.cache)>=16:
                    self.cache.pop(next(iter(self.cache)))
                self.cache[key]=(now+300,result)
            outcome='ok'
            return result
        except Failure as e:
            if str(e)=='호출 제한':
                outcome='limited'
                self.after=now+60
            raise
        except Exception:
            raise Failure('응답 형식 확인 필요') from None
        finally:
            if kind=='news':
                with self.db:
                    self.db.execute('insert into runs values(?,?)',(stamp(),outcome))
