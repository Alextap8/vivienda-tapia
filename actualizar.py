"""Actualización diaria con Fotocasa. Uso: python3 -I actualizar.py  (escribe data.json e imprime los cambios)
Las altas se imprimen pero NO se añaden solas: hay que comprobar que no dupliquen una vivienda ya listada."""
import json,re,subprocess,datetime,zoneinfo
P="/mnt/project-files/informe-tapia/data.json"
U="https://www.fotocasa.es/es/comprar/viviendas/tapia-de-casariego/todas-las-zonas/l"
IGNORAR={"186992619"} # finca de Mallorca mal ubicada por el anunciante
hoy=datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Madrid")).date().isoformat()
s=subprocess.run(["curl","-sSL","-m","60",U],capture_output=True,text=True,errors="replace").stdout
if '"realEstates":[{' not in s: raise SystemExit("Fotocasa no ha respondido con el listado; no se cambia nada.")
i=s.index('"realEstates":[{')+14
L=[r for r in json.JSONDecoder().raw_decode(s[i:])[0]]
tot=int(re.search(r'"counters":\{"realEstates":(\d+)',s)[1]); completo=len(L)>=tot
L={str(r["id"]):r for r in L if str(r["id"]) not in IGNORAR}
D=json.load(open(P)); vistos=set()
def feat(r): return {f["key"]:(f["value"][0] if isinstance(f["value"],list) and f["value"] else f["value"]) for f in r["features"]}
# una vivienda retirada que vuelve a anunciarse sale de "retiradas" y se registra como Alta
for v in list(D.get("retiradas",[])):
    k=v.get("fotocasa_id")
    if k in L and L[k]["rawPrice"]:
        D["retiradas"].remove(v); v.pop("retirada",None); p=L[k]["rawPrice"]; a=v["precio"]
        if p!=a: v["precio_inicial"]=v.get("precio_inicial") or a
        v["precio"]=p; v["enlace"]="https://www.fotocasa.es"+str((L[k].get("detail") or {}).get("es-ES") or (L[k].get("detail") or {}).get("es") or "") if not v.get("enlace") else v["enlace"]
        if "Fotocasa" not in v["fuentes"]: v["fuentes"]="Fotocasa, "+v["fuentes"]
        D["viviendas"].append(v); D["cambios"].append(dict(fecha=hoy,tipo="Alta",nombre=v["nombre"],antes=None,ahora=p)); print("VUELVE A ANUNCIARSE (Alta)",v["nombre"],a,"->",p)
for v in list(D["viviendas"]):
    k=v.get("fotocasa_id")
    if not k:
        k=next((k for k,r in L.items() if k not in vistos and not any(w.get("fotocasa_id")==k for w in D["viviendas"]) and "Fotocasa" in v["fuentes"] and r["rawPrice"]==v["precio"] and feat(r).get("surface")==v["m2"]),None)
        if k: v["fotocasa_id"]=k
    if k in L:
        vistos.add(k); p=L[k]["rawPrice"]; v["comprobado"]=hoy
        if p and p!=v["precio"]:
            D["cambios"].append(dict(fecha=hoy,tipo="Baja" if p<v["precio"] else "Subida",nombre=v["nombre"],antes=v["precio"],ahora=p)); print("PRECIO",v["nombre"],v["precio"],"->",p)
            v["precio_inicial"]=v["precio_inicial"] or v["precio"]; v["precio"]=p
    elif completo and "Fotocasa" in v["fuentes"]:
        otras=[f for f in v["fuentes"].split(", ") if f!="Fotocasa"]
        if otras: v["fuentes"]=", ".join(otras); print("YA NO EN FOTOCASA, sigue por",v["fuentes"],":",v["nombre"])
        else:
            D["viviendas"].remove(v); D.setdefault("retiradas",[]).append({**v,"retirada":hoy}); D["cambios"].append(dict(fecha=hoy,tipo="Retirada",nombre=v["nombre"],antes=v["precio"],ahora=None)); print("RETIRADA",v["nombre"])
for k,r in L.items():
    if k not in vistos: print("POSIBLE ALTA",k,r["rawPrice"],feat(r),r["clientAlias"],"https://www.fotocasa.es"+str((r.get("detail") or {}).get("es-ES") or (r.get("detail") or {}).get("es") or ""),r["description"][:500])
for p in D["portales"]:
    if p["nombre"]=="Fotocasa": p["fecha"]=hoy
D["actualizado"]=hoy
json.dump(D,open(P,"w"),ensure_ascii=False,indent=0); print("Fotocasa:",len(L),"anuncios; listado completo:",completo,"; viviendas en el informe:",len(D["viviendas"]))
