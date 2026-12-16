# Histórico do projeto (cópia do CLAUDE.md em 16/12/2026)

> Não é carregado automaticamente. Consultar quando precisar saber por que algo foi feito. As regras que valem hoje estão no CLAUDE.md.

## Última sessão (lida automaticamente)

> Atualizada pelo comando `/registrar` (em `~/.claude/commands/`). Leia antes de qualquer tarefa.

(ver docs/sessao.md)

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
├── scripts/restaurar-backup.py ← restaura um backup baixado pelo botão da aba Equipe
├── CNAME                   ← compras.institutosaovicente.com.br (GitHub Pages, publicado em 2026-11-16)
├── docs/
│   ├── documentacao-tecnica.md
│   ├── LEIA-ME-pacote.md   ← leia-me original do pacote de entrega
│   ├── manuais/            ← Solicitante e Assistente 4.0 (pdf); Fornecedor 1.2 (pdf local, fora do Git); fonte/
│   ├── exemplos/           ← cotação, mapa (xlsx) e pedido de compra (pdf)
│   └── referencias/        ← telas, esboço do Kanban, versão retirada (link do fornecedor)
├── libs/                   ← supabase.min.js (usada) + demais bibliotecas do pacote (a página ainda usa CDN para elas)
├── dados/                  ← GITIGNORED: banco exportado, anexos reais, lista de usuários
└── _entrega-original/      ← GITIGNORED: zip e arquivos como chegaram da desenvolvedora
```

---

## Retomar daqui (atualizado em 2026-12-14)

O estado atual, as pendências por prioridade e as armadilhas ficam em `docs/sessao.md` (acima). Aqui ficam só as regras e os achados que duram mais que uma sessão.

**Produção: 1.9.4.** Ciclo de trabalho: publicar → usuário manda à gestora → ela testa → o retorno é repassado → corrigir. Subir direto após testar (sem perguntar) e atualizar versão/data no rodapé.

### Achados técnicos em aberto (revisões de 30/11 e 01/12)
- Resolvido (1.8.3): "Copiar mensagem" também renova o prazo do link; a renovação nunca encurta. O botão de copiar em "Links de cotação" não renova.
- 💤 Adiado (14/12, manter por um tempo): itens corrigidos depois de pedido de compra, exceção de teto ou lista de recebimento: esses registros antigos continuam valendo.
- 🟡 O mapa aberto não se redesenha quando outro usuário muda o fornecedor (não corrigido de propósito: redesenhar apagaria texto em digitação; o clique no pedido de compra já confere o estado atual).
- 🟡 "Lançar à mão" nas 5 certidões sem PDF libera o pedido de compra (o PDF só é exigido para fornecedor confiável).
- 💡 Comparar `obs` dos itens (JS e SQL); desempate pela data da 1ª resposta. Resolvidos: especificação na planilha do fornecedor e aviso de fornecedor repetido (1.9.3); "Responder até" já coincide com o link desde a 1.8.3.
- 💡 Tempo real filtra por coluna gerada (`parent`): se o evento não chegar, a resposta aparece pela consulta de 20 s.
- Já resolvido (1.7.3, revisão do dia): `gravarForn` aborta se a releitura falhar; backup em páginas de 40 documentos; registrar a data do backup falhando não diz mais que a cópia falhou; o script de restauração só aceita o projeto Compras por https (ou 127.0.0.1 em teste), bloqueia o projeto do outro sistema e envia no máximo ~5 MB por vez.
- Já resolvido (1.7.2): desempate pelo frete só entre os de menor prazo; `libUI.retirar` zera ao fechar pedido/mapa; a opção de exceções só redesenha quando muda; aviso do "Conferir" diz quando nenhum preço foi mantido.
- Já resolvido (1.6.2): `gravarForn` relê o documento antes de gravar (histórico calculado sobre o atual); reenvio de correção grava `andamento` antes de `status/`.
- Já resolvido (0.5.4, migration 006): preço antigo em item novo. Respostas e escolha de vencedores gravam `itensCotados`; o que não bate com os itens atuais sai da comparação (compara produto, unidade e quantidade; `obs` não).

### Fornecedor confiável (0.6.0, 30/11)
Libera o pedido de compra com certidão negativa vencida ou de mês anterior (as 5 precisam estar lançadas). Quem libera: assistente ou gestão; motivo obrigatório; vale até o fim do mês corrente. Gravado em `fornecedor.liberacao` (histórico em `liberacoesAnteriores`); o envio do pedido de compra guarda a exceção usada. Donas têm o botão que suspende todas (`config/excecoes`). Nunca libera: CNPJ diferente, fornecedor impedido, certidão positiva ou não anexada. Gestora confirmou por áudio (30/11) que a regra de emissão no mês continua.
- **Confirmado (01/12):** quem tem a de novembro válida e em dezembro só consegue com débito pode ser liberado, como exceção. Funciona mantendo a de novembro lançada; anexar a positiva por cima bloqueia.
- ⚠️ **Virada do mês:** certidão de mês anterior não entra mais no cadastro. Fornecedor sem as 5 certidões com PDF lançadas no mês anterior não pode ser liberado como confiável no mês seguinte. Gestora (10/12): emissão é mensal, e as que vencem antes de 30 dias são atualizadas quando necessário; a regra atual atende.
- **Decidido (30/11):** certidões são conferidas **somente na compra** (fluxo do setor; a conferência do pagamento é de fora). Não criar aviso ao receber a nota fiscal.
- A trava de certidões (e a liberação) vale no navegador, não no banco, como antes.
- A partir de 01/12, CNDs emitidas em novembro viram "Atualizar" e **bloqueiam o pedido de compra**.

### Decisões da gestora (aplicadas na 0.6.4, 01/12) — pontos em aberto daqui respondidos em 10/12 (abaixo)
- Link de cotação vale **3 dias úteis** em todo pedido, inclusive emergencial. O quadro de prazos do pedido segue com 2 dias úteis para o emergencial (1 cotação + 1 entrega): confirmar se muda.
- **Concluir** só com a entrega conferida pela unidade. Aplicado exigindo também nenhuma divergência: confirmar esse caso.
- Acima do menor preço: não travar, o motivo é opcional. Mínimo de 3 fornecedores: o manual cita e o sistema não trava (sem resposta dela).
- Colunas "Em análise" e "Aprovada": nenhuma ação coloca pedido nelas (vazias no quadro). Perguntar se somem ou voltam a ser marcadas.
- Contatos no manual: nome, e-mail e telefone de cada assistente; o e-mail geral do instituto é o do rodapé do timbrado e o Setor de Compras é compras@. O manual traz os três.
- Timbrado novo: `docs/manuais/fonte/timbrado.png`. O rodapé dele traz o e-mail geral do instituto, diferente do compras@ citado no texto.
- Nome do sistema: **Compras - ISV** (a pedido; o antigo saiu).

### Decisões da gestora (10/12, aplicadas na 1.8.0)
- Quadro: mantém **Em análise** (o pedido entra nela quando o assistente o abre pela primeira vez); **Aprovada** saiu (registro antigo "aprovada" vale como Em análise). Incorreto é devolvido; ok segue para cotação.
- Emergencial: 2 dias no quadro. Mínimo de **3 fornecedores**: trava, com exceção justificada (motivo gravado em `cotacoes/{pedido}.motivoMinimo`).
- "Lançar à mão" sem PDF: continua como está. Certidões: emissão mensal; as que vencem antes de 30 dias, atualizar quando necessário (sem mudança no sistema).
- "Preciso do que faltou" **não** impede Concluir. Solicitante fala com o e-mail do assistente que está cotando (manual atualizado).
- Observação da NF (1.8.1 e 1.8.2): o pedido de compra traz número do pedido, contrato e endereço de entrega por unidade (`DADOS_NF` no `index.html`). NIA e NAIA usam o texto da UBS de Lavras; Hospital de Lavras e ISV não têm contrato; o contrato de Orós vale para todos os equipamentos de Orós. Falta só o endereço do CEO e da Epidemiologia de Orós.

### Acompanhamento de uso (1.9.0, 14/12)
Aba **Acompanhamento** só para a conta da TI (`js/acompanhamento.js`; o banco decide por `eh_ti()`, migration 011). O uso da TI não é contado; contas e pedidos de teste ficam fora pela lista `config/acompanhamento` (botão "É teste" na aba); a gestora está ciente do monitoramento. O mesmo arquivo registra, para os demais, tempo ativo, telas e erros em `uso/{uid}/dias/{data}`; aberturas de link ficam em `acesso/{código}`. `cot_abrir`/`pc_abrir` agora embrulham `*_dados`: **alterar o retorno do link só nas funções `*_dados`**. Ao mudar o arquivo, trocar o `?v=` na tag.

### Manuais
- Fontes HTML em `docs/manuais/fonte/`. `python docs/manuais/fonte/gerar.py` gera os três PDFs no timbrado (Chrome headless). `python docs/manuais/fonte/gerar_docx.py` gera os três em Word (precisa `pip install python-docx`) e **sobrescreve edições feitas à mão no Word**. Regra (14/12): **toda alteração de manual gera HTML, PDF e Word juntos, sem perguntar** (o `python-docx` está no Python 3.12).
- Contatos dos assistentes vêm de `dados/contatos-assistentes.csv` (dados pessoais): **o PDF e o Word do fornecedor ficam em `docs/manuais/`, no `.gitignore`, nunca versionar.**
- Atualizar os manuais quando o fluxo mudar. Eles não citam exigência de e-mail institucional (pedido do usuário).

### Backup (1.7.0, 09/12)
Aba Equipe (só donas): botão **Baixar cópia dos dados** (`db.exportar` no adaptador) gera `backup-compras-isv-AAAA-MM-DD.json` com todos os documentos e a lista de perfis; grava `config/backup` (data, quem, total) e avisa em vermelho se passar de 7 dias. **Conferir um arquivo de backup** compara o arquivo com o banco (somente leitura). Restauração: `scripts/restaurar-backup.py arquivo.json` (padrão: só confere; `--aplicar` grava por upsert, nunca apaga; precisa da chave service_role em `SUPABASE_SERVICE_KEY`, nunca em arquivo). A restauração real no Supabase não foi executada, só contra servidor simulado. Os arquivos `backup-compras-*.json` estão no `.gitignore` (LGPD). O script do adaptador leva `?v=` na tag: **trocar o número a cada mudança em `js/supabase-adapter.js`**, senão o navegador usa a cópia antiga.

**Automático (16/12):** tarefa do Windows "Backup Compras ISV" no computador da TI (segunda, 10h; se estiver desligado, roda ao ligar) executa `scripts/baixar-backup.py`, grava `dados/backups/*-auto.json` e registra em `backup.log`. A chave secreta fica cifrada (DPAPI) em `%LOCALAPPDATA%\compras-isv`, gravada pelo usuário com `--guardar-chave`.

### Alertas operacionais
- Supabase gratuito: sem backup diário e pausa após 7 dias parado. Limite de e-mails de login: 100/h; verificações de link: 30 a cada 5 min por rede. Banco gratuito: 500 MB; anexos em base64 no banco (1 a 3 MB por pedido, estimado).
- Tráfego de saída (5 GB/mês): cada aba de assistente/dona refaz a consulta de ~10 coleções a cada 20 s (`pollMs` em `js/supabase-adapter.js`). Critério de decisão em `docs/sessao.md`.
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
- **Acesso (desde 07/12/2026, migration 008):** entram `@institutosaovicente.com.br`, qualquer `@gmail.com` (decisão do Setor, para não depender de liberação) e os listados em `public.convites` (necessário para os demais domínios). `convites` é também a lista de pessoas previstas: a aba Equipe marca "Fora da lista" quem é de fora do instituto e não está nela (`perfis_fora_da_lista()`, só donas). Níveis: `interact` (solicitante, padrão), `admin` (assistente/gestão: a aba Equipe promove e rebaixa sozinha), `owner` (dona). Donas (`owner`) liberadas na tabela `public.convites`: o e-mail de uso da gestora (Gmail interno; não registrar aqui, o repositório é público) e `tecnologiadainformacao@` (acesso de desenvolvedor). A conta `compras@` (só caixa de envio do SMTP) teve o acesso e o convite removidos em 16/12/2026. O convite antigo `gerente.compras@` foi abandonado: remover da tabela se ainda constar.
- **Ajustes de permissão em relação à documentação (seção 3.1):** o solicitante grava `status/{self}` e o `andamento` do próprio pedido (a conferência muda a situação pelo navegador dele); cada pessoa grava o próprio `pessoas/{self}`. Detalhes em `supabase/migrations/`.
- **Configuração no painel do Supabase (não versionável):** Authentication > URL Configuration (Site URL e Redirect URL = `https://compras.institutosaovicente.com.br`) e Authentication > Emails > SMTP (e-mail de envio do Titan). Sem SMTP próprio, o Supabase só entrega e-mails para membros da organização e com limite baixo.
- **Ajustes pedidos pela gestora (fase 3, 2026-11-23):**
  - Feito: cadastro do fornecedor na ordem dela (Razão social, fantasia, CNPJ, contato, pagamento, endereço, banco, PIX; sem regime/inscrição; sem "Buscar dados": os dados vêm do cartão CNPJ em PDF; link da consulta na Receita); seções do pedido reordenadas; botões de baixar/anexar em azul (`.btn.azul`); bloco de saldos logo abaixo do gráfico (edição só para donas, já era assim).
  - Feito (0.4.0): "Atualizar situação" virou "Devolver ou cancelar"; etapas do processo com botão Concluir; PDF paisagem do mapa.
- **Link de cotação do fornecedor (0.5.0, 2026-11-27):** `cotacao.html#<código>`, sem login, vale 3 dias úteis, permite reenvio, exige PDF timbrado; a resposta entra sozinha no mapa (`respostas/link-<fid>`). O visitante anônimo não lê tabelas: só chama `cot_abrir`, `cot_anexo` e `cot_enviar` (migration 004), que são públicas de propósito (aviso do linter é esperado). Links ficam em `data/suprimentos/links/<código>`.
- Migration 005 (travas do link) aplicada em 30/11.
- **Certidões pelo link (1.1.0, migration 009):** o fornecedor anexa as 5 CNDs (opcional, 5 MB cada); ficam em `data/suprimentos/certrecebidas/<fid>`. Desde a 1.3.0 **entram sozinhas** no cadastro quando o navegador de um assistente lê o PDF e tudo confere (tipo, CNPJ, mês atual, válida, negativa, não mais antiga que a do cadastro); senão ficam para Conferir. Qualquer lançamento manual tira a recebida da fila: vale a última (`cot_certidao` é pública, como as demais `cot_*`).
- **Link do pedido de compra (1.2.0, migration 010):** a mensagem ao fornecedor leva `pedido.html#<código>` (sem login, 90 dias; recusa pedido cancelado). O PDF é gravado em `data/suprimentos/pclinks/` ao clicar em WhatsApp, e-mail, copiar, registrar ou baixar; `pc_abrir` é pública de propósito. O texto de observação da NF por unidade entrou na 1.8.1. Manual do Assistente já cita o link do pedido (09/12).
- **Tema (1.4.0):** botão Tema no topo abre modal Automático/Claro/Escuro (padrão do AILA); salvo em `localStorage.compras_tema` e aplicado antes da pintura. As páginas do fornecedor não têm o seletor.
- **Trava da nota fiscal (1.5.0, 08/12):** a unidade não digita mais o número. Só PDF com assinatura gov.br íntegra (arquivo não alterado depois de assinado), com texto (escaneada não passa), CNPJ emitente igual ao do fornecedor e soma das notas até o total do pedido de compra dele; várias notas por fornecedor. Nota barrada fica guardada e não conta; assistente/gestão libera com justificativa. Conferido no navegador (não consulta o ITI nem a cadeia do certificado, nem a autenticidade na SEFAZ). Listas de recebimento liberadas antes da 1.5.0 não têm CNPJ/total: só valem assinatura e texto. Pendente: conferir o contrato na nota (adiado; precisa de nota real de exemplo).
- **Decidido (08/12):** a prestação de contas fica OK com uma nota aceita por fornecedor, mesmo que a soma fique abaixo do pedido de compra. Não criar essa trava. Fluxo completo testado em produção no mesmo dia, sem erro (a aceitação de nota assinada só no ambiente simulado).
- **Conferência por perguntas (1.6.0, 08/12, pedido da gestora por áudio):** cada item é "Chegou tudo certo" ou "Faltou ou veio com problema". Quem aceita menos marca "está bom assim" (`ok="S"`, não gera nada, não é divergência); só "Preciso do que faltou" (`ok="N"`) gera a nova solicitação; "ainda vai chegar" deixa o item em aberto. A leitura automática dos itens da nota foi proposta e **não** foi feita. Manual do Solicitante já descreve as perguntas (09/12). Desde a 1.8.0, item com "Preciso do que faltou" não impede Concluir o pedido original; se a unidade gerar o pedido do que faltou e depois aceitar, o pedido gerado continua (o Setor cancela).
- **Prazo interno (1.1.0):** Mensal, Quinzenal e Semanal = 7 dias úteis (4 cotação + 3 entrega); pedidos antigos mantêm o prazo gravado. O link do fornecedor segue em 3 dias úteis. Manuais do Solicitante e do Assistente atualizados em HTML, PDF e Word em 09/12.
- **Pendências:** nova exportação de dados no dia da virada (importar `banco-completo.json` exige mapear os ids antigos para os novos usuários); anexos continuam em base64 dentro do banco (migrar para Storage se o volume crescer); leitura com IA exigiria função no servidor + chave da API.

---

## Padrões de desenvolvimento

- Versionamento: **Semantic Versioning**; 1.0.0 desde 01/12/2026 (uso real). A versão aparece no rodapé da página (`<footer id="versao">` no `index.html`): **atualizar versão e data a cada subida** (1.9.4 em 2026-12-16).
- Commits no padrão **Conventional Commits** (`feat:`, `fix:`, `chore:`, `docs:`, `refactor:`).
- **LGPD:** `dados/` tem nomes, CNPJs, certidões e notas fiscais reais. Nunca versionar nem publicar. O repositório no GitHub é público.

---

## Contexto organizacional

- **Organização:** Instituto São Vicente (ISV)
- **Responsável de TI:** Henrique (TI — ISV)
- **Dona do sistema (claude.ai):** Coordenação de Suprimentos
- **Municípios:** Orós, Lavras da Mangabeira e ISV (sede)
