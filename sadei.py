"""Consulta tablas PxWeb de SADEI para Tapia (33070) y Asturias (33000). Uso: python3 sadei.py 08__02__04/08020404 [n_periodos]"""
import sys,re,html,subprocess,tempfile,os,urllib.parse
def curl(u,jar,data=None):
    a=["curl","-sSL","-m","60","-b",jar,"-c",jar]
    if data is not None:
        f=tempfile.NamedTemporaryFile("w",delete=False);f.write(urllib.parse.urlencode(data));f.close();a+=["--data-binary","@"+f.name]
    return subprocess.run(a+[u],capture_output=True,text=True,errors="replace").stdout
def run(t,n=2):
    u=f"https://www.sadei.es/sadei/pxweb/es/01/{t}.px";jar=tempfile.mktemp()
    s=curl(u,jar);d=[(html.unescape(a),html.unescape(b)) for a,b in re.findall(r'<input type="hidden" name="([^"]*)"[^>]*?value="([^"]*)"',s)]
    print("##",t,re.sub(r"\s+"," ",re.search(r"<title>(.*?)</title>",s,re.S)[1]))
    for m in re.finditer(r'<select size="[^>]*?name="([^"]*ValuesListBox)".*?</select>',s,re.S):
        o=[(html.unescape(a),html.unescape(b).strip()) for a,b in re.findall(r'<option[^>]*value="([^"]*)"[^>]*>(.*?)</option>',m[0],re.S)]
        ter=[x for x in o if re.match(r"33000|33070",x[1])]
        per=[x for x in o if re.match(r"(19|20)\d\d",x[1])]
        pick=ter or (sorted(per,key=lambda x:x[1])[-n:] if per else o)
        d+=[(m[1],a) for a,_ in pick]
    b=re.search(r'<input type="submit" name="([^"]*ButtonViewTable)"[^>]*?value="([^"]*)"',s)
    if not b: print("sin botón",re.findall(r'<input type="submit" name="([^"]*)"',s)[-4:]);return
    d.append((b[1],html.unescape(b[2])));r=curl(u,jar,d)
    T=re.findall(r"<table.*?</table>",r,re.S)
    for x in T:
        if "33070" in x or "Tapia" in x:
            for tr in re.findall(r"<tr.*?</tr>",x,re.S): print(" | ".join(re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>","",c))).strip() for c in re.findall(r"<t[hd].*?</t[hd]>",tr,re.S)))
            break
    else: print("sin tabla",len(r),re.sub(r"\s+"," ",re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>"," ",r,flags=re.S))[:600])
if __name__=="__main__": run(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 2)
