# Última sessão (16/12/2026)

> Gerado pelo comando `/registrar`. Sobrescrito a cada registro; o histórico fica no Git. Sem dados pessoais (o repositório é público): nomes, e-mails e telefones ficam na memória local.

## Estado agora
- **Produção: versão 1.10.0** (16/12/2026) em `https://compras.institutosaovicente.com.br/`, conferida no rodapé.
- Branch `master`, enviada ao GitHub até `8c6f8e1`. O commit de documentação deste registro fica local.
- Banco: 6 contas; 1 pedido no sistema (de teste, SC-20261207-JV9Q). Um assistente começou a testar como solicitante na tarde de 16/12.

## Feito nesta sessão
- **1.9.3 e 1.9.4:** especificação na planilha do fornecedor, aviso de fornecedor repetido no mapa, manual do Assistente; chave pública antiga trocada pela publishable.
- **Backup automático:** `scripts/baixar-backup.py` na tarefa semanal do Windows (segunda, 10h).
- **1.10.0:** aba Equipe agrupada por Gestão, Assistentes e Solicitantes; apelidos que só a TI vê e edita (`ti/apelidos`), usados também no Acompanhamento. Migration `supabase/migrations/20261216_012_apelidos_ti.sql` aplicada.
- **Contas:** excluídas 3 sem uso (com cópia de segurança antes) e incluído um convite de solicitante para tirar a etiqueta "Fora da lista".
- **Teste:** a aba Equipe foi testada com `window.claude` falso no Chrome headless (`file://`), com e sem TI. A gravação do apelido em produção ainda não foi confirmada.

## Decisões
- Uma conta por pessoa e uma única de TI; as contas de solicitante usadas em teste ficam.
- O Acompanhamento é para usuários reais; as contas de teste só serão marcadas "É teste" depois.
- Backup: automático no Windows e cópia manual pelo sistema, os dois toda segunda. Sem solução no Google nem banco novo até existir uma infraestrutura própria.
- Itens corrigidos depois de pedido de compra: deixar como está por um tempo.
- Todos os pedidos do mês já foram feitos; agora só se espera emergencial.

## Pendências (por prioridade)
1. **Pedido de teste SC-20261207-JV9Q:** apagar (33 registros) depois que o teste terminar, com OK do usuário. Manter cadastros e certidões dos fornecedores.
2. 🟡 **Contatos dos 3 fornecedores cadastrados são de contas da equipe.** Corrigir antes de um pedido real (pedir à gestora).
3. **Gestora:** endereços de entrega de CEO e Epidemiologia de Orós; uma nota fiscal real de exemplo.
4. **Backup:** em 21/12 conferir `dados/backups/backup.log` (primeira segunda da tarefa) e fazer a cópia manual. Restauração nunca testada no Supabase real.
5. `docs/documentacao-tecnica.md`: conferir se cita a área `ti/` e a ordem da aba Equipe.
6. 💡 Comparar `obs` dos itens (JS e SQL); desempate pela data da 1ª resposta. Conferir se os ajustes de manual de 03/12 foram todos feitos.

## Armadilhas
- Push: `gh auth switch -u tecnologiadainformacaoisv`, `git push`, depois `gh auth switch -u henrique-carvalho-dev`.
- Deploy do GitHub Pages leva alguns minutos; conferir o rodapé com `curl "...?x=$RANDOM"`.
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
1. Perguntar se o teste terminou; se sim, apagar o pedido de teste com OK.
2. Ver se a gestora mandou os endereços; se sim, preencher `DADOS_NF`.
3. Se for segunda ou depois de 21/12, conferir o `backup.log`.
