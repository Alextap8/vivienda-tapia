"""Contrasta data.json con la web propia de Maisons de Rêve (maisonsdereve.es, CRM Inmovilla).
Uso: python3 -I maisons.py   Solo lee e imprime: viviendas de Tapia que no están en data.json (POSIBLE ALTA),
diferencias de precio y viviendas con maisons_id que ya no aparecen. No escribe nada.
Terrenos, naves, locales, garajes y trasteros se ignoran: el informe es solo de vivienda."""
import json,subprocess,time,os
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),"data.json")
VIV={"Casa","Piso","Planta baja","Apartamento","Ático","Atico","Dúplex","Duplex","Chalet","Villa","Adosado","Estudio","Casa de campo","Bungalow","Finca rústica"}
def pag(p):
    for n in range(6):
        s=subprocess.run(["curl","-sSL","-m","60","-A","Mozilla/5.0",f"https://www.maisonsdereve.es/venta.php?idio=1&pag={p}"],capture_output=True,text=True,errors="replace").stdout
        i=s.find("listados.paginacion = ")
        d=json.JSONDecoder().raw_decode(s[i+22:])[0] if i>=0 else None
        if d: return d  # la web devuelve a veces el listado vacío: se reintenta
        time.sleep(6)
    return None
A={};p=1;tot=None
while True:
    d=pag(p)
    if not d: raise SystemExit(f"Maisons de Rêve no ha respondido en la página {p}; no se concluye nada.")
    tot=d["0"]["total"]
    for k,v in d.items():
        if k!="0": A[str(v["cod_ofer"])]=v
    if len(A)>=tot or len(d)<2 or p>60: break
    p+=1; time.sleep(3)
T={k:v for k,v in A.items() if v.get("ciudad")=="Tapia de Casariego"}
D=json.load(open(P)); ids={str(v["maisons_id"]):v for v in D["viviendas"] if v.get("maisons_id")}
otros={}
for k,v in T.items():
    if k in ids:
        w=ids[k]; pr=round(v.get("precioinmo") or 0)
        if pr and pr!=w["precio"]: print("PRECIO DISTINTO",w["id"],w["nombre"],w["precio"],"-> web de la agencia:",pr)
    elif v.get("nbtipo") in VIV: print("POSIBLE ALTA",k,v.get("ref"),v.get("nbtipo"),round(v.get("precioinmo") or 0),"€ |",v.get("m_cons"),"m² | parcela",v.get("m_parcela"),"| hab",v.get("total_hab"),"baños",v.get("banyos"),"|",v.get("zona"),"| precio anterior",v.get("outlet"),"| https://www.maisonsdereve.es/"+str(v.get("urlfichaauto") or ""))
    else: otros[v.get("nbtipo")]=otros.get(v.get("nbtipo"),0)+1
for k,w in ids.items():
    if k not in T: print("YA NO ESTÁ EN LA WEB DE LA AGENCIA",w["id"],w["nombre"])
print("Maisons de Rêve:",len(A),"de",tot,"inmuebles leídos;",len(T),"en Tapia;",len(ids),"ya en el informe; no vivienda:",otros)
