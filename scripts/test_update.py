import unittest
import json
from datetime import date
from unittest.mock import patch
from urllib.error import HTTPError
import update as u


class TestGarden(unittest.TestCase):
    def test_pagination_filters(self):
        def row(name, fork=False):
            return dict(name=name, fork=fork, private=False, owner=dict(login=u.USER),
                        html_url=f'https://github.com/{u.USER}/{name}')
        def get(url):
            if 'page=1&' in url:
                return json.dumps([row(str(i), True) for i in range(99)]+[row(u.USER)])
            if 'page=2&' in url:
                return json.dumps([row('sample'), row('empty')])
            if url.endswith('/empty/languages'):
                return '{}'
            self.assertTrue(url.endswith('/sample/languages'))
            return '{"CSS":5}'
        self.assertEqual(u.repositories(get), {'sample':{'CSS':5},'empty':{}})

    def test_rounding(self):
        for n in range(1,11):
            result=u.shares({'r':{str(i):i+1 for i in range(n)}})
            self.assertEqual(sum(x[1] for x in result),1000)
            self.assertLessEqual(len(result),5)
        self.assertEqual(u.shares({'a':{'A':1,'B':1,'C':1}})[0][1],334)
        with self.assertRaises(ValueError):
            u.shares({'empty':{}})

    def test_calendar(self):
        raw='<h2>2 contributions</h2><td data-date="2024-01-01" id="contribution-day-component-1" data-level="3"></td><tool-tip for="contribution-day-component-1">2 contributions</tool-tip>'
        days=u.history(lambda _:raw,date(2024,1,1))[2024]
        self.assertEqual(days,{'2024-01-01':[3,2]})
        with self.assertRaises(ValueError):
            u.history(lambda _:raw,date(2024,1,2))
        with self.assertRaises(ValueError):
            u.history(lambda _:raw.replace('2 contributions</h2>','3 contributions</h2>'),date(2024,1,1))
        svg,label=u.calendar(2024,days,date(2024,1,1),True,{'p':'red','g':'green'},{3:'<circle/>'})
        self.assertIn('translate(44 67)',svg)
        self.assertNotIn('<rect',svg)
        self.assertEqual(label,'2024 · 2 contributions')

    def test_failed_refresh(self):
        def snapshot():
            return {p:p.read_bytes() for p in u.ROOT.rglob('*') if p.is_file()
                    and p.suffix in ['.md','.svg','.js'] and '.git' not in p.parts}
        before=snapshot()
        def unavailable(url):
            raise HTTPError(url,503,'Unavailable',{},None)
        with patch.object(u,'repositories',return_value={p:{} for p in json.loads((u.ROOT/'projects.json').read_text())}):
            with self.assertRaises(HTTPError):
                u.update(unavailable,date(2024,1,1))
        self.assertEqual(before,snapshot())
