"""Local FastAPI collector for Janitza UMG 96RM-E. Read-only Modbus FC03."""
import asyncio, csv, io, json, math, sqlite3, struct
import sys
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pymodbus.client import AsyncModbusTcpClient

ROOT=Path(sys.executable).resolve().parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parent
RESOURCE_ROOT=Path(getattr(sys,'_MEIPASS',ROOT))
DB_PATH=ROOT/'data'/'ems.sqlite3'; DEVICES_PATH=ROOT/'data'/'devices.json'; ACTIVE_CSV=ROOT/'data'/'devices_active.csv'; SETTINGS_PATH=ROOT/'data'/'settings.json'
DEFAULT_DEVICES=[
 # Safe placeholders only; site-specific meter addresses belong in local CSV/data files.
 {'id':1,'name':'Schiene 11','ip':'192.168.1.101','port':502,'unit_id':1,'pos_x':20,'pos_y':30,'enabled':True},
 {'id':2,'name':'Schiene 12','ip':'192.168.1.102','port':502,'unit_id':1,'pos_x':45,'pos_y':30,'enabled':True},
 {'id':3,'name':'Schiene 13','ip':'192.168.1.103','port':502,'unit_id':1,'pos_x':70,'pos_y':30,'enabled':True},
 {'id':4,'name':'Schiene 14','ip':'192.168.1.104','port':502,'unit_id':1,'pos_x':20,'pos_y':70,'enabled':True},
 {'id':5,'name':'Schiene 15','ip':'192.168.1.105','port':502,'unit_id':1,'pos_x':45,'pos_y':70,'enabled':True},
 {'id':6,'name':'Schiene 16','ip':'192.168.1.106','port':502,'unit_id':1,'pos_x':70,'pos_y':70,'enabled':True},
 {'id':7,'name':'Schiene 18','ip':'192.168.1.108','port':502,'unit_id':1,'pos_x':85,'pos_y':50,'enabled':True},]
DB_PATH.parent.mkdir(exist_ok=True)
def connect_db():
 c=sqlite3.connect(DB_PATH,check_same_thread=False); c.row_factory=sqlite3.Row; return c
with connect_db() as c:
 c.execute('CREATE TABLE IF NOT EXISTS peaks(id INTEGER PRIMARY KEY AUTOINCREMENT,ts TEXT NOT NULL,counter TEXT NOT NULL,ip TEXT NOT NULL,phase TEXT NOT NULL,amperage REAL NOT NULL,status TEXT NOT NULL)')
 c.execute('CREATE INDEX IF NOT EXISTS peaks_time ON peaks(ts)')
if DEVICES_PATH.exists(): devices=json.loads(DEVICES_PATH.read_text(encoding='utf-8'))
else:
 # Import the supplied plant CSV on first launch; the included example follows the requested schema.
 source=RESOURCE_ROOT/'devices_sample.csv'; devices=DEFAULT_DEVICES
 if source.exists():
  with source.open(encoding='utf-8-sig',newline='') as f: text=f.read()
  delimiter=';' if text.splitlines()[0].count(';')>text.splitlines()[0].count(',') else ','
  rows=list(csv.DictReader(io.StringIO(text),delimiter=delimiter))
  if rows and {'id','name','ip','port','unit_id','pos_x','pos_y'}<=set(rows[0]):
   devices=[{'id':int(r['id']),'name':r['name'],'ip':r['ip'],'port':int(r['port']),'unit_id':int(r['unit_id']),'pos_x':float(r['pos_x']),'pos_y':float(r['pos_y']),'enabled':True} for r in rows]
 DEVICES_PATH.write_text(json.dumps(devices,ensure_ascii=False,indent=2),encoding='utf-8')
def write_active_csv():
 with ACTIVE_CSV.open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f,delimiter=';'); w.writerow(['id','name','ip','port','unit_id','pos_x','pos_y'])
  for d in devices: w.writerow([d['id'],d['name'],d['ip'],d['port'],d['unit_id'],d['pos_x'],d['pos_y']])
if not ACTIVE_CSV.exists(): write_active_csv()
settings=json.loads(SETTINGS_PATH.read_text()) if SETTINGS_PATH.exists() else {'poll_interval':2.0}
settings['simulator']=False
SETTINGS_PATH.write_text(json.dumps(settings,indent=2),encoding='utf-8')
samples={}; last_phase={}; last_status={}; last_band={}; clients=set(); poll_task=None

def persist_devices(): DEVICES_PATH.write_text(json.dumps(devices,ensure_ascii=False,indent=2),encoding='utf-8')
def add_peak(d,phase,amps,status):
 with connect_db() as c: c.execute('INSERT INTO peaks(ts,counter,ip,phase,amperage,status) VALUES(?,?,?,?,?,?)',(datetime.now(timezone.utc).isoformat(timespec='seconds'),d['name'],d['ip'],phase,round(amps,2),status))
async def broadcast(payload):
 msg=json.dumps(payload,ensure_ascii=False)
 for ws in list(clients):
  try: await ws.send_text(msg)
  except Exception: clients.discard(ws)

