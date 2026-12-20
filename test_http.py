"""Synthetic HTTP transport/checkpoint test. All observations are fixtures, not study evidence."""
import json, pathlib, tempfile, threading, time, unittest, urllib.request, urllib.error, zipfile
from unittest.mock import patch
import run
class HTTPTests(unittest.TestCase):
 def test_complete_workflow(self):
  with tempfile.TemporaryDirectory() as temp:
   path=pathlib.Path(temp)
   trials=run.schedule([{'episode_index':i,'length':400 if i<50 else 500} for i in range(101)])
   run.atomic_json(path/'schedule.json',trials);run.atomic_json(path/'manifest.json',{'synthetic_fixture':True})
   (path/'media').mkdir();first=trials[0]
   (path/'media'/f"{first['episode']:06}_{first['mode']}.mp4").write_bytes(bytes(range(100)))
   ready=threading.Event();urls=[]
   def opener(url):urls.append(url);ready.set()
   with patch.object(run,'WORK',path), patch.object(run.webbrowser,'open',opener), patch('builtins.print'):
    worker=threading.Thread(target=run.serve,args=(trials,),daemon=True);worker.start()
    self.assertTrue(ready.wait(4))
    def call(route,payload=None,headers=None):
     req=urllib.request.Request(urls[0]+route,data=None if payload is None else json.dumps(payload).encode(),headers={'Content-Type':'application/json',**(headers or {})})
     with urllib.request.urlopen(req,timeout=5) as r:return r.status,r.read()
    for item in trials:
     x=json.loads(call('/start',{})[1]);self.assertEqual(x['id'],item['id']);time.sleep(.01)
     payload={'id':x['id'],'status':'uncertain','timestamp':None,'completed_playback':True,'watched_seconds':x['duration']}
     if item==first:
      status,contents=call(x['media'],headers={'Range':'bytes=10-19'});self.assertEqual((status,contents),(206,bytes(range(10,20))))
      with self.assertRaises(urllib.error.HTTPError):call('/submit',{**payload,'watched_seconds':0})
     self.assertEqual(json.loads(call('/submit',payload)[1])['done'],int(x['id'][1:]))
    worker.join(4);self.assertFalse(worker.is_alive())
    with zipfile.ZipFile(path/'results/evidence_bundle.zip') as z:
     self.assertIsNone(z.testzip());self.assertEqual(set(z.namelist()),{'schedule.json','manifest.json','observations.json','trial_results.csv','decision_brief.md'})
