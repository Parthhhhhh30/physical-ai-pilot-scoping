#!/usr/bin/env python3
import argparse, collections, concurrent.futures, csv, hashlib, http.server, json, math, os, random, shutil, statistics, subprocess, sys, threading, time, urllib.parse, webbrowser, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
WORK=ROOT/'study_data'
REV='5d4fa67c0543d7f87cacffed638e1d2f25498427'
BASE=f'https://huggingface.co/datasets/lerobot/aloha_static_vinh_cup/resolve/{REV}'
CAMS=('cam_high','cam_left_wrist','cam_right_wrist')
STATUSES={'visible','uncertain','not_observed'}

def cmd(*args):
    return subprocess.run([str(x) for x in args],check=True,capture_output=True,text=True).stdout
def digest(p):
    with p.open('rb') as f:
        h=hashlib.sha256()
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def atomic_json(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(obj,indent=2)+'\n')
    tmp.replace(p)
def fetch(rel,p):
    if not p.exists():
        p.parent.mkdir(parents=True,exist_ok=True)
        tmp=p.with_suffix(p.suffix+'.partial')
        cmd('curl','--fail','--location','--silent','--show-error','--retry','1','--connect-timeout','15','--max-time','120',BASE+'/'+rel,'-o',tmp)
        if not tmp.stat().st_size: raise ValueError('empty download')
        tmp.replace(p)
    return {'source_path':rel,'sha256':digest(p),'bytes':p.stat().st_size}
def probe(p,frames):
    info=json.loads(cmd('ffprobe','-v','error','-select_streams','v:0','-count_frames','-show_entries','stream=nb_read_frames,avg_frame_rate,width,height:format=duration','-of','json',p))
    s=info['streams'][0]; rate=s['avg_frame_rate'].split('/')
    if int(s['nb_read_frames'])!=frames or abs(int(rate[0])/int(rate[1])-50)>0.01 or abs(float(info['format']['duration'])-frames/50)>0.05:
        raise ValueError(f'frame/rate/duration mismatch {p}: {info}')
    cmd('ffmpeg','-v','error','-xerror','-i',p,'-f','null','-')
    return {'frames':frames,'fps':50,'duration':frames/50,'width':s['width'],'height':s['height'],'bytes':p.stat().st_size,'sha256':digest(p)}
def schedule(rows):
    if len(rows)!=101 or len({r['episode_index'] for r in rows})!=101 or collections.Counter(r['length'] for r in rows)!={400:50,500:51}:raise ValueError('unexpected dataset manifest')
    rng=random.Random(20261220); cal=[]; first=[]; second=[]
    for length in (400,500):
        pool=sorted(r['episode_index'] for r in rows if r['length']==length)
        picked=rng.sample(pool,7)
        for i,ep in enumerate(picked):
            if i==0:
                for mode in ('A','B'):cal.append({'episode':ep,'mode':mode,'frames':length,'calibration':True})
            else:
                mode='A' if i<=3 else 'B'
                first.append({'episode':ep,'mode':mode,'frames':length,'calibration':False})
                second.append({'episode':ep,'mode':'B' if mode=='A' else 'A','frames':length,'calibration':False})
    rng.shuffle(first);rng.shuffle(second)
    if first[-1]['episode']==second[0]['episode']: second.append(second.pop(0))
    out=cal+first+second
    for i,t in enumerate(out):t['id']=f'T{i+1:02}'
    return out
def source_hashes(manifest):
    files=manifest['metadata']+[f for ep in manifest['episodes'] for f in ep['files'] if 'source_path' in f]
    return {f['source_path']:f['sha256'] for f in files}
def check_source_hashes(manifest,expected):
    if manifest['revision']!=expected['revision'] or source_hashes(manifest)!=expected['sha256']:
        raise ValueError('pinned source hashes differ from verified release; stop and inspect')