async def real_read(d):
 client=AsyncModbusTcpClient(d['ip'],port=d['port'],timeout=1.6,retries=0)
 try:
  await client.connect()
  if not client.connected: raise ConnectionError('Verbindung abgelehnt')
  try: rr=await client.read_holding_registers(address=19012,count=6,device_id=d['unit_id'])
  except TypeError: rr=await client.read_holding_registers(address=19012,count=6,slave=d['unit_id'])
  if rr.isError(): raise OSError(f'Modbus Exception: {rr}')
  raw=struct.pack('>6H',*rr.registers)
  return [struct.unpack('>f',raw[i:i+4])[0] for i in (0,4,8)]
 finally: client.close()

async def poll_loop():
 while True:
  now=datetime.now(timezone.utc).isoformat(timespec='seconds')
  for d in devices:
   if not d.get('enabled',True): continue
   try:
    vals=await real_read(d)
    if not all(math.isfinite(v) and abs(v)<1e7 for v in vals): raise ValueError('Ungültiger Float32 Messwert')
    ix=max(range(3),key=lambda i:vals[i]); phase=f'L{ix+1}'; amps=vals[ix]
    item={'id':d['id'],'name':d['name'],'ip':d['ip'],'current':round(amps,2),'phases':dict(zip(('L1','L2','L3'),[round(x,2) for x in vals])),'phase':phase,'status':'online','ts':now,'pos_x':d['pos_x'],'pos_y':d['pos_y']}
    old=samples.get(d['id']); samples[d['id']]=item
    band='peak' if amps>=280 else 'warning' if amps>=250 else 'normal'
    # Log each new local maximum per counter as a peak event; phase changes are retained too.
    if old is None or old['current'] is None or amps>old['current']+8 or last_phase.get(d['id'])!=phase or last_band.get(d['id'])!=band:
     add_peak(d,phase,amps,band)
    last_phase[d['id']]=phase
    last_band[d['id']]=band
    last_status[d['id']]='online'
   except Exception as e:
    samples[d['id']]={'id':d['id'],'name':d['name'],'ip':d['ip'],'current':None,'phases':{},'phase':'—','status':'offline','error':str(e),'ts':now,'pos_x':d['pos_x'],'pos_y':d['pos_y']}
    if last_status.get(d['id'])!='offline': add_peak(d,'',0,'offline')
    last_status[d['id']]='offline'
  await broadcast({'type':'snapshot','timestamp':now,'simulator':False,'language':settings.get('language','de'),'poll_interval':settings.get('poll_interval',2),'plan_version':settings.get('plan_version',0),'plan_name':settings.get('plan'),'devices':list(samples.values())})
  await asyncio.sleep(max(.5,min(60,float(settings.get('poll_interval',2)))))

@asynccontextmanager
async def lifespan(app):
 global poll_task
 poll_task=asyncio.create_task(poll_loop()); yield; poll_task.cancel()
app=FastAPI(title='Spitzenlast EMS',version='1.0.0',lifespan=lifespan)

class SettingsUpdate(BaseModel): poll_interval:float|None=Field(default=None,ge=.5,le=60); language:str|None=None
class PinUpdate(BaseModel): pos_x:float=Field(ge=0,le=100); pos_y:float=Field(ge=0,le=100)

@app.get('/api/snapshot')
async def snapshot(): return {'timestamp':datetime.now(timezone.utc).isoformat(),'simulator':False,'language':settings.get('language','de'),'poll_interval':settings.get('poll_interval',2),'plan_version':settings.get('plan_version',0),'plan_name':settings.get('plan'),'devices':list(samples.values())}
@app.get('/api/devices')
async def get_devices(): return devices
@app.post('/api/settings')
async def set_settings(body:SettingsUpdate):
 if body.poll_interval is not None: settings['poll_interval']=body.poll_interval
 if body.language in ('de','en','es'): settings['language']=body.language
 SETTINGS_PATH.write_text(json.dumps(settings,indent=2)); return settings
@app.post('/api/devices/upload')
async def upload_devices(file:UploadFile=File(...)):
 global devices
 try:
  text=(await file.read()).decode('utf-8-sig'); first=next((line for line in text.splitlines() if line.strip()),''); delimiter=';' if first.count(';')>first.count(',') else ','; rows=list(csv.DictReader(io.StringIO(text),delimiter=delimiter))
  required={'id','name','ip','port','unit_id','pos_x','pos_y'}
  if not rows or not required<=set(rows[0]): raise ValueError('Es werden die Spalten id,name,ip,port,unit_id,pos_x,pos_y benötigt')
  result=[]
  for r in rows:
   result.append({'id':int(r['id']),'name':r['name'].strip(),'ip':r['ip'].strip(),'port':int(r['port']),'unit_id':int(r['unit_id']),'pos_x':float(r['pos_x']),'pos_y':float(r['pos_y']),'enabled':True})
  if any(not 0<=d['pos_x']<=100 or not 0<=d['pos_y']<=100 or not 1<=d['port']<=65535 or not 0<=d['unit_id']<=247 for d in result): raise ValueError('Coordenadas, puerto o unit_id fuera de rango')
  if len({d['id'] for d in result})!=len(result): raise ValueError('IDs duplicados')
  devices=result; persist_devices(); write_active_csv(); samples.clear(); return {'ok':True,'count':len(devices),'devices':devices}
 except Exception as e: raise HTTPException(400,str(e))
