import io
import unittest
from unittest.mock import patch
from urllib.error import URLError, HTTPError
import monitoring as m

class RetryTests(unittest.TestCase):
    def setUp(self):
        env=patch.dict(m.os.environ,{'GITHUB_ACTIONS':'false'})
        env.start();self.addCleanup(env.stop)

    def test_hosted_runner_uses_verified_native_transport(self):
        with patch.dict(m.os.environ,{'GITHUB_ACTIONS':'true'}),patch.object(m.shutil,'which',return_value='/usr/bin/curl'),patch.object(m,'request_curl',return_value=[{'price':7}]) as native,patch.object(m,'urlopen') as old:
            self.assertEqual(m.request('https://data.moa.gov.tw/example'),[{'price':7}])
            native.assert_called_once();old.assert_not_called()

    def test_transient_timeout_then_recovery(self):
        with patch.object(m,'urlopen',side_effect=[URLError('timed out'),io.BytesIO(b'[{"price":5}]')]) as get,patch.object(m.time,'sleep') as sleep:
            self.assertEqual(m.request('https://data.moa.gov.tw/example'),[{'price':5}])
            self.assertEqual(get.call_count,2)
            sleep.assert_called_once_with(2)

    def test_exhausted_and_permanent_errors(self):
        with patch.object(m,'urlopen',side_effect=URLError('timed out')) as get,patch.object(m.time,'sleep'):
            with self.assertRaises(URLError):m.request('https://data.moa.gov.tw/example')
            self.assertEqual(get.call_count,3)
        with patch.object(m,'urlopen',side_effect=HTTPError('https://data.moa.gov.tw/example',403,'Forbidden',{},None)) as get,patch.object(m.time,'sleep') as sleep:
            with self.assertRaises(HTTPError):m.request('https://data.moa.gov.tw/example')
            self.assertEqual(get.call_count,1);sleep.assert_not_called()

if __name__=='__main__':unittest.main()
