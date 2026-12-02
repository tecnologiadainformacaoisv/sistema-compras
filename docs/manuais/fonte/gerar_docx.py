# Gera os três manuais em Word (.docx) no papel timbrado, a partir dos mesmos HTML do gerar.py:
#   pip install python-docx   e depois   python docs/manuais/fonte/gerar_docx.py
# O Word editável serve para a equipe ajustar o texto sem depender de novo PDF. O do fornecedor leva os contatos dos
# assistentes (dados pessoais, dados/contatos-assistentes.csv) e por isso fica no .gitignore, como o PDF dele.
import copy, html as h, pathlib, re, sys
from html.parser import HTMLParser
from docx import Document
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Mm, Pt, RGBColor

fonte = pathlib.Path(__file__).resolve().parent
AZUL, VERDE, CINZA = "002060", "4CAF50", "5B6880"
LARGURA = 176  # mm úteis (A4 menos 17 mm de cada lado)
VOID = {"br", "img", "meta", "link", "hr"}


class No:
    def __init__(self, tag, attrs=None, pai=None):
        self.tag, self.attrs, self.pai, self.filhos = tag, dict(attrs or []), pai, []
    def classes(self): return (self.attrs.get("class") or "").split()
    def texto(self): return "".join(f if isinstance(f, str) else f.texto() for f in self.filhos)


class Arvore(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.raiz = No("raiz"); self.atual = self.raiz
    def handle_starttag(self, tag, attrs):
        n = No(tag, attrs, self.atual); self.atual.filhos.append(n)
        if tag not in VOID: self.atual = n
    def handle_endtag(self, tag):
        a = self.atual
        while a is not None and a.tag != tag: a = a.pai
        if a is not None and a.pai is not None: self.atual = a.pai
    def handle_data(self, d): self.atual.filhos.append(d)


def arvore(texto):
    p = Arvore(); p.feed(texto); return p.raiz


def cor(hexa): return RGBColor.from_string(hexa)


def sombrear(celula, hexa):
    tcPr = celula._tc.get_or_add_tcPr()
    for s in tcPr.findall(qn("w:shd")): tcPr.remove(s)
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hexa); tcPr.append(s)


def bordas(celula, **lados):  # lados: top/left/bottom/right = (tamanho_em_oitavos, cor) ou None
    tcPr = celula._tc.get_or_add_tcPr()
    for b in tcPr.findall(qn("w:tcBorders")): tcPr.remove(b)
    tb = OxmlElement("w:tcBorders")
    for lado in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{lado}"); v = lados.get(lado)
        if v: e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(v[0])); e.set(qn("w:color"), v[1]); e.set(qn("w:space"), "0")
        else: e.set(qn("w:val"), "nil")
        tb.append(e)
    tcPr.append(tb)


def margens_celula(celula, topo, esq, base, dir_):
    tcPr = celula._tc.get_or_add_tcPr()
    m = OxmlElement("w:tcMar")
    for lado, v in (("top", topo), ("left", esq), ("bottom", base), ("right", dir_)):
        e = OxmlElement(f"w:{lado}"); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa"); m.append(e)
    tcPr.append(m)


def nao_quebrar_linha(linha):
    trPr = linha._tr.get_or_add_trPr(); trPr.append(OxmlElement("w:cantSplit"))


def borda_inferior(par, hexa, tam):
    pPr = par._p.get_or_add_pPr(); b = OxmlElement("w:pBdr"); e = OxmlElement("w:bottom")
    e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(tam)); e.set(qn("w:space"), "3"); e.set(qn("w:color"), hexa); b.append(e); pPr.append(b)


