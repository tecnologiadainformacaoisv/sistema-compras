#!/usr/bin/env python3
"""Restaura um backup do Compras - ISV (arquivo baixado pelo botão da aba Equipe).

Uso:
  python scripts/restaurar-backup.py arquivo.json              # só confere e mostra o que faria (padrão)
  python scripts/restaurar-backup.py arquivo.json --aplicar    # grava no banco

O que faz: grava de volta, por caminho (upsert), cada documento do arquivo. Documentos que existem no
banco e não estão no arquivo ficam como estão: o script NUNCA apaga nada. Quem foi alterado depois da
cópia volta ao conteúdo do arquivo.

Precisa da chave "service_role" do projeto Compras (Supabase > Project Settings > API), passada pela
variável de ambiente SUPABASE_SERVICE_KEY. Essa chave ignora as regras de acesso: nunca a coloque em
arquivo, no Git ou em conversa. A trilha de quem gravou cada documento (`atualizado_por`) não é restaurada. Perfis de usuário (lista "perfis" do arquivo) são só referência e não
são restaurados: as pessoas voltam a existir quando entram de novo pelo link do e-mail.
"""
import json, os, sys, urllib.request, urllib.error, urllib.parse

PROJETO = "cmvhbcmolvolxoperdin"          # Compras ISV. Nunca o fgsxqiywncarflpbxxgm (outro sistema, em produção).
PROIBIDO = "fgsxqiywncarflpbxxgm"         # outro sistema, em produção: nunca receber a chave
URL = os.environ.get("SUPABASE_URL_TESTE") or f"https://{PROJETO}.supabase.co"   # a variável existe só para o teste local
LOTE = 100                                # no máximo 100 documentos e ~5 MB por envio
LOTE_BYTES = 5 * 1024 * 1024

def conferir_destino():
    """A chave service_role só vai para o projeto Compras (https) ou, em teste, para o computador local."""
    u = urllib.parse.urlparse(URL)
    host = (u.hostname or "").lower()
    if PROIBIDO in URL.lower():
        sys.exit("Destino proibido: é o projeto de outro sistema.")
    if "SUPABASE_URL_TESTE" in os.environ:
        if host not in ("127.0.0.1", "localhost", "::1"):
            sys.exit("SUPABASE_URL_TESTE só pode apontar para o computador local (127.0.0.1 ou localhost).")
    elif u.scheme != "https" or host != f"{PROJETO}.supabase.co":
        sys.exit("Projeto errado: o destino deve ser https://" + PROJETO + ".supabase.co")

def lotes(docs):
    atual, bytes_ = [], 0
    for d in docs:
        t = len(json.dumps(d, ensure_ascii=False).encode("utf-8"))
        if atual and (len(atual) >= LOTE or bytes_ + t > LOTE_BYTES):
            yield atual
            atual, bytes_ = [], 0
        atual.append(d); bytes_ += t
    if atual:
        yield atual

def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    aplicar = "--aplicar" in argv
    if len(args) != 1:
        sys.exit(__doc__)
    with open(args[0], encoding="utf-8") as f:
        b = json.load(f)
    if b.get("formato") != "compras-isv-backup" or not isinstance(b.get("docs"), list):
        sys.exit("Este arquivo não é um backup do Compras - ISV.")
    docs = b["docs"]
    if b.get("totais", {}).get("docs") != len(docs):
        sys.exit(f"Arquivo incompleto: esperados {b.get('totais', {}).get('docs')} documentos, há {len(docs)}.")
    for d in docs:
        if not isinstance(d.get("path"), str) or not isinstance(d.get("dados"), dict):
            sys.exit(f"Documento inválido no arquivo: {d.get('path')!r}")
    print(f"Backup de {b.get('geradoEm')} ({b.get('sistema', '')}): {len(docs)} documentos.")
    if not aplicar:
        print("Modo conferência: nada foi gravado. Use --aplicar para restaurar.")
        return
    chave = os.environ.get("SUPABASE_SERVICE_KEY", "")
    if not chave:
        sys.exit("Defina SUPABASE_SERVICE_KEY (chave service_role do projeto Compras).")
    conferir_destino()
    feitos = 0
    for grupo in lotes([{k: d[k] for k in ("path", "dados", "atualizado_em") if d.get(k) is not None} for d in docs]):
        lote, i = grupo, feitos
        req = urllib.request.Request(
            URL + "/rest/v1/docs?on_conflict=path", data=json.dumps(lote).encode("utf-8"), method="POST",
            headers={"apikey": chave, "Authorization": "Bearer " + chave, "Content-Type": "application/json",
                     "Prefer": "resolution=merge-duplicates,return=minimal"})
        try:
            urllib.request.urlopen(req, timeout=120).read()
        except urllib.error.HTTPError as e:
            sys.exit(f"Falha no lote que começa em {i}: HTTP {e.code}. Já gravados: {feitos}. Pode rodar de novo (é seguro repetir).")
        except urllib.error.URLError as e:
            sys.exit(f"Sem conexão com o banco ({e.reason}). Já gravados: {feitos}. Pode rodar de novo (é seguro repetir).")
        feitos += len(lote)
        print(f"  {feitos}/{len(docs)}")
    print("Restauração concluída.")

if __name__ == "__main__":
    main(sys.argv[1:])
