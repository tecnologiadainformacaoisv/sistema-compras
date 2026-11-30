# Compras ISV — ISV

> Arquivo de contexto para Claude Code. Leia este arquivo inteiro antes de qualquer tarefa.

---

## Visão geral do projeto

Sistema de solicitações de compras do Instituto São Vicente: do pedido da unidade até a prestação de contas da nota fiscal (cotação, mapa, homologação, pedido de compra, recebimento, relatório para a Controladoria).

Desenvolvido fora do setor e publicado como página (artifact) no claude.ai. **Assumido pelo setor de desenvolvimento em 2026-11-16.**

**Stack:** página única `index.html` (HTML + CSS + JS, cerca de 3.400 linhas, sem build). Bibliotecas via CDN (cópia local em `libs/`). Login, banco, downloads e leitura com IA vêm do runtime do claude.ai (`window.claude.use(...)`).

**Documentação completa:** `docs/documentacao-tecnica.md` (regras, perfis, modelo de dados, pontos de migração).

---

## Ecossistema (ISV / Desenvolvimento)

Este projeto faz parte da pasta `Desenvolvimento/`, que reúne os sistemas do
**Instituto São Vicente (ISV)**. Padrões compartilhados ficam em:

- **Comandos e agentes:** `~/.claude/` — `/atualizar`, `/encerrar`, agente `revisor`.
- **Assets/estilos/componentes comuns:** `../shared/`
- **UX/UI:** `../_ux-design/` — agente `ux-revisor` + skill `frontend-design`.
- **Referência de comandos:** `../COMANDOS-CLAUDE.md`
- **Publicar em subdomínio:** `../DOMINIO-GITHUB-PAGES.md`

> ⚠️ **NÃO ler nem indexar as pastas dos outros projetos** (`projeto-*`, `pessoal-*`)
> a menos que explicitamente solicitado.

---

## Estrutura

```
/
├── index.html              ← o sistema (original + 2 tags script + textos sem claude.ai)
├── cotacao.html            ← página pública do fornecedor (link de cotação)
├── js/supabase-adapter.js  ← substitui window.claude (login, banco, downloads)
├── supabase/migrations/    ← SQL aplicado no projeto Compras ISV (em ordem)
├── CNAME                   ← compras.institutosaovicente.com.br (GitHub Pages, publicado em 2026-11-16)
├── docs/
│   ├── documentacao-tecnica.md
│   ├── LEIA-ME-pacote.md   ← leia-me original do pacote de entrega
│   ├── manuais/            ← Solicitante e Assistente v3.1 (docx/pdf, desatualizados); Fornecedor 1.1 (pdf + fonte/)
│   ├── exemplos/           ← cotação, mapa (xlsx) e pedido de compra (pdf)
│   └── referencias/        ← telas, esboço do Kanban, versão retirada (link do fornecedor)
├── libs/                   ← supabase.min.js (usada) + demais bibliotecas do pacote (a página ainda usa CDN para elas)
├── dados/                  ← GITIGNORED: banco exportado, anexos reais, lista de usuários
└── _entrega-original/      ← GITIGNORED: zip e arquivos como chegaram da desenvolvedora
```

---

## Retomar daqui (sessão encerrada em 2026-11-30)

**Em produção: versão 0.5.3.** Implantação para uso real: **2026-12-01**, com testes práticos com fornecedores reais. Ciclo de trabalho: publicar → usuário manda à gestora → ela testa → o retorno é repassado → corrigir. Subir direto após testar (sem perguntar) e atualizar versão/data no rodapé.

### Revisão técnica de 30/11 (não corrigida; começar por aqui)
- 🔴 **Preço antigo em item novo.** Respostas são gravadas por posição. Se o pedido for devolvido e os itens mudarem, a resposta antiga (link ou manual) passa a valer sobre os itens novos, e `garantirLink` atualiza o mesmo token. Correção: gravar a assinatura dos itens na resposta (`cot_enviar` e `salvarResposta`), ignorar/marcar as divergentes. **Paliativo:** ao corrigir itens de pedido com respostas, a equipe remove as respostas antes de reenviar o link.
- 🟡 Reenvio de correção: gravar `andamento` antes de `status/` (falha parcial deixa preso em "devolvida"). Pedidos corrigidos antes da 0.5.2: reenviar a correção.
- 🟡 `gravarLink` com falha apaga o link da tela, mas ele continua ativo no banco: restaurar o anterior.
- 🟡 Link é criado/recriado a cada redesenho (inclusive pedido devolvido, comprado ou homologado, e após expirar/encerrar): criar só na troca do select.
- 🟡 Prazo do link conta da seleção; "Copiar mensagem" não renova; nunca encurtar prazo já dado.
- 🟡 Empate: o frete CIF é avaliado entre todos, não só entre os de menor prazo (código antigo, afeta quem ganha).
- 🟡 Manual do fornecedor afirma justificativa obrigatória acima do menor preço e mínimo de 3 fornecedores; o sistema não trava nenhum dos dois. Confirmar com a gestora (se mudar o texto, regerar o PDF).
- 💡 Comparar `obs` dos itens (JS e SQL); "Responder até" da planilha usar a validade do link; especificação na planilha da página do fornecedor; desempate pela data da 1ª resposta e aviso de fornecedor duplicado no mapa.