class Construtor:
    def __init__(self, doc):
        self.doc = doc; self.novos = set()

    # ---- parágrafos e texto corrido
    def par(self, cont, estilo=None):
        if id(cont) in self.novos and not cont.paragraphs[0].text and not cont.paragraphs[0].runs:
            self.novos.discard(id(cont)); p = cont.paragraphs[0]
        else:
            self.novos.discard(id(cont)); p = cont.add_paragraph()
        if estilo: p.style = estilo
        p.paragraph_format.space_after = Pt(6)
        return p

    def inline(self, p, no, negrito=False, cor_=None, tam=None):
        for f in no.filhos:
            if isinstance(f, str):
                t = re.sub(r"\s+", " ", f)
                if not p.runs and not p.text: t = t.lstrip()
                if t:
                    r = p.add_run(t); r.bold = negrito or None
                    if cor_: r.font.color.rgb = cor(cor_)
                    if tam: r.font.size = Pt(tam)
            elif f.tag == "br": p.add_run().add_break()
            elif f.tag in ("b", "strong"): self.inline(p, f, True, cor_, tam)
            elif f.tag in ("i", "em"):
                n = len(p.runs); self.inline(p, f, negrito, cor_, tam)
                for r in p.runs[n:]: r.italic = True
            else: self.inline(p, f, negrito, cor_, tam)

    def so_inline(self, no):
        return all(isinstance(f, str) or f.tag in ("b", "strong", "i", "em", "span", "br", "a") for f in no.filhos)

    # ---- blocos
    def blocos(self, no, cont):
        for f in no.filhos:
            if isinstance(f, str):
                if f.strip():
                    p = self.par(cont); self.inline(p, No("x", None) if False else _txt(f))
                continue
            t, cl = f.tag, f.classes()
            if t == "section" and "capa" in cl: self.capa(f, cont)
            elif t == "h2":
                p = self.par(cont); p.paragraph_format.space_before = Pt(14); p.paragraph_format.keep_with_next = True
                self.inline(p, f, True, AZUL, 17); borda_inferior(p, VERDE, 12)
            elif t == "h3":
                p = self.par(cont); p.paragraph_format.space_before = Pt(10); p.paragraph_format.keep_with_next = True
                self.inline(p, f, True, AZUL, 12.5)
            elif t == "p": self.inline(self.par(cont), f)
            elif t in ("ul", "ol"): self.lista(f, cont, t == "ol")
            elif t == "table": self.tabela(f, cont)
            elif t == "div" and "box" in cl: self.caixa(f, cont)
            elif t == "div" and not cl: self.blocos(f, cont)
            elif t in ("span", "b", "strong"): self.inline(self.par(cont), f)
            elif t in ("thead", "tbody", "tfoot", "tr", "td"): self.blocos(f, cont)

    def capa(self, no, cont):
        for f in no.filhos:
            if isinstance(f, str): continue
            cl = f.classes()
            if "sup" in cl:
                p = self.par(cont); p.paragraph_format.space_before = Pt(60); self.inline(p, f, True, VERDE, 10)
                for r in p.runs: r.font._element.get_or_add_rPr().append(parse_xml(f'<w:spacing {nsdecls("w")} w:val="60"/>'))
            elif f.tag == "h1":
                p = self.par(cont); p.paragraph_format.space_before = Pt(14); self.inline(p, f, True, AZUL, 30)
            elif "linha" in cl:
                p = self.par(cont); p.paragraph_format.space_after = Pt(12); borda_inferior(p, VERDE, 24)
            elif "para" in cl:
                p = self.par(cont); p.paragraph_format.space_after = Pt(16); self.inline(p, f, False, CINZA, 13)
            elif "rod" in cl:
                p = self.par(cont); p.paragraph_format.space_before = Pt(190); self.inline(p, f, False, CINZA, 10)
            elif f.tag == "p": self.inline(self.par(cont), f)
        cont.paragraphs[-1].add_run().add_break(WD_BREAK.PAGE)

    def lista(self, no, cont, numerada):
        n = 0
        for li in no.filhos:
            if isinstance(li, str) or li.tag != "li": continue
            n += 1
            p = self.par(cont); p.paragraph_format.left_indent = Mm(7); p.paragraph_format.first_line_indent = Mm(-5)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.tab_stops.add_tab_stop(Mm(7))
            p.add_run(f"{n}.\t" if numerada else "•\t")
            self.inline(p, li)

    def tabela(self, no, cont):
        linhas = []
        def coleta(x):
            for f in x.filhos:
                if isinstance(f, str): continue
                if f.tag == "tr": linhas.append(f)
                elif f.tag in ("thead", "tbody", "tfoot"): coleta(f)
        coleta(no)
        if not linhas: return
        cels = [[c for c in l.filhos if not isinstance(c, str) and c.tag in ("td", "th")] for l in linhas]
        ncol = max(len(c) for c in cels)
        larg = [None] * ncol
        for c in cels[0]:
            m = re.search(r"width:\s*(\d+)%", c.attrs.get("style", ""))
            if m: larg[cels[0].index(c)] = LARGURA * int(m.group(1)) / 100
        livre = [i for i, v in enumerate(larg) if v is None]
        resto = LARGURA - sum(v for v in larg if v)
        for i in livre: larg[i] = resto / len(livre)
        tab = cont.add_table(rows=len(cels), cols=ncol); tab.autofit = False
        tab.alignment = 0
        self.novos.discard(id(cont))
        for i, linha in enumerate(cels):
            nao_quebrar_linha(tab.rows[i])
            for j in range(ncol):
                c = tab.cell(i, j); c.width = Mm(larg[j]); self.novos.add(id(c))
                margens_celula(c, 60, 110, 60, 110)
                if j >= len(linha): continue
                orig = linha[j]; cab = orig.tag == "th"
                bordas(c, top=(4, "DCE2EB"), left=(4, "DCE2EB"), bottom=(4, "DCE2EB"), right=(4, "DCE2EB"))
                if cab: sombrear(c, AZUL)
                elif i % 2 == 0 and i > 0 and cels[0][0].tag == "th": sombrear(c, "F5F7FA")
                elif i % 2 == 1 and cels[0][0].tag != "th": sombrear(c, "F5F7FA")
                if self.so_inline(orig):
                    p = self.par(c); p.paragraph_format.space_after = Pt(0)
                    self.inline(p, orig, cab, "FFFFFF" if cab else None, 10.5)
                else:
                    self.blocos(orig, c)
        self.espaco(cont)

    def caixa(self, no, cont):
        tipo = "ok" if "ok" in no.classes() else "at" if "at" in no.classes() else ""
        fundo, borda, titulo = {"": ("EEF2F8", AZUL, AZUL), "ok": ("EEF7EF", VERDE, AZUL), "at": ("FFF7E1", "C98A00", "8A5A00")}[tipo]
        tab = cont.add_table(rows=1, cols=1); tab.autofit = False; c = tab.cell(0, 0); c.width = Mm(LARGURA)
        self.novos.discard(id(cont)); self.novos.add(id(c))
        sombrear(c, fundo); bordas(c, left=(32, borda)); margens_celula(c, 120, 220, 120, 220)
        nao_quebrar_linha(tab.rows[0])
        filhos = [f for f in no.filhos if not (isinstance(f, str) and not f.strip())]
        if filhos and not isinstance(filhos[0], str) and filhos[0].tag == "b":
            p = self.par(c); p.paragraph_format.space_after = Pt(2); self.inline(p, filhos[0], True, titulo); filhos = filhos[1:]
        resto = No("x"); resto.filhos = filhos
        if filhos:
            p = self.par(c); p.paragraph_format.space_after = Pt(0); self.inline(p, resto)
        if self.novos and id(c) in self.novos:
            self.novos.discard(id(c))
        self.espaco(cont)

    def espaco(self, cont):
        p = cont.add_paragraph(); p.paragraph_format.space_after = Pt(0)
        r = p.add_run(); r.font.size = Pt(4); p.paragraph_format.line_spacing = Pt(7)


