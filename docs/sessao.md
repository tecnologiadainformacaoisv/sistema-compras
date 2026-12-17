# Última sessão (17/12/2026)

> Gerado pelo comando `/registrar`. Sobrescrito a cada registro; o histórico fica no Git. Sem dados pessoais (o repositório é público): nomes, e-mails e telefones ficam na memória local.

## Estado agora
- **Produção: versão 1.10.0** (16/12/2026) em `https://compras.institutosaovicente.com.br/`, rodapé conferido em 17/12.
- Branch `master`, enviada ao GitHub até `8c6f8e1`. Os commits de documentação ficam locais.
- Banco: 16,5 MB de 500; 6 contas; **2 pedidos**: SC-20261207-JV9Q (teste) e SC-20261216-6S35 (mensal, criado na conta de solicitante usada em teste e marcado "em análise" em 16/12; prazo 28/12; não confirmado se é real).
- Backup: último OK em 16/12; próxima execução em 21/12 às 10h.

## Feito nesta sessão
- Só conferência, sem mudança de código nem de banco.
- Gravação do apelido (`ti/apelidos`) em produção confirmada (16/12).
- `docs/documentacao-tecnica.md` conferido: não cita a área `ti/` nem os apelidos.

## Decisões
- Uma conta por pessoa e uma única de TI; as contas de solicitante usadas em teste ficam.
- O Acompanhamento é para usuários reais; as contas de teste só serão marcadas "É teste" depois.
- Backup: automático no Windows e cópia manual pelo sistema, os dois toda segunda. Sem solução no Google nem banco novo até existir uma infraestrutura própria.
- Itens corrigidos depois de pedido de compra: deixar como está por um tempo.
- Todos os pedidos do mês já foram feitos (dito em 16/12); agora só se espera emergencial.

## Pendências (por prioridade)
1. 🟡 **SC-20261216-6S35:** o usuário confirmar se é teste ou real. Não apagar sem essa resposta.
2. **Pedido de teste SC-20261207-JV9Q:** apagar (33 registros na contagem de 16/12; recontar) depois que o teste terminar, com OK do usuário. Manter cadastros e certidões dos fornecedores.
3. 🟡 **Contatos dos 3 fornecedores cadastrados são de contas da equipe ou do setor.** Corrigir antes de uma cotação real (pedir à gestora).
4. 🟡 **Gestora:** endereços de entrega de CEO e Epidemiologia de Orós (desde 10/12); uma nota fiscal real de exemplo.
5. **Backup:** em 21/12 conferir `dados/backups/backup.log` e fazer a cópia manual. Restauração nunca testada no Supabase real.
6. **Tráfego do Supabase:** 2,9 de 5 GB em 16/12, ciclo até 02/01/2027; conferir no painel.
7. 💡 `docs/documentacao-tecnica.md`: incluir a área `ti/`, os apelidos e a ordem da aba Equipe.
8. 💡 Comparar `obs` dos itens (JS e SQL); desempate pela data da 1ª resposta. Conferir se os ajustes de manual de 03/12 foram todos feitos (não conferido).

## Avisos da revisão de 17/12 (só leitura, não reproduzidos; corrigir com OK)
- 🟡 `index.html` (~1068): `ti/apelidos` é regravado inteiro a partir da memória; duas edições seguidas ou duas abas podem apagar apelido. Reler antes de gravar.
- 🟡 `js/acompanhamento.js` (~103 e ~289): o apelido vai para o CSV no lugar do nome, embora a tela diga que só a TI o vê.
- 🟡 Cópia manual feita por dona que não é a TI sai sem `ti/`, `uso/` e `acesso/` e não avisa.
- 💡 `scripts/baixar-backup.py`: aplicar `.strip()` na chave vinda do ambiente (pode vazar no log) e recusar a chave antiga colada em dobro.
- 💡 LGPD: o `CLAUDE.md` e a documentação trazem identificação da TI, contra a regra do próprio projeto.

## Armadilhas
- Push: `gh auth switch -u tecnologiadainformacaoisv`, `git push`, depois `gh auth switch -u henrique-carvalho-dev`.
- Deploy do GitHub Pages leva alguns minutos; conferir o rodapé com `curl "...?x=$RANDOM"`. O número da versão vem dentro de `<b>`: buscar por `id="versao"` na linha toda.
- `js/supabase-adapter.js` está em CRLF; em scripts Python, ler com `newline=''`.
- O registro de "envio" de cotação mostra só o clique, não a entrega: conferir o e-mail do cadastro antes de afirmar quem recebeu.
- "Último login" não é o último uso (a sessão fica aberta).
- Conector Supabase do claude.ai às vezes volta para a conta pessoal: usar apenas `cmvhbcmolvolxoperdin`. Coluna do documento é `dados`.

## Não tocar / regras
- **Nunca** tocar no projeto Supabase `fgsxqiywncarflpbxxgm` (produção de outro sistema).
- LGPD: `dados/`, `_entrega-original/` e `backup-compras-*.json` nunca versionar.
- Ação destrutiva no Supabase só com confirmação. Não testar bancos ou serviços novos sem pedido.
- Subir direto após testar; atualizar versão e data no rodapé.
- Não sugerir nem lembrar o `/encerrar`.

## Como retomar
1. Perguntar se o 6S35 é real e se o teste terminou; apagar pedidos de teste só com OK.
2. Ver se a gestora mandou endereços e contatos; se sim, preencher `DADOS_NF`.
3. Em 21/12 ou depois, conferir o `backup.log`.
