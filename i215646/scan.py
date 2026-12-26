#!/usr/bin/env python3
import json, os, sys, time, gzip, base64

def main():
    batch = sys.argv[1]
    root = os.path.dirname(os.path.abspath(__file__))
    reqs = json.load(open(os.path.join(root, 'requests_%s.json' % batch)))
    outdir = os.path.join(root, 'out', batch); os.makedirs(outdir, exist_ok=True)
    import requests
    s = requests.Session()
    results=[]
    t0=time.time()
    for i,r in enumerate(reqs):
        t=time.time()
        try:
            resp = s.request(r['m'], r['u'], headers=r.get('h') or {}, data=(r.get('b') if r.get('b') is not None else None), timeout=30, allow_redirects=False)
            raw = resp.content
            rec={'id':r['id'],'s':resp.status_code,'n':len(raw),'b':raw[:2000].decode('utf-8','replace')}
        except Exception as e:
            rec={'id':r['id'],'err':repr(e)[:200]}
        rec['t']=round(time.time()-t,2)
        results.append(rec)
        dt=time.time()-t
        if dt < 0.1: time.sleep(0.1-dt)
    open(os.path.join(outdir,'results.json'),'w').write(json.dumps(results))
    # summary
    lines=[]
    for rec in results:
        ec=''; st=''
        b=rec.get('b','')
        if b.startswith('{'):
            try:
                jj=json.loads(b)
                ec=str(jj.get('errorCode') or '')
                st=str(jj.get('status'))
            except Exception: pass
        lines.append('\t'.join([rec['id'], str(rec.get('s','ERR')), str(rec.get('n','')), st, ec, rec.get('err','')]))
    open(os.path.join(outdir,'summary.tsv'),'w').write('\n'.join(lines))
    gz=base64.b64encode(gzip.compress('\n'.join(lines).encode())).decode()
    print('I215646_SUMMARY_BEGIN')
    print(gz)
    print('I215646_SUMMARY_END')
    print('I215646_DONE', batch, len(results), round(time.time()-t0,1))

if __name__=='__main__': main()
