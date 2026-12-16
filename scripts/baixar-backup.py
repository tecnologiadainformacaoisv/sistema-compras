#!/usr/bin/env python3
"""Baixa a cópia de segurança do Compras - ISV sem abrir o sistema (para a tarefa semanal do Windows).

Uso:
  python scripts/baixar-backup.py --guardar-chave   # uma vez: pede a chave e guarda cifrada neste Windows
  python scripts/baixar-backup.py                   # baixa para dados/backups/ (é o que a tarefa roda)

A chave é a secreta ("service_role" ou "sb_secret_...") do projeto Compras (Supabase > Project Settings >
API Keys). Ela ignora as regras de acesso: é digitada por você, sem aparecer na tela, e fica cifrada pelo
Windows (DPAPI) em %LOCALAPPDATA%\\compras-isv: só o seu usuário, neste computador, consegue ler.

O arquivo tem o mesmo formato do botão da aba Equipe (vale para restaurar-backup.py). Nada é apagado.
O resultado de cada execução fica em dados/backups/backup.log.
"""
import ctypes, getpass, importlib.util, json, os, pathlib, sys, urllib.parse, urllib.request
from ctypes import wintypes
from datetime import datetime, timezone

AQUI = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True   # não deixa __pycache__ no projeto
_spec = importlib.util.spec_from_file_location("restaurar", AQUI / "restaurar-backup.py")
R = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(R)   # mesmo destino e mesma trava de projeto

PASTA = pathlib.Path(os.environ.get("BACKUP_PASTA_TESTE") or AQUI.parent / "dados" / "backups")
CHAVE = pathlib.Path(os.environ.get("LOCALAPPDATA", str(pathlib.Path.home()))) / "compras-isv" / "chave.bin"

class _Blob(ctypes.Structure):
    _fields_ = [("n", wintypes.DWORD), ("p", ctypes.POINTER(ctypes.c_char))]

def _dpapi(dados, cifrar):
    buf = ctypes.create_string_buffer(dados, len(dados))
    entra, sai = _Blob(len(dados), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), _Blob()
    f = ctypes.windll.crypt32.CryptProtectData if cifrar else ctypes.windll.crypt32.CryptUnprotectData
    if not f(ctypes.byref(entra), None, None, None, None, 0, ctypes.byref(sai)):
        raise OSError("O Windows não conseguiu " + ("cifrar" if cifrar else "decifrar") + " a chave.")
    try:
        return ctypes.string_at(sai.p, sai.n)
    finally:
        ctypes.windll.kernel32.LocalFree(sai.p)

def guardar_chave():
    chave = getpass.getpass("Cole a chave secreta do projeto Compras (não aparece na tela) e tecle Enter: ").strip()
    if not (chave.startswith("sb_secret_") or chave.startswith("eyJ")):
        sys.exit("Isso não parece a chave secreta (começa com sb_secret_ ou eyJ). Nada foi guardado.")
    if chave.count("sb_secret_") > 1 or len(chave.split()) > 1 or (chave.startswith("sb_secret_") and len(chave) > 60):
        sys.exit("A chave parece ter sido colada mais de uma vez. Nada foi guardado: rode de novo e cole uma vez só.")
    CHAVE.parent.mkdir(parents=True, exist_ok=True)
    CHAVE.write_bytes(_dpapi(chave.encode(), True))
    print(f"Chave guardada, cifrada, em {CHAVE}")

def ler_chave():
    chave = os.environ.get("SUPABASE_SERVICE_KEY", "")
    if chave:
        return chave
    if not CHAVE.exists():
        raise RuntimeError("Falta a chave: rode uma vez python scripts/baixar-backup.py --guardar-chave")
    return _dpapi(CHAVE.read_bytes(), False).decode()

def pedir(caminho, chave, corpo=None):
    cab = {"apikey": chave, "Content-Type": "application/json", "Prefer": "resolution=merge-duplicates,return=minimal"}
    if chave.startswith("eyJ"):
        cab["Authorization"] = "Bearer " + chave
    req = urllib.request.Request(R.URL + "/rest/v1/" + caminho, headers=cab,
                                 data=None if corpo is None else json.dumps(corpo).encode("utf-8"))
    with urllib.request.urlopen(req, timeout=120) as r:
        texto = r.read()
    return json.loads(texto) if texto else None

def baixar():
    R.conferir_destino()
    chave = ler_chave()
    docs, ultimo, TAM, vistos = [], "", 40, set()
    while True:
        filtro = "&path=gt." + urllib.parse.quote(ultimo, safe="") if ultimo else ""   # sem aspas: entrariam no valor
        lote = pedir(f"docs?select=path,dados,atualizado_em&order=path&limit={TAM}{filtro}", chave)
        if any(d["path"] in vistos for d in lote):   # sem isto, uma página repetida vira laço sem fim
            raise RuntimeError("O banco repetiu documentos entre páginas. Nada foi gravado.")
        vistos.update(d["path"] for d in lote)
        docs += lote
        if len(lote) < TAM:
            break
        ultimo = lote[-1]["path"]
    if not docs:
        raise RuntimeError("O banco não devolveu nenhum documento (chave errada?). Nada foi gravado.")
    perfis = pedir("perfis?select=id,nome,email,nivel", chave)
    agora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    texto = json.dumps({"formato": "compras-isv-backup", "versao": 1, "geradoEm": agora, "geradoPor": "Automático",
                        "sistema": "scripts/baixar-backup.py", "totais": {"docs": len(docs), "perfis": len(perfis)},
                        "docs": docs, "perfis": perfis}, ensure_ascii=False).encode("utf-8")
    PASTA.mkdir(parents=True, exist_ok=True)
    destino = PASTA / f"backup-compras-isv-{datetime.now():%Y-%m-%d}-auto.json"
    parcial = destino.with_suffix(".parcial")
    parcial.write_bytes(texto)
    parcial.replace(destino)
    aviso = ""
    try:   # para a aba Equipe mostrar a data da última cópia
        pedir("docs?on_conflict=path", chave, [{"path": "config/backup",
              "dados": {"em": agora, "porNome": "Automático", "docs": len(docs), "bytes": len(texto)}, "atualizado_em": agora}])
    except Exception:
        aviso = " (a data não foi registrada no sistema)"
    return f"OK: {len(docs)} documentos, {len(texto)/1048576:.1f} MB em {destino.name}{aviso}"

def anotar(msg):
    PASTA.mkdir(parents=True, exist_ok=True)
    with open(PASTA / "backup.log", "a", encoding="utf-8") as f:
        f.write(f"{datetime.now():%d/%m/%Y %H:%M} {msg}\n")

if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--guardar-chave"]):   # chave na linha de comando fica no histórico do terminal
        sys.exit("Não escreva a chave no comando. Rode só: python scripts/baixar-backup.py --guardar-chave")
    if "--guardar-chave" in sys.argv:
        guardar_chave()
        sys.exit()
    try:
        msg = baixar(); codigo = 0
    except SystemExit as e:
        msg, codigo = f"FALHOU: {e}", 1
    except Exception as e:     # nunca grava a chave no registro: só o tipo e a mensagem do erro
        msg, codigo = f"FALHOU: {type(e).__name__}: {e}", 1
    anotar(msg)
    if sys.stdout:             # pythonw não tem tela
        print(msg)
    sys.exit(codigo)
