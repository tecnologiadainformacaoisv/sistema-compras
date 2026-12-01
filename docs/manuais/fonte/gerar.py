# Gera o PDF do manual do fornecedor no papel timbrado (rodar da raiz do projeto: python docs/manuais/fonte/gerar.py)
import base64, pathlib, subprocess, tempfile
fonte = pathlib.Path(__file__).resolve().parent
html = (fonte/"manual-fornecedor.html").read_text(encoding="utf-8")
html = html.replace("{{TIMBRADO}}", base64.b64encode((fonte/"timbrado.png").read_bytes()).decode())
saida = fonte.parent/"Manual do Fornecedor - Compras ISV.pdf"
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    pagina = pathlib.Path(tmp)/"manual.html"
    pagina.write_text(html, encoding="utf-8")
    subprocess.run([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", "--disable-gpu",
                    "--user-data-dir="+str(pathlib.Path(tmp)/"perfil"), "--no-pdf-header-footer",
                    "--print-to-pdf="+str(saida), pagina.as_uri()], check=True, capture_output=True, timeout=120)
print(saida, saida.stat().st_size)
