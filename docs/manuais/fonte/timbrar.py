# Aplica o papel timbrado (timbrado.png) nos manuais em Word do Assistente e do Solicitante.
# Rodar uma vez sobre o .docx sem timbrado: python docs/manuais/fonte/timbrar.py  (o PDF é exportado pelo Word à parte)
import pathlib, re, zipfile
fonte = pathlib.Path(__file__).resolve().parent
IMG = (fonte/"timbrado.png").read_bytes()
FUNDO = ('<w:r><w:drawing><wp:anchor distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="0" behindDoc="1" locked="1" layoutInCell="1" allowOverlap="1">'
 '<wp:simplePos x="0" y="0"/><wp:positionH relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionH><wp:positionV relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionV>'
 '<wp:extent cx="7560000" cy="10692000"/><wp:wrapNone/><wp:docPr id="900{n}" name="timbrado{n}"/>'
 '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
 '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="0" name="timbrado.png"/><pic:cNvPicPr/></pic:nvPicPr>'
 '<pic:blipFill><a:blip r:embed="rIdTimbre" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
 '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="7560000" cy="10692000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:anchor></w:drawing></w:r>')
REL = '<Relationship Id="rIdTimbre" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/timbrado.png"/>'
for nome in ("Assistente", "Solicitante"):
    arq = fonte.parent/f"Manual do {nome} - Compras ISV.docx"
    with zipfile.ZipFile(arq) as z:
        partes = {n: z.read(n) for n in z.namelist()}
    if "word/media/timbrado.png" in partes:
        print(nome, "já tem timbrado"); continue
    partes["word/media/timbrado.png"] = IMG
    for n, h in enumerate(("header1", "header2"), 1):
        xml = partes[f"word/{h}.xml"].decode("utf-8")
        # o logo pequeno e a linha do cabeçalho antigo saem; o timbrado já traz a marca
        xml = re.sub(r"<w:p>.*</w:p>|<w:p/>", "<w:p>"+FUNDO.replace("{n}", str(n))+"</w:p>", xml, count=1, flags=re.S)
        assert "rIdTimbre" in xml, h
        partes[f"word/{h}.xml"] = xml.encode("utf-8")
        rels = f"word/_rels/{h}.xml.rels"
        r = partes[rels].decode("utf-8")
        r = r.replace("</Relationships>", REL+"</Relationships>") if "</Relationships>" in r else re.sub(r"<Relationships([^>]*)/>", lambda m: "<Relationships"+m.group(1)+">"+REL+"</Relationships>", r)
        assert "rIdTimbre" in r, rels
        partes[rels] = r.encode("utf-8")
    doc = partes["word/document.xml"].decode("utf-8")
    # margens que deixam livres o topo e o rodapé do timbrado
    doc = re.sub(r"<w:pgMar [^>]*/>", '<w:pgMar w:top="1757" w:right="1021" w:bottom="2098" w:left="1021" w:header="0" w:footer="1701" w:gutter="0"/>', doc)
    doc, tirados = re.subn(r"<w:drawing>(?:(?!</w:drawing>).)*</w:drawing>", "", doc, count=1, flags=re.S)  # logo da capa
    partes["word/document.xml"] = doc.encode("utf-8")
    tipos = partes["[Content_Types].xml"].decode("utf-8")
    if 'Extension="png"' not in tipos:
        partes["[Content_Types].xml"] = tipos.replace("</Types>", '<Default Extension="png" ContentType="image/png"/></Types>').encode("utf-8")
    with zipfile.ZipFile(arq, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in partes.items(): z.writestr(n, b)
    print(nome, "timbrado aplicado; logos removidos do corpo:", tirados)
