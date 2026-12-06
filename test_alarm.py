import json
import unittest
from threading import Thread
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from alarm import Alarm, SimGPIO
from app import make_server

class TestAlarm(unittest.TestCase):
    def setUp(self): self.gpio=SimGPIO(); self.a=Alarm(self.gpio)
    def test_initial(self): self.assertEqual(self.gpio.outputs,(False,False,False))
    def test_disarmed_door(self): self.assertFalse(self.a.simulate(True)['alarm'])
    def test_arm_open(self):
        self.a.simulate(True)
        with self.assertRaises(ValueError): self.a.arm()
        self.assertFalse(self.a.snapshot()['armed'])
    def test_arm_closed(self):
        self.a.arm(); self.assertEqual(self.gpio.outputs,(True,False,False))
    def test_trigger(self):
        self.a.arm(); self.a.simulate(True); self.assertEqual(self.gpio.outputs,(True,True,True))
    def test_latch(self):
        self.a.arm(); self.a.simulate(True); self.a.simulate(False); self.assertTrue(self.a.snapshot()['alarm'])
    def test_reset_open(self):
        self.a.arm(); self.a.simulate(True)
        with self.assertRaises(ValueError): self.a.reset()
        self.assertTrue(self.a.snapshot()['alarm'])
    def test_reset_closed(self):
        self.a.arm(); self.a.simulate(True); self.a.simulate(False); self.a.reset(); self.assertEqual(self.gpio.outputs,(True,False,False))
    def test_disarm(self):
        self.a.arm(); self.a.simulate(True); self.a.disarm(); self.assertEqual(self.gpio.outputs,(False,False,False))

class TestHTTP(unittest.TestCase):
    def setUp(self):
        self.server=make_server(Alarm(SimGPIO()),port=0)
        self.thread=Thread(target=self.server.serve_forever,daemon=True); self.thread.start()
        self.url='http://127.0.0.1:'+str(self.server.server_port)
    def tearDown(self): self.server.shutdown(); self.server.server_close(); self.thread.join()
    def call(self,path,data=None,header=True):
        h={'Content-Type':'application/json'}
        if header: h['X-Demo-Request']='1'
        req=Request(self.url+path,data=None if data is None else json.dumps(data).encode(),headers=h)
        with urlopen(req,timeout=3) as r: return json.load(r)
    def test_page(self):
        with urlopen(self.url,timeout=3) as r: self.assertIn('Автомобильная сигнализация',r.read().decode())
    def test_workflow(self):
        self.assertFalse(self.call('/api/state')['armed']); self.assertTrue(self.call('/api/arm',{})['armed']); self.assertTrue(self.call('/api/sim/door',{'open':True})['alarm']); self.assertFalse(self.call('/api/disarm',{})['alarm'])
    def test_internet_success(self):
        with patch("app.urlopen") as mock:
            mock.return_value.__enter__.return_value.status=200
            self.assertTrue(self.call("/api/internet")["reachable"])
            mock.assert_called_once_with("https://example.com/",timeout=4)
    def test_internet_failure(self):
        with patch("app.urlopen",side_effect=OSError("offline")):
            with self.assertRaises(HTTPError) as e: self.call("/api/internet")
            self.assertEqual(e.exception.code,503)
    def test_bad_input(self):
        with self.assertRaises(HTTPError) as e: self.call('/api/sim/door',{'open':'true'})
        self.assertEqual(e.exception.code,400)
    def test_missing_header(self):
        with self.assertRaises(HTTPError) as e: self.call('/api/arm',{},False)
        self.assertEqual(e.exception.code,403)
    def test_get_no_mutation(self):
        with self.assertRaises(HTTPError) as e: self.call('/api/arm')
        self.assertEqual(e.exception.code,404)
        self.assertFalse(self.call('/api/state')['armed'])
if __name__=='__main__': unittest.main()