def _txt(s):
    n = No("x"); n.filhos = [s]; return n


def timbrar(secao, png):
    cab = secao.header; cab.is_linked_to_previous = False
    p = cab.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
    run = p.add_run(); run.add_picture(str(png), width=Mm(210), height=Mm(297))
    inline = run._r.find(".//" + qn("wp:inline"))
    ancora = parse_xml(
        '<wp:anchor %s distT="0" distB="0" distL="0" distR="0" simplePos="0" relativeHeight="0" behindDoc="1" '
        'locked="0" layoutInCell="1" allowOverlap="1"><wp:simplePos x="0" y="0"/>'
        '<wp:positionH relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionH>'
        '<wp:positionV relativeFrom="page"><wp:posOffset>0</wp:posOffset></wp:positionV></wp:anchor>'
        % nsdecls("wp"))
    ext = inline.find(qn("wp:extent")); ancora.append(copy.deepcopy(ext))
    ancora.append(parse_xml('<wp:effectExtent %s l="0" t="0" r="0" b="0"/>' % nsdecls("wp")))
    ancora.append(parse_xml('<wp:wrapNone %s/>' % nsdecls("wp")))
    for nome in ("docPr", "cNvGraphicFramePr"):
        e = inline.find(qn("wp:" + nome))
        if e is not None: ancora.append(copy.deepcopy(e))
    ancora.append(copy.deepcopy(inline.find(qn("a:graphic"))))
    inline.getparent().replace(inline, ancora)