def prepare():
    for tool in ('curl','ffmpeg','ffprobe'):
        if not shutil.which(tool):raise RuntimeError(f'Missing {tool}; install FFmpeg from your trusted package manager, then rerun.')
    WORK.mkdir(exist_ok=True)
    m=fetch('meta/episodes.jsonl',WORK/'episodes.jsonl');meta=fetch('meta/info.json',WORK/'info.json')
    rows=[json.loads(x) for x in (WORK/'episodes.jsonl').read_text().splitlines()]
    trials=schedule(rows)
    p=WORK/'schedule.json'
    if p.exists() and json.loads(p.read_text())!=trials:raise ValueError('schedule mismatch; do not overwrite study')
    atomic_json(p,trials)
    def episode(ep,frames):
        files=[]; originals=[]
        for cam in CAMS:
            dest=WORK/'raw'/f'{ep:06}_{cam}.mp4'
            f=fetch(f'videos/chunk-000/observation.images.{cam}/episode_{ep:06}.mp4',dest)
            f.update(probe(dest,frames));files.append(f);originals.append(dest)
        for mode in ('A','B'):
            dest=WORK/'media'/f'{ep:06}_{mode}.mp4';dest.parent.mkdir(exist_ok=True)
            if not dest.exists():
                tmp=dest.with_name(dest.stem+'.partial.mp4')
                args=['ffmpeg','-v','error','-xerror','-y','-i',originals[0]]
                if mode=='A':
                    args+=['-vf','scale=480:360,pad=1440:360:0:0:black']
                else:
                    args+=['-i',originals[1],'-i',originals[2],'-filter_complex','[0:v]scale=480:360[a];[1:v]scale=480:360[b];[2:v]scale=480:360[c];[a][b][c]hstack=inputs=3']
                args+=['-an','-c:v','libx264','-preset','veryfast','-crf','24','-pix_fmt','yuv420p','-movflags','+faststart','-threads','2',tmp]
                cmd(*args);probe(tmp,frames);tmp.replace(dest)
            f=probe(dest,frames);f['derived']=dest.name;files.append(f)
        print(f'Validated episode {ep:03}',flush=True)
        return {'episode':ep,'files':files}
    eps=sorted({(t['episode'],t['frames']) for t in trials})
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda pair:episode(*pair),eps))
    manifest={'revision':REV,'metadata':[m,meta],'episodes':results}
    expected=ROOT/'expected_source_hashes.json'
    if expected.exists():check_source_hashes(manifest,json.loads(expected.read_text()))
    atomic_json(WORK/'manifest.json',manifest)
    print(f'PREP PASS: {len(eps)} episodes, {len(trials)} scheduled trials',flush=True)
    return trials
def validate(t,r):
    if r.get('id')!=t['id'] or r.get('status') not in STATUSES:raise ValueError('invalid trial ID or status')
    if r['status']=='visible':
        ts=r.get('timestamp')
        if not isinstance(ts,(int,float)) or isinstance(ts,bool) or not math.isfinite(ts) or not 0<=ts<=t['frames']/50:raise ValueError('invalid timestamp')
    elif r.get('timestamp') is not None:raise ValueError('nonvisible timestamp must be absent')
    secs=r.get('elapsed_seconds')
    if not isinstance(secs,(int,float)) or not math.isfinite(secs) or secs<=0:raise ValueError('invalid elapsed')
    if r.get('completed_playback') is not True:raise ValueError('complete playback required')
    watch=r.get('watched_seconds')
    if not isinstance(watch,(int,float)) or not math.isfinite(watch) or watch<t['frames']/50*0.95 or watch>t['frames']/50+0.1:raise ValueError('insufficient or invalid playback coverage')
