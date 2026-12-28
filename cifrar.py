"""Cifra data.json para la versión pública protegida con contraseña (GitHub Pages).
Uso: CLAVE_INFORME='la contraseña' python3 -I cifrar.py [data.json] [data.enc]
AES-256-GCM con clave derivada por PBKDF2-SHA256; index.html lo descifra en el navegador.
La contraseña no se guarda en ningún archivo: se pasa solo por la variable de entorno."""
import os,sys,json,base64,hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
d=os.path.dirname(os.path.abspath(__file__))
src=sys.argv[1] if len(sys.argv)>1 else os.path.join(d,"data.json")
dst=sys.argv[2] if len(sys.argv)>2 else os.path.join(d,"data.enc")
clave=os.environ.get("CLAVE_INFORME","")
if not clave: raise SystemExit("Falta la variable CLAVE_INFORME; no se cifra nada.")
datos=json.dumps(json.load(open(src,encoding="utf-8")),ensure_ascii=False,separators=(",",":")).encode()
ITER=600000; salt=os.urandom(16); iv=os.urandom(12)
k=hashlib.pbkdf2_hmac("sha256",clave.encode(),salt,ITER,32)
b=lambda x:base64.b64encode(x).decode()
json.dump({"v":1,"kdf":"PBKDF2-SHA256","iter":ITER,"salt":b(salt),"iv":b(iv),"ct":b(AESGCM(k).encrypt(iv,datos,None))},open(dst,"w"))
print("Cifrado:",dst,os.path.getsize(dst),"bytes")