def gerar(nome, conteudo_html, titulo):
    doc = Document()
    estilo = doc.styles["Normal"]; estilo.font.name = "Calibri"; estilo.font.size = Pt(10.5)
    estilo.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    s = doc.sections[0]
    s.page_width, s.page_height = Mm(210), Mm(297)
    s.top_margin, s.bottom_margin, s.left_margin, s.right_margin = Mm(31), Mm(34), Mm(17), Mm(17)
    s.header_distance = s.footer_distance = Mm(0)
    timbrar(s, fonte / "timbrado.png")
    doc.core_properties.title = titulo; doc.core_properties.author = "Instituto São Vicente (ISV)"
    b = Construtor(doc)
    raiz = arvore(conteudo_html)
    corpo = doc.element.body
    b.blocos(raiz, doc)
    # primeiro parágrafo vazio padrão do python-docx, se sobrou
    if doc.paragraphs and not doc.paragraphs[0].text and not doc.paragraphs[0].runs and len(doc.paragraphs) > 1:
        pass
    saida = fonte.parent / f"{titulo}.docx"
    doc.save(saida); return saida


def corpo_de(pagina):
    ini = pagina.index("<tbody><tr><td>") + len("<tbody><tr><td>")
    return pagina[ini:pagina.rindex("</td></tr></tbody></table>")]


lista = fonte.parents[2] / "dados" / "contatos-assistentes.csv"
if not lista.exists(): sys.exit(f"Falta {lista}")
linhas = [l.split(";") for l in lista.read_text(encoding="utf-8").splitlines() if l.strip()]
contatos = "".join("<tr>" + "".join(f"<td>{h.escape(c.strip())}</td>" for c in l) + "</tr>" for l in linhas)
forn = corpo_de((fonte / "manual-fornecedor.html").read_text(encoding="utf-8")).replace("{{CONTATOS}}", contatos)
for nome, texto in (("Fornecedor", forn),
                    ("Assistente", (fonte / "manual-assistente.html").read_text(encoding="utf-8")),
                    ("Solicitante", (fonte / "manual-solicitante.html").read_text(encoding="utf-8"))):
    s = gerar(nome, texto, f"Manual do {nome} - Compras ISV")
    d = Document(s)
    print(s.name, s.stat().st_size // 1024, "kB;", len(d.paragraphs), "parágrafos;", len(d.tables), "tabelas")