def analyse(trials,records,out):
    if len(records)!=len(trials):raise ValueError('incomplete study; no report generated')
    for t,r in zip(trials,records):validate(t,r)
    a={};b={};out.mkdir(parents=True,exist_ok=True)
    fields=['id','episode','mode','calibration','frames','status','timestamp','elapsed_seconds','completed_playback','watched_seconds']
    with (out/'trial_results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for t,r in zip(trials,records):
            row={k:({**t,**r}).get(k) for k in fields};w.writerow(row)
            if not t['calibration']:(a if t['mode']=='A' else b)[t['episode']]=row
    if set(a)!=set(b) or len(a)!=12:raise ValueError('invalid paired sample')
    ids=sorted(a);diffs=[b[i]['elapsed_seconds']-a[i]['elapsed_seconds'] for i in ids]
    count=lambda d,s:sum(x['status']==s for x in d.values())
    mean=lambda d:statistics.mean(x['elapsed_seconds'] for x in d.values())
    both=[abs(a[i]['timestamp']-b[i]['timestamp']) for i in ids if a[i]['status']==b[i]['status']=='visible']
    changed=sum(a[i]['status']!=b[i]['status'] for i in ids)
    resolved=sum(a[i]['status']!='visible' and b[i]['status']=='visible' for i in ids)
    reverse=sum(a[i]['status']=='visible' and b[i]['status']!='visible' for i in ids)
    escalated=[i for i in ids if a[i]['status']!='visible']
    selective_seconds=sum(a[i]['elapsed_seconds'] for i in ids)+sum(b[i]['elapsed_seconds'] for i in escalated)
    selective_visible=count(a,'visible')+resolved
    a_first={t['episode'] for t in trials[4:16] if t['mode']=='A'}
    subgroup=lambda ids_:statistics.median([b[i]['elapsed_seconds']-a[i]['elapsed_seconds'] for i in ids_])
    if not a_first or len(a_first)!=6:raise ValueError('counterbalance invalid')
    if resolved>reverse: rec='Test selective additional-camera review on undecidable overhead-only episodes in a customer-supervised pilot; do not roll it out on this result alone.'
    elif resolved==reverse:rec='No observed net visibility advantage. Start with the simplest review configuration and test a more diverse sample before expanding scope.'
    else:rec='Additional cameras did not improve net observed visibility in this sample; investigate view selection and reviewer effects before scaling.'
    lines=['# Physical AI pilot-scoping result','',f'Pinned data: {REV}. One novice reviewer; 12 matched held-out episodes, four calibration trials excluded. A = overhead; B = overhead + two wrist cameras.','',
        '| Observed measure | A | B |','|---|---:|---:|']
    for status in ('visible','uncertain','not_observed'):lines.append(f'| {status} | {count(a,status)}/12 | {count(b,status)}/12 |')
    lines += [f'| Mean elapsed seconds / trial | {mean(a):.2f} | {mean(b):.2f} |',f'| Illustrative reviewer time for 100 comparable trials (hours) | {100*mean(a)/3600:.2f} | {100*mean(b)/3600:.2f} |','',
        f'Median paired time difference B−A: {statistics.median(diffs):.2f} s. A-first subgroup: {subgroup(a_first):.2f} s; B-first subgroup: {subgroup(set(ids)-a_first):.2f} s. Status changed on {changed}/12; nonvisible→visible {resolved}/12; visible→nonvisible {reverse}/12. Timestamp differences when both marked visible: median {statistics.median(both):.2f} s across {len(both)} pairs.' if both else f'Median paired time difference B−A: {statistics.median(diffs):.2f} s. Status changed on {changed}/12; nonvisible→visible {resolved}/12; visible→nonvisible {reverse}/12. No jointly visible timestamp pairs.','',
        '## Illustrative decision model (not a measured third workflow)',f'Overhead first, then a full additional-camera pass only for nonvisible episodes: {len(escalated)}/12 escalations, {selective_visible}/12 reported visible, {100*selective_seconds/12/3600:.2f} reviewer hours per 100 comparable trials. This is a scenario using separate measured passes; an actual sequential workflow may differ. It assumes an overhead-visible label is not revisited, which could leave errors undetected. A customer must set acceptable uncertainty and verify labels independently.','','## Decision',rec,'','## Proposed customer pilot gate','Agree action definition and sample diversity with the customer; validate camera availability and data access; define gold references with domain reviewers; agree tolerance, sample size, acceptable uncertainty and review time before scaling. Estimate workload from measured customer sample, not this lab sample.','',
        '## Limitations','Visibility is reviewer-reported, not ground-truth accuracy. One reviewer, short laboratory research demonstrations, repeated exposures and learning/order effects; no representative fleet failures. Timing includes initial media load, viewing and local interaction and excludes onboarding, data transfer, expert QA and rework. Scaling is simple arithmetic, not a quote, Encord price or forecast. No model performance or Encord integration tested.']
    (out/'decision_brief.md').write_text('\n'.join(lines)+'\n')
def export_bundle():
    results=WORK/'results'
    files=[WORK/'schedule.json',WORK/'manifest.json',WORK/'observations.json',results/'trial_results.csv',results/'decision_brief.md']
    dest=results/'evidence_bundle.zip'
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
        for p in files:z.write(p,p.name)
    with zipfile.ZipFile(dest) as z:
        if z.testzip() is not None or set(z.namelist())!={p.name for p in files}:raise ValueError('evidence ZIP integrity failure')
    print(f'Evidence bundle: {dest}',flush=True)

def serve(trials):
    p=WORK/'observations.json';records=json.loads(p.read_text()) if p.exists() else []
    if len(records)>len(trials):raise ValueError('invalid checkpoint')
    for t,r in zip(trials,records):validate(t,r)
    if len(records)==len(trials):analyse(trials,records,WORK/'results');export_bundle();print('Already complete. See study_data/results');return
    start=None
    lock=threading.Lock()
    class Handler(http.server.BaseHTTPRequestHandler):
        def reply(self,obj,status=200):
            data=json.dumps(obj).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
        def do_GET(self):
            path=urllib.parse.urlparse(self.path).path
            if path=='/':
                data=(ROOT/'study.html').read_bytes();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
            elif path=='/state':
                self.reply({'done':len(records),'total':len(trials),'complete':len(records)==len(trials)})
            elif path.startswith('/media/') and len(records)<len(trials):
                t=trials[len(records)]
                if path!='/media/'+t['id']+'.mp4':self.send_error(404);return
                file=WORK/'media'/f"{t['episode']:06}_{t['mode']}.mp4"
                if not file.is_file():self.send_error(404,'Prepared media missing; rerun preparation');return
                size=file.stat().st_size; lo=0;hi=size-1;partial=False
                header=self.headers.get('Range')
                if header:
                    try:
                        beg,end=header.removeprefix('bytes=').split('-');lo=int(beg);hi=min(int(end),hi) if end else hi
                        if lo<0 or lo>hi:raise ValueError()
                        partial=True
                    except Exception:self.send_error(416);return
                self.send_response(206 if partial else 200);self.send_header('Content-Type','video/mp4');self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(hi-lo+1))
                if partial:self.send_header('Content-Range',f'bytes {lo}-{hi}/{size}')
                self.end_headers()
                try:
                    with file.open('rb') as f:
                        f.seek(lo);remaining=hi-lo+1
                        while remaining:
                            chunk=f.read(min(65536,remaining))
                            if not chunk:break
                            self.wfile.write(chunk);remaining-=len(chunk)
                except (BrokenPipeError,ConnectionResetError):pass
            else:self.send_error(404)
        def do_POST(self):
            with lock:self.handle_post()
        def handle_post(self):
            nonlocal start
            try:
                if self.headers.get('Origin') not in (f'http://127.0.0.1:{self.server.server_port}',None):raise ValueError('invalid origin')
                if len(records)>=len(trials):raise ValueError('study complete')
                t=trials[len(records)]
                if self.path=='/start':
                    start=time.monotonic();self.reply({'id':t['id'],'calibration':t['calibration'],'mode':t['mode'],'duration':t['frames']/50,'media':'/media/'+t['id']+'.mp4'})
                elif self.path=='/submit':
                    if start is None:raise ValueError('not started')
                    n=int(self.headers.get('Content-Length','0'))
                    if n<=0 or n>4096:raise ValueError('invalid request length')
                    x=json.loads(self.rfile.read(n));r={k:x.get(k) for k in ('id','status','timestamp','completed_playback','watched_seconds')}
                    r['elapsed_seconds']=round(time.monotonic()-start,3);validate(t,r)
                    new=records+[r];atomic_json(p,new);records.append(r);start=None
                    if len(records)==len(trials):
                        analyse(trials,records,WORK/'results');export_bundle()
                    self.reply({'done':len(records),'complete':len(records)==len(trials)})
                else:self.send_error(404)
            except Exception as e:self.reply({'error':str(e)},400)
        def log_message(self,*args):pass
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);url=f'http://127.0.0.1:{server.server_port}'
    print(f'Human evidence session: {url}\nOpening browser. Complete all tasks; resume safely by rerunning if interrupted.',flush=True)
    webbrowser.open(url)
    server.timeout=1
    try:
        while len(records)<len(trials):server.handle_request()
        time.sleep(1);print('COMPLETE. Verified observed data and generated study_data/results/decision_brief.md',flush=True)
    finally:server.server_close()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--prepare-only',action='store_true');parser.add_argument('--analyse-only',action='store_true');args=parser.parse_args()
    if args.analyse_only:
        analyse(json.loads((WORK/'schedule.json').read_text()),json.loads((WORK/'observations.json').read_text()),WORK/'results');export_bundle();return
    trials=prepare()
    if not args.prepare_only:serve(trials)
if __name__=='__main__':main()
