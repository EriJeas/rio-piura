"""Junta en datos.json lo que la página necesita del dato del Senamhi. Uso: python3 -I filtra.py latest.json datos.json"""
import json,sys,urllib.request
B='https://raw.githubusercontent.com/LuisEduardoValverdeRamos/observatorio-rio-piura/main/data/'
d=json.load(open(sys.argv[1]))
k=('generated_at_local','stale_after_minutes','pechp','rain_now','rain_hourly_districts','rain_warning_areas')
o={x:d.get(x) for x in k}
o['stations']=[s for s in d['stations'] if s['river_id']=='piura' or s['code']=='47E0B1DE']
o['weather_warnings']=[w for w in d['weather_warnings'] if 'PRECIP' in w['title'].upper() or 'LLUV' in w['title'].upper()]
o['hydro_warnings']=[w for w in d['hydro_warnings'] if 'PIURA' in w['title'].upper()]
# quebradas que pueden activarse: solo el nivel más alto de cada distrito
q=d.get('ravine_warnings') or {}; z={}
for x in q.get('zones') or []:
    c=(x.get('province'),x.get('district')); z[c]=max(z.get(c,0),x.get('level') or 0)
o['ravine_warnings']={'date':q.get('date'),'zones':[{'province':a,'district':b,'level':n} for (a,b),n in sorted(z.items(),key=str)]}
m={}
for w in o['weather_warnings']:
    a=(w.get('maps') or [{}])[0].get('viewparams','').split('_')[-1] or o['generated_at_local'][:4]
    for i in range(1,6):
        try: j=json.load(urllib.request.urlopen(f"{B}avisos/lluvia/{a}_{w['number']}_{i}.json",timeout=20))
        except Exception: continue
        m[j['date']]={u:max(v['level'],m.get(j['date'],{}).get(u,0)) for u,v in j['districts'].items()}
o['aviso_mapa']=m
json.dump(o,open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
e=[s for s in o['stations'] if s['code']=='210503'][0]
print('GENERADO',o['generated_at_local'])
print('RIO',e['value'],e['time_local'],e['status'],(e['trend'] or {}).get('label'),'cambio 3h',(e['trend'] or {}).get('delta_3h'),'edad_min',e['age_minutes'])
for c,n in (('47E0415A','NACARA'),('47E0522C','TAMBOGRANDE')):
    s=[s for s in o['stations'] if s['code']==c][0]; v=[x for x in (s['series_72h'] or []) if x[1] is not None][-24:]
    print(n,'(Senamhi) ahora',v[-1] if v else 'sin dato','pico de 24 h',max(v,key=lambda x:x[1]) if v else '-')
print('PECHP',(o['pechp'] or {}).get('date'),[(r['label'],r['at_07h'],r['max_24h']) for r in (o['pechp'] or {}).get('rows',[])[:3]])
print('LLUVIA>=80',[(r['name'],r['sum_24h_mm']) for r in o['rain_now'] if (r['sum_24h_mm'] or 0)>=80],'MIRAFLORES',[r['sum_24h_mm'] for r in o['rain_now'] if r['code']=='105112'])
print('AVISOS_LLUVIA',[(w['number'],w['level'],w['end']) for w in o['weather_warnings']],'mapas',list(m))
