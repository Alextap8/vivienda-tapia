"""Guarda en data.json la foto del día para analizar la evolución del precio.
Uso: python3 -I historial.py   (después de actualizar data.json y antes de publicarlo)
Añade o sustituye en "historial" la entrada de la fecha "actualizado": número de viviendas, medianas de precio
y de €/m² por tipo y cuántas están rebajadas. Es idempotente: se puede ejecutar varias veces el mismo día."""
import json,os,statistics
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),"data.json")
D=json.load(open(P)); V=D["viviendas"]; hoy=D["actualizado"]
med=lambda a:round(statistics.median(a)) if a else None
def foto(t):
    A=[v for v in V if v["tipo"]==t]
    return len(A),med([v["precio"] for v in A]),med([v["precio"]/v["m2"] for v in A if v.get("m2") and not v.get("sin_em")])
np_,mp,ep=foto("Piso"); nc,mc,ec=foto("Casa")
e={"fecha":hoy,"n":len(V),"pisos":np_,"casas":nc,"med_piso":mp,"med_casa":mc,"em_piso":ep,"em_casa":ec,"rebajadas":sum(1 for v in V if (v.get("precio_inicial") or 0)>v["precio"])}
H=[h for h in D.get("historial",[]) if h.get("fecha")!=hoy]+[e]
D["historial"]=sorted(H,key=lambda h:h["fecha"])
json.dump(D,open(P,"w"),ensure_ascii=False,indent=0); print("Historial:",len(D["historial"]),"fechas; hoy:",e)
