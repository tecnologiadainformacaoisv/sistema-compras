# Gera o PDF do manual do fornecedor no papel timbrado: python docs/manuais/fonte/gerar.py
# Os contatos dos assistentes são dados pessoais e o repositório é público: ficam em dados/ (fora do Git),
# uma linha por pessoa, "nome;e-mail;telefone". O PDF pronto também sai em dados/.
import base64, html as h, pathlib, subprocess, sys, tempfile
fonte = pathlib.Path(__file__).resolve().parent
html = (fonte/"manual-fornecedor.html").read_text(encoding="utf-8")
html = html.replace("{{TIMBRADO}}", base64.b64encode((fonte/"timbrado.png").read_bytes()).decode())
dados = fonte.parents[2]/"dados"
lista = dados/"contatos-assistentes.csv"
if not lista.exists(): sys.exit(f"Falta {lista}")
linhas = [l.split(";") for l in lista.read_text(encoding="utf-8").splitlines() if l.strip()]
html = html.replace("{{CONTATOS}}", "".join("<tr>"+"".join(f"<td>{h.escape(c.strip())}</td>" for c in l)+"</tr>" for l in linhas))
saida = dados/"manuais"/"Manual do Fornecedor - Compras ISV.pdf"
saida.parent.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    pagina = pathlib.Path(tmp)/"manual.html"
    pagina.write_text(html, encoding="utf-8")
    subprocess.run([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", "--disable-gpu",
                    "--user-data-dir="+str(pathlib.Path(tmp)/"perfil"), "--no-pdf-header-footer",
                    "--print-to-pdf="+str(saida), pagina.as_uri()], check=True, capture_output=True, timeout=120)
print(saida, saida.stat().st_size)
