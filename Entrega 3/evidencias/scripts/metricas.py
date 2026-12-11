"""Cálculo de métricas de la prueba de usabilidad FiveBuys (Unidad 3).
Datos tal como se registraron en las hojas de la sesión del 09/12/2026."""
import math, statistics as st, csv, json
tiempos = {'P1': 46, 'P2': 62, 'P3': 58}           # segundos
exito   = {'P1': 1, 'P2': 1, 'P3': 1}               # 1 = éxito sin ayuda
seq     = {'P1': 7, 'P2': 6, 'P3': 5}               # 1-7
# SUS: respuestas registradas por símbolo (X, O, u); no se registró qué símbolo usó cada persona.
sus = {'A (X)': [5,5,5,5,5,5,5,5,5,5],
       'B (O)': [4,5,4,5,5,5,4,5,5,5],
       'C (u)': [4,4,None,4,4,5,5,4,4,5]}           # ítem 3 sin respuesta
def sus_score(r):
    if None in r: return None
    return 2.5*sum((v-1) if i%2==0 else (5-v) for i,v in enumerate(r))
n=len(exito); x=sum(exito.values()); z=1.96
pa=(x+z*z/2)/(n+z*z); se=math.sqrt(pa*(1-pa)/(n+z*z))
t=list(tiempos.values()); m=st.mean(t); sd=st.stdev(t); tcrit=4.303
lnm=st.mean(math.log(v) for v in t); lnsd=st.stdev(math.log(v) for v in t)
res={'tasa_exito':x/n,'ic95_wald_ajustado':[max(0,pa-z*se),min(1,pa+z*se)],
 'tiempo_media_s':m,'tiempo_de_s':sd,'tiempo_ic95_s':[m-tcrit*sd/math.sqrt(n),m+tcrit*sd/math.sqrt(n)],
 'tiempo_media_geometrica_s':math.exp(lnm),'tiempo_min_max':[min(t),max(t)],
 'seq_media':st.mean(seq.values()),'seq_de':st.stdev(seq.values()),
 'sus':{k:sus_score(v) for k,v in sus.items()}}
val=[v for v in res['sus'].values() if v is not None]; res['sus_media_completos']=st.mean(val)
# Ítems negativos (pares): media de respuestas
res['sus_media_items_pares']=st.mean(v for r in sus.values() for i,v in enumerate(r) if i%2==1 and v is not None)
res['sus_media_items_impares']=st.mean(v for r in sus.values() for i,v in enumerate(r) if i%2==0 and v is not None)
print(json.dumps(res,ensure_ascii=False,indent=1))
json.dump(res,open('metricas.json','w'),ensure_ascii=False,indent=1)
with open('prueba_usuarios.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['participante','edad','perfil','exito','tiempo_s','equipo','seq'])
    for p,e in zip(['P1','P2','P3'],[34,37,44]):
        w.writerow([p,e,'administrativo/a',exito[p],tiempos[p],'PC Gamer SP Labs Hunter Elite ($1.249.990)',seq[p]])
with open('sus_respuestas.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['cuestionario']+[f'item{i}' for i in range(1,11)]+['puntaje_sus'])
    for k,r in sus.items(): w.writerow([k]+['' if v is None else v for v in r]+[res['sus'][k] if res['sus'][k] is not None else 'incompleto'])
