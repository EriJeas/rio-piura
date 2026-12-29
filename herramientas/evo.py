"""Agrega a evolucion.json los máximos diarios del PECHP y de Senamhi. Uso: python3 -I evo.py (con latest.json en la carpeta)"""
import json,csv,io,sys,urllib.request
from datetime import datetime,timedelta
def baja(u): return urllib.request.urlopen(u,timeout=30).read().decode('utf-8-sig')
B='https://raw.githubusercontent.com/LuisEduardoValverdeRamos/observatorio-rio-piura/main/data/pechp/'
E=json.loads(baja('https://raw.githubusercontent.com/EriJeas/rio-piura/main/evolucion.json')); D=E['dias']; antes=json.dumps(D,sort_keys=True)
L=json.load(open('latest.json')); hoy=datetime.fromisoformat(L['generated_at_local'][:10]+'T07:00')
P=L.get('pechp') or {}; N={'Puente Sánchez Cerro':'sc','Puente Ñácara':'na','Tambogrande':'ta'}
def pon(d,k,a,m):
    if a is not None: D.setdefault(d,{})[k]=[a,m if m is not None else a]
for r in P.get('rows',[]):
    for n,k in N.items():
        if r['label'].startswith(n): pon(P['date'],k,r['at_07h'],r['max_24h'])
for i in range(1,8):
    d=(hoy-timedelta(days=i)).date().isoformat()
    if 'sc' in D.get(d,{}): continue
    try: T=baja(B+d+'.csv')
    except Exception: continue
    for r in csv.DictReader(io.StringIO(T)):
        k={'PTE. SÁNCHEZ CERRO':'sc','PTE. ÑACARA':'na','TAMBOGRANDE':'ta'}.get((r['ESTACION'] or '').strip().upper())
        if k and r['CAUDAL07H']: pon(d,k,float(r['CAUDAL07H']),float(r['MAXIMO24H'] or r['CAUDAL07H']))
for c,k in (('210503','eg'),('47E0415A','nas'),('47E0522C','tas')):
    G={x[0][:16]:x[1] for s in L['stations'] if s['code']==c for x in (s['series_72h'] or []) if x[1] is not None}
    for i in range(3):
        t=hoy-timedelta(days=i); d=t.date().isoformat()
        if k in D.get(d,{}): continue
        v=[G[q] for q in ((t-timedelta(hours=h)).isoformat(timespec='minutes') for h in range(24)) if q in G]
        a=G.get(t.isoformat(timespec='minutes'))
        if len(v)>17 and len(set(v))>6 and a is not None: D.setdefault(d,{})[k]=[round(a),round(max(v))]
json.dump({'dias':dict(sorted(D.items())[-60:])},open('evolucion.json','w'),separators=(',',':'))
print('EVOLUCION',len(D),'dias, ultimo',max(D),D[max(D)],'CAMBIO' if json.dumps(D,sort_keys=True)!=antes else 'igual')
