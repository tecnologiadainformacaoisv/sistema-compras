/* Acompanhamento de uso (Compras - ISV)
 * 1) Todos, menos a TI: soma o tempo ativo do dia, as telas usadas e os erros de tela em uso/{uid}/dias/{data}.
 * 2) TI: aba "Acompanhamento" (o banco só responde ti_resumo() para a conta da TI).
 */
(async function () {
  var C = window.claude;
  if (!C || !C.use) return;
  var db = await C.use("db"), user = await C.use("user");
  if (!db || !user) return;
  var uid = await user.id();
  var $ = function (s) { return document.querySelector(s); };
  var dia = function (d) { return (d || new Date()).toLocaleDateString("en-CA"); };

  // o banco só responde para a conta da TI; o uso dela não é contado nem aparece na tela
  var resumo = window.ISVCompras && window.ISVCompras.resumoTI ? await window.ISVCompras.resumoTI() : null;

  /* ---------------------------------------------------------------- coleta */
  var PASSO = 5, PARADO = 120000;                       // conta de 5 em 5 s; 2 min sem mexer = ausente
  var atividade = Date.now(), pend = {}, sessao = true, erros = [], gravando = false;
  ["pointerdown", "pointermove", "keydown", "scroll", "touchstart"].forEach(function (e) {
    addEventListener(e, function () { atividade = Date.now(); }, { capture: true, passive: true });
  });
  function tela() {
    if ($("#mapaRoot") && $("#mapaRoot").childElementCount) return "mapa";
    if ($("#drawerRoot") && $("#drawerRoot").childElementCount) return "pedido aberto";
    var b = $('nav.tabs button[aria-selected="true"]');
    return b ? b.textContent.trim() : "outra";
  }
  function erro(m) { erros.push({ m: String(m).slice(0, 200), em: new Date().toISOString() }); erros = erros.slice(-10); }
  addEventListener("error", function (e) { erro(e.message); });
  addEventListener("unhandledrejection", function (e) { erro((e.reason && e.reason.message) || e.reason); });

  async function gravar() {
    if (gravando || (!sessao && !erros.length && !Object.keys(pend).length)) return;
    gravando = true;
    var enviar = pend, novos = erros, nova = sessao; pend = {}; erros = []; sessao = false;
    try {
      var ref = db.doc("uso/" + uid + "/dias/" + dia()), r = await ref.get();
      var x = r.exists ? r.data() : { primeiro: new Date().toISOString(), segundos: 0, sessoes: 0, telas: {}, erros: [] };
      var telas = Object.assign({}, x.telas), soma = 0;
      Object.keys(enviar).forEach(function (t) { telas[t] = (telas[t] || 0) + enviar[t]; soma += enviar[t]; });
      var v = $("#versao b");
      await ref.set({ primeiro: x.primeiro, ultimo: new Date().toISOString(), segundos: (x.segundos || 0) + soma,
        sessoes: (x.sessoes || 0) + (nova ? 1 : 0), telas: telas, erros: (x.erros || []).concat(novos).slice(-20),
        aparelho: matchMedia("(pointer:coarse)").matches ? "celular" : "computador", versao: v ? v.textContent : "" });
    } catch (e) {                                       // sem rede: devolve para a próxima gravação
      Object.keys(enviar).forEach(function (t) { pend[t] = (pend[t] || 0) + enviar[t]; });
      erros = novos.concat(erros); sessao = sessao || nova;
    }
    gravando = false;
  }
  if (!resumo) {
  setInterval(function () {
    if (document.hidden || !document.hasFocus() || Date.now() - atividade > PARADO) return;
    var t = tela(); pend[t] = (pend[t] || 0) + PASSO;
  }, PASSO * 1000);
  setInterval(gravar, 60000);
  addEventListener("visibilitychange", function () { if (document.hidden) gravar(); });
  gravar();
  return;
  }

  /* ---------------------------------------------------------------- aba da TI */
  var UNIDADES = ["Lavras · Hospital", "Lavras · NIA", "Lavras · NAIA", "Lavras · UBS", "Orós · Hospital", "Orós · UBS",
    "Orós · CAPS", "Orós · CEO", "Orós · Epidemiologia", "ISV · Escritório"];
  var SITUACAO = { recebida: "Recebida", analise: "Em análise", aprovada: "Em análise", devolvida: "Devolvida", cotacao: "Em cotação",
    comprada: "Comprada", pendencia: "Com pendência", entregue: "Concluído", cancelada: "Cancelada" };
  var periodo = 30, dados = null, fora = { contas: [], pedidos: [], previstos: [] };   // contas e pedidos de teste: fora dos números

  var botao = document.createElement("button");
  botao.setAttribute("role", "tab"); botao.id = "tab-acomp"; botao.dataset.tab = "acomp";
  botao.setAttribute("aria-selected", "false"); botao.textContent = "Acompanhamento";
  $("nav.tabs").appendChild(botao);
  var sec = document.createElement("section");
  sec.id = "view-acomp"; sec.className = "view"; sec.hidden = true; sec.style.cssText = "flex-direction:column;gap:16px";
  $("#app").appendChild(sec);
  var css = document.createElement("style");
  css.textContent = "#view-acomp .kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px}"
    + "#view-acomp .kpi{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:12px 14px}"
    + "#view-acomp .kpi b{display:block;font-size:1.6rem;line-height:1.2}#view-acomp .kpi span{color:var(--muted);font-size:.82rem}"
    + "#view-acomp .kpi.ruim b{color:var(--bad)}#view-acomp td.ruim{color:var(--bad);font-weight:600}"
    + "#view-acomp .barras{display:flex;align-items:flex-end;gap:2px;height:120px;border-bottom:1px solid var(--line)}"
    + "#view-acomp .barras i{flex:1;background:var(--azul);border-radius:4px 4px 0 0;min-width:2px}"
    + "#view-acomp .barras i:hover{filter:brightness(1.3)}";
  document.head.appendChild(css);

  // addEventListener: o script da página pode definir o onclick das abas depois deste arquivo
  botao.addEventListener("click", function () {
    document.querySelectorAll("nav.tabs button").forEach(function (b) { b.setAttribute("aria-selected", b === botao); });
    document.querySelectorAll(".view").forEach(function (v) { v.hidden = v !== sec; });
    sec.style.display = "flex"; $("#app").classList.remove("largo");
    carregar();
  });

  async function lista(c) { try { var q = await db.collection(c).get(); return q.docs.map(function (d) { return Object.assign({ id: d.id }, d.data()); }); } catch (e) { falhas++; return []; } }
  var falhas = 0, reais = Object.create(null);

  async function carregar() {
    sec.innerHTML = '<div class="hint">Carregando…</div>';
    try {
      falhas = 0;
      resumo = (await window.ISVCompras.resumoTI()) || resumo;
      var ap = await db.doc("ti/apelidos").get(), nomes = (ap.exists && ap.data().nomes) || {};
      reais = Object.create(null);
      var contas = (resumo.contas || []).map(function (c) { if (!nomes[c.id]) return c; reais[nomes[c.id]] = (nomes[c.id] in reais) ? null : (c.nome || c.email); return Object.assign({}, c, { nome: nomes[c.id] }); });
      var porConta = await Promise.all(contas.map(async function (c) {
        var r = await Promise.all([lista("pedidos/" + c.id + "/lista"), lista("uso/" + c.id + "/dias"), lista("pedidos/" + c.id + "/conferencia")]);
        return { c: c, pedidos: r[0], dias: r[1], conf: r[2] };
      }));
      var g = await Promise.all([lista("data/suprimentos/andamento"), lista("data/suprimentos/links"), lista("acesso")]);
      var and = {}, abriu = {};
      g[0].forEach(function (a) { and[a.id] = a; });
      g[2].forEach(function (a) { abriu[a.id] = a; });
      var pedidos = [];
      porConta.forEach(function (x) {
        var conf = {}; x.conf.forEach(function (k) { conf[k.id] = true; });
        x.pedidos.forEach(function (p) { pedidos.push(Object.assign({ uid: x.c.id, quem: x.c.nome || x.c.email, conferido: !!conf[p.id], a: and[p.id] || {} }, p)); });
      });
      await Promise.all(pedidos.map(async function (p) { p.respostas = await lista("data/suprimentos/cotacoes/" + p.id + "/respostas"); }));
      var bk = await db.doc("config/backup").get(), fo = await db.doc("config/acompanhamento").get();
      fora = Object.assign({ contas: [], pedidos: [], previstos: [] }, fo.exists ? fo.data() : {});
      dados = { porConta: porConta, pedidos: pedidos, links: g[1], abriu: abriu, backup: bk.exists ? bk.data() : null, em: new Date() };
      desenhar();
    } catch (e) { sec.innerHTML = '<div class="notice err">Não foi possível carregar o acompanhamento. ' + esc(e.message) + "</div>"; }
  }

  /* ---------------------------------------------------------------- desenho */
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  var data = function (iso) { return iso ? new Date(iso).toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit" }) : "—"; };
  var dataHora = function (iso) { return iso ? data(iso) + " " + new Date(iso).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" }) : "—"; };
  var tempo = function (s) { if (!s) return "—"; var m = Math.round(s / 60); return m < 1 ? "<1 min" : m < 60 ? m + " min" : Math.floor(m / 60) + " h " + (m % 60) + " min"; };
  var dur = function (ms) { if (ms == null) return "—"; var h = ms / 36e5; return h < 1 ? Math.max(1, Math.round(h * 60)) + " min" : h < 48 ? Math.round(h) + " h" : Math.round(h / 24) + " dias"; };
  var media = function (L) { return L.length ? L.reduce(function (a, b) { return a + b; }, 0) / L.length : null; };
  var pct = function (a, b) { return b ? Math.round(100 * a / b) + "%" : "—"; };
  var kpi = function (v, r, ruim) { return '<div class="kpi' + (ruim ? " ruim" : "") + '"><b>' + esc(v) + "</b><span>" + esc(r) + "</span></div>"; };
  function tabela(titulo, cab, linhas, vazio, nota) {
    return '<div class="panel" style="gap:10px"><h3>' + titulo + "</h3>" + (nota ? '<span class="hint">' + nota + "</span>" : "")
      + (linhas.length ? '<div class="tbl-wrap"><table><thead><tr>' + cab.map(function (c) { return "<th>" + c + "</th>"; }).join("") + "</tr></thead><tbody>"
        + linhas.map(function (l) { return "<tr>" + l.map(function (c) { return c && c.pessoa !== undefined ? '<td data-pessoa="1">' + esc(c.pessoa) + "</td>" : c && c.html ? '<td class="acao">' + c.html + "</td>" : c && c.ruim ? '<td class="ruim">' + esc(c.ruim) + "</td>" : "<td>" + esc(c) + "</td>"; }).join("") + "</tr>"; }).join("")
        + "</tbody></table></div>" : '<span class="hint">' + vazio + "</span>") + "</div>";
  }

  function calcular() {
    var desde = periodo ? Date.now() - periodo * 864e5 : 0, desdeDia = desde ? dia(new Date(desde)) : "";
    var no = function (iso) { return iso && Date.parse(iso) >= desde; };

    var semConta = function (id) { return id !== uid && fora.contas.indexOf(id) < 0; };
    var validos = dados.pedidos.filter(function (p) { return semConta(p.uid) && fora.pedidos.indexOf(p.id) < 0; });
    var idsValidos = {}; validos.forEach(function (p) { idsValidos[p.id] = true; });
    var pessoas = dados.porConta.filter(function (x) { return semConta(x.c.id); }).map(function (x) {
      var D = x.dias.filter(function (d) { return d.id >= desdeDia; }), telas = {}, seg = 0, ses = 0, errs = [];
      D.forEach(function (d) {
        seg += d.segundos || 0; ses += d.sessoes || 0; errs = errs.concat(d.erros || []);
        Object.keys(d.telas || {}).forEach(function (t) { telas[t] = (telas[t] || 0) + d.telas[t]; });
      });
      D.sort(function (a, b) { return a.id.localeCompare(b.id); });
      var u = D[D.length - 1] || {};
      var top = Object.keys(telas).sort(function (a, b) { return telas[b] - telas[a]; })[0] || "";
      return { c: x.c, dias: D, diasAtivos: D.length, seg: seg, sessoes: ses, erros: errs, telas: telas, top: top, ultimo: u.ultimo, aparelho: u.aparelho, versao: u.versao };
    });

    var pedidos = validos.filter(function (p) { return no(p.criadoEm); }).map(function (p) {
      var a = p.a, st = a.status === "aprovada" ? "analise" : a.status || "recebida", envios = a.envios || [], h = a.historico || [];
      var criado = Date.parse(p.criadoEm), tempos = function (L) { return L.length ? Math.min.apply(null, L) - criado : null; };
      var forn = {}; envios.forEach(function (e) { forn[e.fid || e.fornecedor] = 1; });
      var fim = h.filter(function (x) { return x.status === "entregue"; }).map(function (x) { return Date.parse(x.em); });
      var aberto = ["entregue", "cancelada"].indexOf(st) < 0, parado = aberto ? Math.floor((Date.now() - Date.parse(a.em || p.criadoEm)) / 864e5) : 0;
      var alertas = [];
      if (parado >= 3) alertas.push("parado há " + parado + " dias");
      if (aberto && p.prazoEm && Date.parse(p.prazoEm) < Date.now()) alertas.push("prazo vencido");
      if (["comprada", "pendencia", "entregue"].indexOf(st) >= 0 && p.respostas.length < 3) alertas.push("comprado com " + p.respostas.length + " cotação(ões)");
      var manual = p.respostas.filter(function (r) { return r.origem !== "link"; }).length;
      if (manual) alertas.push(manual + " resposta(s) lançada(s) à mão");
      if (st === "comprada" && !p.conferido && parado >= 7) alertas.push("sem conferência da unidade");
      return { p: p, st: st, forn: Object.keys(forn).length, resp: p.respostas.length, parado: parado, alertas: alertas,
        t1: tempos(envios.map(function (e) { return Date.parse(e.em); })),
        t2: tempos(p.respostas.map(function (r) { return Date.parse(r.em); }).filter(Boolean)),
        tf: st === "entregue" ? tempos(fim) : null };
    }).sort(function (a, b) { return String(b.p.criadoEm).localeCompare(String(a.p.criadoEm)); });

    var links = dados.links.filter(function (l) { return idsValidos[l.pid] && no(l.criadoEm); }).map(function (l) {
      var ab = dados.abriu[l.id], vencido = Date.parse(l.expiraEm) < Date.now() || l.status === "encerrado";
      var sit = l.respondidoEm ? "Respondeu" : ab ? "Abriu e não respondeu" : vencido ? "Venceu sem resposta" : "Aguardando";
      return { l: l, ab: ab, sit: sit, t: l.respondidoEm ? Date.parse(l.respondidoEm) - Date.parse(l.criadoEm) : null };
    }).sort(function (a, b) { return String(b.l.criadoEm).localeCompare(String(a.l.criadoEm)); });

    return { validos: validos, desde: desde, pessoas: pessoas, pedidos: pedidos, links: links };
  }

  function desenhar() {
    var r = calcular(), P = r.pessoas, Q = r.pedidos, L = r.links;
    var previstos = (resumo.previstos || []).filter(function (e) { return fora.previstos.indexOf(e) < 0; });
    var botaoFora = function (ch, rotulo) { return { html: '<button type="button" class="btn ghost" data-fora="' + esc(ch) + '">' + rotulo + "</button>" }; };
    var excluidos = dados.porConta.filter(function (x) { return fora.contas.indexOf(x.c.id) >= 0; }).map(function (x) {
      return [{ pessoa: x.c.nome || x.c.email }, "conta", botaoFora("contas:" + x.c.id, "Voltar a contar")]; })
      .concat(dados.pedidos.filter(function (p) { return fora.pedidos.indexOf(p.id) >= 0; }).map(function (p) {
        return [p.protocolo, "pedido", botaoFora("pedidos:" + p.id, "Voltar a contar")]; }));
    var ativos = P.filter(function (p) { return p.diasAtivos; });
    var seg = ativos.reduce(function (a, p) { return a + p.seg; }, 0), diasPessoa = ativos.reduce(function (a, p) { return a + p.diasAtivos; }, 0);
    var hoje = P.filter(function (p) { return p.dias.some(function (d) { return d.id === dia(); }); }).length;
    var num = function (k) { return Q.map(function (q) { return q[k]; }).filter(function (v) { return v != null; }); };
    var cotados = Q.filter(function (q) { return q.forn; });
    var respondidos = L.filter(function (x) { return x.l.respondidoEm; }).length;
    var abertos = L.filter(function (x) { return x.ab || x.l.respondidoEm; }).length;
    var respostas = Q.reduce(function (a, q) { return a.concat(q.p.respostas); }, []);
    var unidadesCom = UNIDADES.filter(function (u) { return Q.some(function (q) { return q.p.unidade === u; }); }).length;
    var erros = P.reduce(function (a, p) { return a.concat(p.erros.map(function (e) { return { q: p.c.nome || p.c.email, e: e }; })); }, [])
      .sort(function (a, b) { return b.e.em.localeCompare(a.e.em); });
    var diasBackup = dados.backup && dados.backup.em ? Math.floor((Date.now() - Date.parse(dados.backup.em)) / 864e5) : null;
    var mb = (resumo.bancoBytes || 0) / 1048576;

    // minutos de uso por dia (últimos 30 dias, ou o período se menor)
    var n = periodo && periodo < 30 ? periodo : 30, serie = [];
    for (var i = n - 1; i >= 0; i--) {
      var d = dia(new Date(Date.now() - i * 864e5)), s = 0, q = 0;
      P.forEach(function (p) { p.dias.forEach(function (x) { if (x.id === d) { s += x.segundos || 0; q++; } }); });
      serie.push({ d: d.slice(8) + "/" + d.slice(5, 7), min: Math.round(s / 60), q: q });
    }
    var max = Math.max.apply(null, serie.map(function (x) { return x.min; }).concat(1));

    var telas = {}; P.forEach(function (p) { Object.keys(p.telas).forEach(function (t) { telas[t] = (telas[t] || 0) + p.telas[t]; }); });

    sec.innerHTML = '<div class="row" style="flex-wrap:wrap;gap:10px"><h2>Acompanhamento</h2><span class="spacer"></span>'
      + '<select id="acPeriodo" style="width:auto" aria-label="Período">' + [[1, "Hoje e ontem"], [7, "7 dias"], [30, "30 dias"], [90, "90 dias"], [0, "Tudo"]].map(function (o) {
        return '<option value="' + o[0] + '"' + (o[0] === periodo ? " selected" : "") + ">" + o[1] + "</option>"; }).join("") + "</select>"
      + '<button type="button" class="btn" id="acAtualizar">Atualizar</button><button type="button" class="btn azul" id="acCsv">Baixar CSV</button></div>'
      + '<span class="hint">Só a conta da TI vê esta aba, e o seu uso não entra nos números. Lido em ' + dataHora(dados.em) + ". Tempo de uso e aberturas de link são contados a partir de 14/12/2026.</span>"
      + (falhas ? '<div class="notice err">' + falhas + " leitura(s) falharam: os números podem estar incompletos. Clique em Atualizar.</div>" : "")

      + "<h3>Adoção</h3><div class=\"kpis\">" + kpi(ativos.length + " de " + P.length, "contas que usaram no período") + kpi(hoje, "usaram hoje")
      + kpi(unidadesCom + " de " + UNIDADES.length, "unidades que fizeram pedido", !unidadesCom) + kpi(previstos.length, "previstos que nunca entraram")
      + kpi(tempo(seg), "tempo ativo somado") + kpi(tempo(diasPessoa ? seg / diasPessoa : 0), "média por pessoa em dia de uso") + "</div>"

      + '<div class="panel" style="gap:8px"><h3>Minutos de uso por dia · ' + n + " dias</h3><span class=\"hint\">Maior dia: " + max + " min. Passe o mouse na barra.</span>"
      + '<div class="barras" role="img" aria-label="Minutos de uso por dia">' + serie.map(function (x) {
        return '<i style="height:' + Math.round(100 * x.min / max) + '%" title="' + x.d + ": " + x.min + " min, " + x.q + ' pessoa(s)"></i>'; }).join("") + "</div>"
      + '<div class="row"><span class="hint">' + serie[0].d + '</span><span class="spacer"></span><span class="hint">' + serie[serie.length - 1].d + "</span></div></div>"

      + tabela("Pessoas", ["Nome", "Perfil", "Último login", "Último uso", "Dias", "Sessões", "Tempo ativo", "Tela mais usada", "Aparelho", "Versão", ""],
        P.slice().sort(function (a, b) { return b.seg - a.seg; }).map(function (p) {
          return [{ pessoa: p.c.nome || p.c.email }, { owner: "gestão", admin: "assistente", interact: "solicitante" }[p.c.nivel] || p.c.nivel, dataHora(p.c.login), dataHora(p.ultimo),
            p.diasAtivos, p.sessoes, tempo(p.seg), p.top || "—", p.aparelho || "—", p.versao || "—", botaoFora("contas:" + p.c.id, "É teste")]; }), "Nenhuma conta.")
      + tabela("Tempo por tela", ["Tela", "Tempo", "Parte do total"], Object.keys(telas).sort(function (a, b) { return telas[b] - telas[a]; }).map(function (t) {
        return [t, tempo(telas[t]), pct(telas[t], seg)]; }), "Sem tempo registrado ainda.")
      + tabela("Unidades", ["Unidade", "Pedidos no período", "Último pedido"], UNIDADES.map(function (u) {
        var meus = r.validos.filter(function (p) { return p.unidade === u; }), qt = Q.filter(function (q) { return q.p.unidade === u; }).length;
        var ult = meus.map(function (p) { return p.criadoEm; }).sort().pop();
        return [u, qt || { ruim: "0" }, data(ult)]; }), "")
      + (previstos.length ? tabela("Previstos que nunca entraram", ["E-mail"], previstos.map(function (e) { return [e]; }), "") : "")

      + "<h3>Processo de compra</h3><div class=\"kpis\">" + kpi(Q.length, "pedidos no período") + kpi(Q.filter(function (x) { return x.st === "entregue"; }).length, "concluídos")
      + kpi(dur(media(num("t1"))), "do pedido ao 1º envio (média)") + kpi(dur(media(num("t2"))), "do pedido à 1ª resposta") + kpi(dur(media(num("tf"))), "do pedido à conclusão")
      + kpi(cotados.length ? media(cotados.map(function (x) { return x.resp; })).toFixed(1).replace(".", ",") : "—", "cotações recebidas por pedido")
      + kpi(pct(cotados.filter(function (x) { return x.resp >= 3; }).length, cotados.length), "pedidos com 3 ou mais cotações")
      + kpi(Q.filter(function (x) { return x.alertas.length; }).length, "pedidos com alerta", Q.some(function (x) { return x.alertas.length; })) + "</div>"
      + tabela("Pedidos", ["Protocolo", "Unidade", "Criado", "Por", "Situação", "Responsável", "Enviado a", "Cotações", "Alertas", ""], Q.map(function (x) {
        return [x.p.protocolo, x.p.unidade, data(x.p.criadoEm), { pessoa: x.p.quem }, SITUACAO[x.st] || x.st, x.p.a.responsavel || "—", x.forn, x.resp, x.alertas.length ? { ruim: x.alertas.join("; ") } : "—", botaoFora("pedidos:" + x.p.id, "É teste")]; }), "Nenhum pedido no período.")

      + "<h3>Fornecedores e links</h3><div class=\"kpis\">" + kpi(L.length, "links criados") + kpi(pct(abertos, L.length), "abriram o link")
      + kpi(pct(respondidos, L.length), "responderam pelo link") + kpi(dur(media(L.map(function (x) { return x.t; }).filter(function (v) { return v != null; }))), "tempo até responder")
      + kpi(pct(respostas.filter(function (x) { return x.origem === "link"; }).length, respostas.length), "respostas que vieram pelo link") + "</div>"
      + tabela("Links de cotação", ["Fornecedor", "Pedido", "Criado", "Por", "Aberturas", "1ª abertura", "Respondeu", "Situação"], L.map(function (x) {
        return [x.l.fornecedor, x.l.protocolo, dataHora(x.l.criadoEm), x.l.criadoPor, x.ab ? x.ab.aberturas : "—", x.ab ? dataHora(x.ab.primeira) : "—", dataHora(x.l.respondidoEm),
          x.sit === "Respondeu" || x.sit === "Aguardando" ? x.sit : { ruim: x.sit }]; }), "Nenhum link no período.",
        "Aberturas também contam quando alguém da equipe abre o link. Antes de 14/12 não eram registradas.")

      + "<h3>Saúde técnica</h3><div class=\"kpis\">" + kpi(mb.toFixed(0) + " MB", "banco, de 500 MB", mb > 400) + kpi(resumo.docs, "documentos")
      + kpi(diasBackup == null ? "nunca" : diasBackup + " dia(s)", "desde a última cópia de segurança", diasBackup == null || diasBackup > 7)
      + kpi(erros.length, "erros de tela no período", erros.length) + "</div>"
      + tabela("Erros de tela", ["Quando", "Quem", "Mensagem"], erros.slice(0, 30).map(function (x) { return [dataHora(x.e.em), { pessoa: x.q }, x.e.m]; }), "Nenhum erro registrado.")
      + (excluidos.length ? tabela("Fora da contagem (teste)", ["Nome ou protocolo", "Tipo", ""], excluidos, "") : "")
      + '<span class="hint">Tráfego de saída e logs ficam no <a href="https://supabase.com/dashboard/project/cmvhbcmolvolxoperdin" target="_blank" rel="noopener">painel do Supabase</a>.</span>';

    $("#acPeriodo").onchange = function (e) { periodo = Number(e.target.value); desenhar(); };
    $("#acAtualizar").onclick = carregar;
    $("#acCsv").onclick = csv;
    sec.querySelectorAll("[data-fora]").forEach(function (b) { b.onclick = function () { alternar(b); }; });
  }

  // marca ou desmarca como teste (fica gravado em config/acompanhamento)
  async function alternar(b) {
    var k = b.dataset.fora.split(":")[0], id = b.dataset.fora.slice(k.length + 1), i = fora[k].indexOf(id);
    var novo = Object.assign({}, fora); novo[k] = i < 0 ? fora[k].concat(id) : fora[k].filter(function (x) { return x !== id; });
    b.disabled = true;
    try { await db.doc("config/acompanhamento").set(novo); fora = novo; desenhar(); }
    catch (e) { b.disabled = false; b.textContent = "Não salvou"; }
  }

  // todas as tabelas da tela num arquivo só (abre no Excel)
  async function csv() {
    var cel = function (t, pessoa) { if (pessoa) t = reais[t] || t; if (/^[=+\-@]/.test(t)) t = "'" + t; return '"' + t.replace(/"/g, '""') + '"'; };
    var linhas = [];
    sec.querySelectorAll(".panel").forEach(function (p) {
      var t = p.querySelector("table"); if (!t) return;
      linhas.push(cel(p.querySelector("h3").textContent));
      t.querySelectorAll("tr").forEach(function (tr) { linhas.push(Array.from(tr.children).filter(function (c) { return !c.querySelector("button") && c.textContent; }).map(function (c) { return cel(c.textContent, c.hasAttribute("data-pessoa")); }).join(";")); });
      linhas.push("");
    });
    var d = await C.use("downloads");
    await d.save({ filename: "acompanhamento-compras-" + dia() + ".csv", data: "﻿" + linhas.join("\r\n") });
  }
})();
