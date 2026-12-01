# Gera os três manuais em PDF no papel timbrado: python docs/manuais/fonte/gerar.py
# manual-fornecedor.html é a página completa; os outros dois são só o conteúdo e usam o mesmo estilo dele.
# Os contatos dos assistentes são dados pessoais e o repositório é público: ficam em dados/contatos-assistentes.csv
# (uma linha por pessoa, "nome;e-mail;telefone") e o PDF do fornecedor fica fora do Git (.gitignore).
import base64, html as h, pathlib, subprocess, sys, tempfile
fonte = pathlib.Path(__file__).resolve().parent
timbrado = base64.b64encode((fonte/"timbrado.png").read_bytes()).decode()
base = (fonte/"manual-fornecedor.html").read_text(encoding="utf-8")
lista = fonte.parents[2]/"dados"/"contatos-assistentes.csv"
if not lista.exists(): sys.exit(f"Falta {lista}")
linhas = [l.split(";") for l in lista.read_text(encoding="utf-8").splitlines() if l.strip()]
contatos = "".join("<tr>"+"".join(f"<td>{h.escape(c.strip())}</td>" for c in l)+"</tr>" for l in linhas)

def pagina(conteudo, titulo):
    cabeca = base[:base.index('<table class="folha">')].replace("Manual do Fornecedor - Compras ISV", titulo)
    return (cabeca + '<table class="folha"><thead><tr><td></td></tr></thead><tfoot><tr><td></td></tr></tfoot><tbody><tr><td>\n'
            + conteudo + '\n</td></tr></tbody></table>\n</body>\n</html>')

manuais = {
    "Fornecedor": base.replace("{{CONTATOS}}", contatos),
    "Assistente": pagina((fonte/"manual-assistente.html").read_text(encoding="utf-8"), "Manual do Assistente - Compras ISV"),
    "Solicitante": pagina((fonte/"manual-solicitante.html").read_text(encoding="utf-8"), "Manual do Solicitante - Compras ISV"),
}
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    for nome, texto in manuais.items():
        origem = pathlib.Path(tmp)/f"{nome}.html"
        origem.write_text(texto.replace("{{TIMBRADO}}", timbrado), encoding="utf-8")
        saida = fonte.parent/f"Manual do {nome} - Compras ISV.pdf"
        subprocess.run([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", "--disable-gpu",
                        "--user-data-dir="+str(pathlib.Path(tmp)/"perfil"), "--no-pdf-header-footer",
                        "--print-to-pdf="+str(saida), origem.as_uri()], check=True, capture_output=True, timeout=120)
        print(saida.name, saida.stat().st_size)
