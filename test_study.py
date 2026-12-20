import unittest, tempfile, pathlib, json, collections
import run
class Tests(unittest.TestCase):
 def setUp(self):
  self.rows=[{'episode_index':i,'length':400 if i<50 else 500} for i in range(101)]
  self.t=run.schedule(self.rows)
 def test_schedule(self):
  self.assertEqual(len(self.t),28)
  self.assertEqual(self.t,run.schedule(self.rows))
  self.assertEqual(sum(t['calibration'] for t in self.t),4)
  a=self.t[4:16];b=self.t[16:]
  self.assertEqual(collections.Counter(t['mode'] for t in a),{'A':6,'B':6})
  self.assertEqual({t['episode'] for t in a},{t['episode'] for t in b})
  self.assertTrue(all(t['mode']!=next(s['mode'] for s in b if s['episode']==t['episode']) for t in a))
  self.assertFalse({t['episode'] for t in self.t[:4]} & {t['episode'] for t in a})
 def test_bad_records(self):
  for r in ({'id':'wrong'},{'id':self.t[0]['id'],'status':'visible','timestamp':99,'elapsed_seconds':1,'completed_playback':True},{'id':self.t[0]['id'],'status':'uncertain','timestamp':1,'elapsed_seconds':1,'completed_playback':True}):
   with self.assertRaises(ValueError):run.validate(self.t[0],r)
 def test_source_hashes(self):
  manifest={'revision':run.REV,'metadata':[{'source_path':'m','sha256':'a'}],'episodes':[{'files':[{'source_path':'v','sha256':'b'},{'derived':'x','sha256':'c'}]}]}
  run.check_source_hashes(manifest,{'revision':run.REV,'sha256':{'m':'a','v':'b'}})
  with self.assertRaises(ValueError):run.check_source_hashes(manifest,{'revision':run.REV,'sha256':{'m':'a','v':'wrong'}})
 def test_incomplete(self):
  with tempfile.TemporaryDirectory() as p:
   with self.assertRaises(ValueError):run.analyse(self.t,[],pathlib.Path(p))
   self.assertFalse((pathlib.Path(p)/'decision_brief.md').exists())
 def test_analysis_synthetic_only(self):
  records=[{'id':t['id'],'status':'visible' if t['mode']=='B' else 'uncertain','timestamp':3 if t['mode']=='B' else None,'elapsed_seconds':10 if t['mode']=='A' else 12,'completed_playback':True,'watched_seconds':t['frames']/50} for t in self.t]
  with tempfile.TemporaryDirectory() as p:
   run.analyse(self.t,records,pathlib.Path(p))
   brief=(pathlib.Path(p)/'decision_brief.md').read_text()
   self.assertIn('nonvisible→visible 12/12',brief);self.assertIn('2.00 s',brief)
if __name__=='__main__':unittest.main()