@app.patch('/api/devices/{device_id}/position')
async def move_pin(device_id:int,body:PinUpdate):
 d=next((x for x in devices if x['id']==device_id),None)
 if not d: raise HTTPException(404,'Contador no encontrado')
 d['pos_x']=body.pos_x; d['pos_y']=body.pos_y; persist_devices(); write_active_csv()
 if device_id in samples: samples[device_id]['pos_x']=body.pos_x; samples[device_id]['pos_y']=body.pos_y
 return {'ok':True}
@app.post('/api/plan')
async def upload_plan(file:UploadFile=File(...)):
 name=Path(file.filename or '').name
 if Path(name).suffix.lower() not in ('.png','.jpg','.jpeg','.svg'): raise HTTPException(400,'Formatos permitidos: PNG, JPG, SVG')
 folder=ROOT/'data'/'plan'; folder.mkdir(exist_ok=True); path=folder/name; path.write_bytes(await file.read())
 version=int(datetime.now(timezone.utc).timestamp()*1000)
 SETTINGS_PATH.write_text(json.dumps({**settings,'plan':name,'plan_version':version},indent=2)); settings['plan']=name; settings['plan_version']=version
 await broadcast({'type':'plan_updated','plan_version':version,'plan_name':name})
 return {'ok':True,'url':f'/api/plan/current?v={version}','plan_version':version,'plan_name':name}
@app.get('/api/plan/current')
async def get_plan():
 name=settings.get('plan'); path=ROOT/'data'/'plan'/name if name else None
 if not path or not path.exists(): raise HTTPException(404,'Plano no cargado')
 return FileResponse(path,headers={'Cache-Control':'no-store, no-cache, must-revalidate, max-age=0','Pragma':'no-cache','Expires':'0'})
@app.get('/api/events')
async def events(limit:int=500):
 with connect_db() as c: return [dict(r) for r in c.execute('SELECT * FROM peaks ORDER BY id DESC LIMIT ?', (max(1,min(limit,5000)),))]
@app.get('/api/events/export.csv')
async def events_csv(lang:str='de'):
 with connect_db() as c: rows=list(c.execute('SELECT ts,counter,ip,phase,amperage,status FROM peaks ORDER BY id'))
 headers={'de':['Zeitstempel','Zähler','IP','Kritische_Phase','Maximalstrom_A','Status'],'en':['Timestamp','Meter','IP','Critical_Phase','Maximum_Current_A','Status'],'es':['Fecha_hora','Contador','IP','Fase_crítica','Amperaje_máximo_A','Estado']}.get(lang,['Zeitstempel','Zähler','IP','Kritische_Phase','Maximalstrom_A','Status'])
 status_maps={'de':{'peak':'KRITISCH','warning':'WARNUNG','normal':'NORMAL','offline':'OFFLINE'},'en':{'peak':'CRITICAL','warning':'WARNING','normal':'NORMAL','offline':'OFFLINE'},'es':{'peak':'CRÍTICO','warning':'AVISO','normal':'NORMAL','offline':'OFFLINE'}}; sm=status_maps.get(lang,status_maps['de'])
 out=io.StringIO(); w=csv.writer(out); w.writerow(headers); w.writerows([(r['ts'],r['counter'],r['ip'],r['phase'],r['amperage'],sm.get(r['status'],r['status'])) for r in rows])
 return PlainTextResponse('\ufeff'+out.getvalue(),media_type='text/csv; charset=utf-8',headers={'Content-Disposition':'attachment; filename="spitzenlast-events.csv"'})
@app.get('/api/devices/export.csv')
async def devices_csv(): return FileResponse(ACTIVE_CSV,media_type='text/csv; charset=utf-8',filename='devices_active.csv')
@app.websocket('/ws')
async def websocket(ws:WebSocket):
 await ws.accept(); clients.add(ws)
 try:
  await ws.send_json({'type':'snapshot','timestamp':datetime.now(timezone.utc).isoformat(),'simulator':False,'language':settings.get('language','de'),'poll_interval':settings.get('poll_interval',2),'plan_version':settings.get('plan_version',0),'plan_name':settings.get('plan'),'devices':list(samples.values())})
  while True: await ws.receive_text()
 except WebSocketDisconnect: clients.discard(ws)

dist=RESOURCE_ROOT/'dist'
if dist.exists(): app.mount('/',StaticFiles(directory=dist,html=True),name='ui')
else:
 @app.get('/')
 async def frontend_not_built():
  raise HTTPException(503,'Frontend not built. Run npm run build, then restart the local server.')
