import json,os,sys,urllib.request,threading
from concurrent.futures import ThreadPoolExecutor
key=os.environ['GOOGLE_MAPS_KEY']; places=json.load(open(sys.argv[1])); path=sys.argv[2]
out=json.load(open(path)) if os.path.exists(path) else {}; lock=threading.Lock()
def go(p):
    body=json.dumps({'textQuery':p['name'],'locationBias':{'circle':{'center':{'latitude':40.73,'longitude':-73.99},'radius':50000}},'pageSize':1}).encode()
    req=urllib.request.Request('https://places.googleapis.com/v1/places:searchText',data=body,headers={'Content-Type':'application/json','X-Goog-Api-Key':key,'X-Goog-FieldMask':'places.location,places.formattedAddress,places.displayName'})
    try: r=json.load(urllib.request.urlopen(req,timeout=30)).get('places',[])
    except Exception as e: print('ERR',e,flush=True); return
    v={'lat':r[0]['location']['latitude'],'lng':r[0]['location']['longitude'],'address':r[0].get('formattedAddress',''),'matched':r[0]['displayName']['text']} if r else {}
    with lock:
        out[p['url']]=v
        if len(out)%50==0: json.dump(out,open(path,'w')); print(len(out),flush=True)
with ThreadPoolExecutor(1) as ex: list(ex.map(go,[p for p in places if p['url'] not in out]))
json.dump(out,open(path,'w')); print('done',len(out),sum(1 for v in out.values() if v),flush=True)
