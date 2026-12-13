import os
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from io import BytesIO
import services as s
import job

@patch.dict(os.environ,dict(LAW_OC='test',LAW_ORG='test',LAW_SBORG='test',
                           NAVER_CLIENT_ID='test',NAVER_CLIENT_SECRET='test',
                           NEWS_KEYWORDS='영도구,영도구'))
class Test(unittest.TestCase):
    def setUp(self):
        self.api=s.Service(':memory:')
        self.addCleanup(self.api.db.close)

    @patch('services.request')
    def test_list(self,req):
        req.return_value='{"OrdinSearch":{"totalCnt":"1","law":{"자치법규ID":"1","자치법규명":"영도구 시험자료"}}}'
        for _ in range(2):
            self.assertEqual(self.api.get('law','한글',2)['rows'][0]['id'],'1')
        req.assert_called_once()
        self.assertEqual(req.call_args.args[1]['page'],2)
        self.assertEqual(req.call_args.args[1]['query'],'한글')

    @patch('services.request')
    def test_detail(self,req):
        req.return_value='<root><자치법규명>영도구 시험자료</자치법규명><자치법규ID>1</자치법규ID><조문><조내용>가</조내용></조문><조문><조내용>나</조내용></조문></root>'
        self.assertEqual(s.ordin('',1,'1')['rows'][0]['body'],'가\n나')
        with self.assertRaises(s.Failure):
            s.ordin('',1,'2')

    @patch('services.request')
    def test_empty(self,req):
        req.return_value='{"totalCnt":0}'
        self.assertEqual(s.ordin('',1)['rows'],[])
        req.return_value='{"error":"invalid"}'
        with self.assertRaises(s.Failure):
            s.ordin('',1)

    @patch('services.request')
    def test_job(self,req):
        req.return_value='{"total":1,"items":[{"title":"<b>영도구</b>","link":"https://example.org","pubDate":"today"}]}'
        job.run(self.api)
        req.assert_called_once()
        self.assertEqual(self.api.db.execute('select outcome from runs').fetchone(),('ok',))
        req.return_value='{}'
        with self.assertRaises(s.Failure):
            self.api.get('news','영도구')
        self.assertEqual(self.api.db.execute('select count(*) from runs').fetchone(),(2,))

    @patch('services.build_opener')
    def test_limit(self,op):
        op.return_value.open.side_effect=HTTPError('local',429,'limit',{},BytesIO())
        with self.assertRaisesRegex(s.Failure,'호출 제한'):
            self.api.get('news','영도구')
        self.assertEqual(self.api.db.execute('select outcome from runs').fetchone(),('limited',))
        self.assertEqual(op.return_value.open.call_count,1)

    @patch('services.build_opener')
    def test_timeout(self,op):
        op.return_value.open.side_effect=TimeoutError()
        with self.assertRaisesRegex(s.Failure,'시간 초과'):
            s.ordin('',1)
        self.assertEqual(op.return_value.open.call_count,2)

    def test_config(self):
        with patch.dict(os.environ,{},clear=True):
            with self.assertRaises(s.Failure):
                s.ordin('',1)
            with self.assertRaises(s.Failure):
                s.news('영도구',1)

if __name__=='__main__':
    unittest.main()
