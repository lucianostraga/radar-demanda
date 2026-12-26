#!/usr/bin/env python3
"""Conecta tu cuenta de Mercado Libre con el radar. Lo corrés vos, una sola vez:  python3 conectar.py
Pide el App ID y la clave secreta (no se ven al escribir), abre la autorización y guarda todo en
~/.config/radar-ml/credenciales.json, que solo puede leer tu usuario. No muestra la clave ni el token."""
import base64, fcntl, getpass, hashlib, json, os, secrets, sys, time, urllib.error, urllib.parse, urllib.request, webbrowser
CARPETA = os.environ.get("RADAR_ML_DIR", os.path.expanduser("~/.config/radar-ml"))
ARCHIVO = os.path.join(CARPETA, "credenciales.json")
API = os.environ.get("RADAR_ML_API", "https://api.mercadolibre.com")
AUTORIZAR = "https://auth.mercadolibre.com.ar/authorization"
REDIRECT = "https://localhost/"

def guardar(d):
    os.makedirs(CARPETA, mode=0o700, exist_ok=True)
    tmp = ARCHIVO + ".tmp"
    with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f: json.dump(d, f)
    os.replace(tmp, ARCHIVO)

def pedir_token(datos):
    req = urllib.request.Request(API + "/oauth/token", data=urllib.parse.urlencode(datos).encode(),
        headers={"Accept": "application/json", "Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        try: m = json.loads(e.read().decode())
        except ValueError: m = {}
        sys.exit(f"Mercado Libre rechazó el pedido ({e.code}): {m.get('error', '')} {m.get('message', '')}")

def sumar(cred, t):
    cred.update(access_token=t["access_token"], vence=time.time() + t.get("expires_in", 21600), user_id=t.get("user_id"))
    if t.get("refresh_token"): cred["refresh_token"] = t["refresh_token"]
    guardar(cred)

def token():
    """Devuelve un token vigente. El de renovación sirve una sola vez, por eso se renueva con un candado."""
    if not os.path.exists(ARCHIVO): sys.exit("Todavía no hay conexión. Corré primero: python3 conectar.py")
    with open(os.path.join(CARPETA, "candado"), "w") as c:
        fcntl.flock(c, fcntl.LOCK_EX)
        cred = json.load(open(ARCHIVO))
        if cred["vence"] - time.time() < 300:
            if not cred.get("refresh_token"): sys.exit("El acceso venció y la app no permite renovarlo. Corré de nuevo conectar.py")
            sumar(cred, pedir_token({"grant_type": "refresh_token", "client_id": cred["app_id"], "client_secret": cred["clave"], "refresh_token": cred["refresh_token"]}))
        return cred["access_token"], cred["user_id"]

def main():
    app = input("App ID: ").strip()
    clave = getpass.getpass("Clave secreta (no se ve al pegarla): ").strip()
    if not app.isdigit() or not clave: sys.exit("El App ID son solo números y la clave no puede estar vacía.")
    verif, estado = secrets.token_urlsafe(64), secrets.token_urlsafe(16)
    reto = base64.urlsafe_b64encode(hashlib.sha256(verif.encode()).digest()).rstrip(b"=").decode()
    url = AUTORIZAR + "?" + urllib.parse.urlencode({"response_type": "code", "client_id": app, "redirect_uri": REDIRECT,
        "state": estado, "code_challenge": reto, "code_challenge_method": "S256"})
    print("\nSe abre Mercado Libre. Aceptá el permiso. Después el navegador va a mostrar un error de página: es lo esperado.")
    print("Si no se abre solo, entrá acá:\n" + url)
    webbrowser.open(url)
    vuelta = input("\nCopiá la dirección completa de esa página de error y pegala acá: ").strip()
    q = urllib.parse.parse_qs(urllib.parse.urlparse(vuelta).query)
    if q.get("state") != [estado]: sys.exit("Esa dirección no corresponde a este intento. Empezá de nuevo.")
    if "code" not in q: sys.exit("La dirección no trae el código de autorización.")
    cred = {"app_id": app, "clave": clave}
    t = pedir_token({"grant_type": "authorization_code", "client_id": app, "client_secret": clave, "code": q["code"][0], "redirect_uri": REDIRECT, "code_verifier": verif})
    sumar(cred, t)
    print("\nListo: conectado." + ("" if t.get("refresh_token") else " Ojo: falta activar 'Refresh token' en la app; así vence en 6 horas."))

if __name__ == "__main__": main()