### Perguntas em aberto (o usuário vai responder na próxima sessão)
Exceção **"Fornecedor confiável"** (fornecedores-chave seguem com CND irregular; a gestora quer que as exceções acabem aos poucos):
1. Quem libera: só a gestão (donos e marca Gestão) ou qualquer assistente?
2. Validade padrão da liberação: fim do mês?
3. Certidão **positiva** (com débitos) pode ser liberada? (Sugestão: não.)

Proposta apresentada: botão no pedido de compra bloqueado ("Liberar como fornecedor confiável"), motivo obrigatório e validade, gravado no cadastro do fornecedor, selo no cadastro/mapa, registro no pedido de compra e no processo em PDF, lista de exceções no painel e um interruptor de dono "não aceitar mais exceções". Nunca liberar CNPJ diferente nem fornecedor impedido. Se não responder e pedir para seguir: gestão libera, até o fim do mês, positiva bloqueada.

Outras para confirmar com a gestora:
- Link emergencial vale **1 dia útil** (manual dela, aplicado na 0.5.3); antes ela havia dito 3.
- **Concluir** fica disponível já em "Comprada", antes da entrega: está certo?
- Contato do Setor no manual do fornecedor veio do texto dela, não verificado.

### Pendente
- Manuais do Assistente e do Solicitante **v3.2** (os v3.1 em `docs/manuais/` descrevem o claude.ai: conta Claude, arrastar cartão, "Atualizar situação", "Buscar dados", anexar planilha no envio, "Ler com o Claude", "marcar Comprada" à mão).
- Manual do Fornecedor 1.1 pronto: fonte `docs/manuais/fonte/manual-fornecedor.html` (`{{LOGO}}` = `LOGO_ISV_B64` do index.html; PDF gerado com Chrome headless `--print-to-pdf`).
- Retirar o texto "leia o orçamento dele com o Claude" do mapa.
- Não testado em produção: envio real de e-mail/WhatsApp, login de solicitante e assistente comuns, teto de saldo, anexos grandes, aparência dos PDFs.
- Apagar o convite antigo `gerente.compras@` da tabela `convites`, se ainda constar.

### Alertas operacionais
- A partir de 01/12, CNDs emitidas em novembro viram "Atualizar" e **bloqueiam o pedido de compra**.
- Supabase gratuito: sem backup diário e pausa após 7 dias parado. Limite de e-mails de login: 100/h (ajustado 30/11); verificações de link: 30 a cada 5 min por rede.
- Conector Supabase do claude.ai às vezes volta para a conta pessoal (só aparece "LLMSync"): usar apenas `cmvhbcmolvolxoperdin` (Compras); nunca o `fgsxqiywncarflpbxxgm`.
- Banco foi limpo em 30/11: restou o cadastro de um fornecedor real e 1 arquivo de certidão dele.
- Donos: gestora, superintendente (e-mail trocado em 30/11), TI e a conta institucional. E-mails na memória local, nunca no repositório.

### Testes locais
Harness: cópia do `index.html` com stub de banco em memória (scratchpad da sessão, descartável) servida por um `http.createServer` em 127.0.0.1:8099 e dirigida pelo Chrome institucional. A camada de dados tem teste com Supabase simulado. A bateria SQL em transação desfeita foi recusada pelo usuário: não repetir sem pedir.

---

## Estado atual e decisões

