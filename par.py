import dk,sys,time,datetime as dt
from concurrent.futures import ThreadPoolExecutor
sym=sys.argv[1];y0=int(sys.argv[2]);y1=int(sys.argv[3]);W=int(sys.argv[4])
now=dt.datetime.now(dt.UTC).replace(tzinfo=None)
jobs=[(y,m) for y in range(y0,y1+1) for m in range(12) if dt.datetime(y,m+1,1)<=now]
def go(j):
    y,m=j;d=dk.fetch(sym,y,m,tries=10);time.sleep(0.5);return (j,d is not None)
t0=time.time();ok=0
with ThreadPoolExecutor(W) as ex:
    for j,r in ex.map(go,jobs):
        ok+=r
        if not r:print("MISS",j,flush=True)
        if j[1]==11:print(sym,j[0],"ok",ok,"/",len(jobs),int(time.time()-t0),"s",flush=True)
print("FIN",sym,ok,len(jobs),flush=True)
