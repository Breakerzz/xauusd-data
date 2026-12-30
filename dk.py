import subprocess,struct,lzma,os,sys,time,datetime as dt
import pandas as pd
def fetch(sym,y,m0,tf="hour_1",side="BID",tries=6):
    f=f"raw/{sym}_{y}_{m0:02d}_{tf}.bin"
    if os.path.exists(f):return open(f,"rb").read()
    os.makedirs("raw",exist_ok=True)
    url=f"https://datafeed.dukascopy.com/datafeed/{sym}/{y}/{m0:02d}/{side}_candles_{tf}.bi5"
    for i in range(tries):
        p=subprocess.run(["curl","-s","-m","40","-A","Mozilla/5.0","-H","Referer: https://www.dukascopy.com/","-w","%{http_code}",url,"-o","tmp.bi5"],capture_output=True,text=True)
        code=p.stdout.strip()
        if code=="200":
            b=open("tmp.bi5","rb").read()
            data=lzma.decompress(b) if b else b""
            open(f,"wb").write(data);return data
        if code=="404":open(f,"wb").write(b"");return b""
        time.sleep(3*(i+1))
    return None
def parse(data,y,m0,div):
    rows=[];base=dt.datetime(y,m0+1,1)
    for k in range(0,len(data),24):
        t,o,c,l,h,v=struct.unpack(">IIIIIf",data[k:k+24]);rows.append((base+dt.timedelta(seconds=t),o/div,h/div,l/div,c/div,v))
    return rows
if __name__=="__main__":
    sym,div,y0,y1=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
    rows=[];miss=[];now=dt.datetime.now(dt.UTC).replace(tzinfo=None)
    for y in range(y0,y1+1):
        for m0 in range(12):
            if dt.datetime(y,m0+1,1)>now:break
            d=fetch(sym,y,m0)
            if d is None:miss.append((y,m0));continue
            rows+=parse(d,y,m0,div);time.sleep(1.2)
        print(sym,y,len(rows),flush=True)
    for (y,m0) in list(miss):
        time.sleep(20);d=fetch(sym,y,m0,tries=8)
        if d is not None:rows+=parse(d,y,m0,div);miss.remove((y,m0))
    print("tidak terunduh:",miss)
    df=pd.DataFrame(rows,columns=["t","o","h","l","c","v"]).drop_duplicates("t").sort_values("t");df.to_csv(f"{sym}_H1.csv",index=False);print("done",len(df),df.t.iloc[0],df.t.iloc[-1])