- **Fase 1 (2026-11-16): publicado** em `https://compras.institutosaovicente.com.br/` (GitHub Pages).
- **Fase 2 (2026-11-16): rodando fora do claude.ai.** A lógica do `index.html` **não foi alterada**. Foi adicionada uma camada de compatibilidade, `js/supabase-adapter.js`, que implementa `window.claude.use(...)` em cima do Supabase:
  - `db` → tabela `docs` (documentos por caminho, igual ao banco original) + RLS + tempo real
  - `user` → tabela `perfis` (nome, e-mail, nível) · login por **link no e-mail, sem senha**
  - `downloads` → download comum · `sample` e `assets` → `null` (leitura com IA desligada; o fluxo segue por planilha e digitação)
  - `index.html` só ganhou 2 tags `<script>` e textos que citavam o claude.ai. O original está em `_entrega-original/`.
- **Supabase:** projeto `cmvhbcmolvolxoperdin` (org ISV Summit, sa-east-1). Migrations versionadas em `supabase/migrations/`. **Nunca tocar** no projeto `fgsxqiywncarflpbxxgm` (pesquisa de satisfação dos tablets, em produção), que está na mesma organização.
- **Acesso:** só e-mails `@institutosaovicente.com.br` ou listados em `public.convites`. Níveis: `interact` (solicitante, padrão), `admin` (assistente/gestão: a aba Equipe promove e rebaixa sozinha), `owner` (dona). Donas (`owner`) liberadas na tabela `public.convites`: o e-mail de uso da gestora (Gmail interno; não registrar aqui, o repositório é público) e `tecnologiadainformacao@` (acesso de desenvolvedor). `compras@institutosaovicente.com.br` (Admin ISV) também é `owner` desde 2026-11-23: conta principal de controle institucional e de envio do SMTP. O convite antigo `gerente.compras@` foi abandonado: remover da tabela se ainda constar.
- **Ajustes de permissão em relação à documentação (seção 3.1):** o solicitante grava `status/{self}` e o `andamento` do próprio pedido (a conferência muda a situação pelo navegador dele); cada pessoa grava o próprio `pessoas/{self}`. Detalhes em `supabase/migrations/`.
- **Configuração no painel do Supabase (não versionável):** Authentication > URL Configuration (Site URL e Redirect URL = `https://compras.institutosaovicente.com.br`) e Authentication > Emails > SMTP (e-mail de envio do Titan). Sem SMTP próprio, o Supabase só entrega e-mails para membros da organização e com limite baixo.
- **Ajustes pedidos pela gestora (fase 3, 2026-11-23):**
  - Feito: cadastro do fornecedor na ordem dela (Razão social, fantasia, CNPJ, contato, pagamento, endereço, banco, PIX; sem regime/inscrição; sem "Buscar dados": os dados vêm do cartão CNPJ em PDF; link da consulta na Receita); seções do pedido reordenadas; botões de baixar/anexar em azul (`.btn.azul`); bloco de saldos logo abaixo do gráfico (edição só para donas, já era assim).
  - Feito (0.4.0): "Atualizar situação" virou "Devolver ou cancelar"; etapas do processo com botão Concluir; PDF paisagem do mapa.
- **Link de cotação do fornecedor (0.5.0, 2026-11-27):** `cotacao.html#<código>`, sem login, vale 3 dias úteis, permite reenvio, exige PDF timbrado; a resposta entra sozinha no mapa (`respostas/link-<fid>`). O visitante anônimo não lê tabelas: só chama `cot_abrir`, `cot_anexo` e `cot_enviar` (migration 004), que são públicas de propósito (aviso do linter é esperado). Links ficam em `data/suprimentos/links/<código>`.
- Migration 005 (travas do link) aplicada em 30/11.
- **Pendências:** nova exportação de dados no dia da virada (importar `banco-completo.json` exige mapear os ids antigos para os novos usuários); anexos continuam em base64 dentro do banco (migrar para Storage se o volume crescer); leitura com IA exigiria função no servidor + chave da API.

---

## Padrões de desenvolvimento

- Versionamento: **Semantic Versioning**; `MAJOR` = 0 em pré-produção. A versão aparece no rodapé da página (`<footer id="versao">` no `index.html`): **atualizar versão e data a cada subida** (0.5.3 em 2026-11-30).
- Commits no padrão **Conventional Commits** (`feat:`, `fix:`, `chore:`, `docs:`, `refactor:`).
- **LGPD:** `dados/` tem nomes, CNPJs, certidões e notas fiscais reais. Nunca versionar nem publicar. O repositório no GitHub é público.

---

## Contexto organizacional

- **Organização:** Instituto São Vicente (ISV)
- **Responsável de TI:** Henrique (TI — ISV)
- **Dona do sistema (claude.ai):** Coordenação de Suprimentos
- **Municípios:** Orós, Lavras da Mangabeira e ISV (sede)
