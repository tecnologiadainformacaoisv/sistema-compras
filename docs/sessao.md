# Última sessão (registrada em 09/12/2026)

> Gerado pelo comando `/registrar`. Sobrescrito a cada registro; o histórico fica no Git. Sem dados pessoais (o repositório é público): nomes, e-mails e telefones ficam na memória local.

## Estado agora
- **Produção: versão 1.6.1** (08/12/2026) em `https://compras.institutosaovicente.com.br/`, conferida no site em 09/12.
- Branch `master`, árvore limpa antes deste registro, nenhum commit por enviar. Último commit: `25f90d1 docs: decisao sobre notas abaixo do total e teste em producao de 08/12`. Este arquivo e o ajuste no `CLAUDE.md` ficam **sem commit**.
- Sessão de 09/12 foi só abertura do dia (`/bom`): nenhum código mudou.
- Banco: **não verificado em 09/12**. O conector do Supabase respondeu "sem permissão" (provável volta à conta pessoal). Último dado conhecido (03/12): 13 MB, 6 documentos, 4 usuários.

## Feito (07 e 08/12, vindo do Git)
- 1.0.2 a 1.0.3: Gmail liberado no acesso (migration 008), aba Equipe marca "Fora da lista", link de acesso volta ao endereço oficial.
- 1.1.0 a 1.3.0: fornecedor envia as 5 CNDs pelo link (migration 009); certidão entra sozinha quando tudo confere; prazo interno de 7 dias úteis (mensal, quinzenal, semanal).
- 1.2.0: link do PDF do pedido de compra para o fornecedor (migration 010).
- 1.4.0 a 1.4.1: modal de tema (automático, claro, escuro).
- 1.5.0: trava da nota fiscal (assinatura gov.br, CNPJ e valor).
- 1.6.0 a 1.6.1: conferência do recebimento em perguntas; correções de leitor de PDF, pedido dos faltantes e link do fornecedor.
- 08/12: fluxo completo testado em produção sem erro.

## Decisões
- Prestação de contas fica OK com uma nota aceita por fornecedor, mesmo abaixo do total do pedido de compra (não criar trava).
- Subir direto após testar; atualizar versão e data no rodapé a cada subida. Não vale para ação destrutiva no Supabase.
- Esperar uso real antes de mexer no `pollMs` (critério: ~1 GB/dia de saída ou banco perto de 150 MB, então subir para 2 a 3 min com o canal conectado).
- Manuais não citam a regra do e-mail institucional. Word editado à mão: não rodar `gerar_docx.py` sem avisar.

## Pendências (por prioridade)
1. **Corrigir uso simultâneo** (eu): `gravarForn` (`index.html:1356`) regrava o documento inteiro com a cópia da tela; reler antes de gravar (usos nas linhas ~1374, 1377, 1399, 1410, 2018, 2021). Também: reenvio de correção deve gravar `andamento` antes de `status/`.
2. **Backup** (usuário decide): Supabase gratuito não tem. Opções: botão para as donas baixarem cópia (com teste de restauração) ou plano Pro. Aguardando há mais de 6 dias.
3. **Testar login de solicitante e assistente** (nunca testado): usar o Gmail de teste da memória.
4. **Manuais defasados** (usuário decide onde aplicar, Word à mão ou HTML por mim): Solicitante ainda descreve a tabela antiga de conferência (mudou na 1.6.0) e o prazo antigo; Assistente ainda manda anexar o PDF do pedido de compra; mais os 5 ajustes de texto de 03/12 (item "Não" sem quantidade; "Recebido com pendência"; certidão "Pendente" bloqueia; lista de confiáveis visível a todo assistente; quando o link recusa resposta). Os .docx nunca foram abertos no Word.
5. **Aguardam resposta da gestora** (sem retorno registrado desde 08/12): colunas "Em análise" e "Aprovada" (remover ou voltar a marcar); prazo do emergencial (2 x 3 dias); mínimo de 3 fornecedores; "Lançar à mão" sem PDF; virada do mês das certidões; item com "Preciso do que faltou" impede Concluir?; texto da observação da NF por município (destrava conferência de contrato/faturamento).
6. Confirmar o estado do banco quando o conector voltar à conta certa (`cmvhbcmolvolxoperdin`): tamanho, última gravação, usuários, alertas de segurança. Olhar Settings > Usage no painel (tráfego).
7. Convite antigo `gerente.compras@` ainda na migration 001 (pública) e possivelmente na tabela `convites`: o usuário remove no SQL Editor.
8. Texto da tela de login ainda diz "e-mail institucional" (suavizar, já que o Gmail entra).
9. Divergência de e-mail: rodapé do timbrado (geral) x compras@ nos manuais.
10. Os 🟡 e 💡 de revisão técnica listados no `CLAUDE.md` seguem abertos.

## Armadilhas
- Push: `gh auth switch -u tecnologiadainformacaoisv`, `git push`, depois `gh auth switch -u henrique-carvalho-dev`. Commits com `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.
- Arquivos do projeto têm CRLF: usar edição que respeite as quebras de linha.
- Heredoc no Bash colapsa barras invertidas. No Windows, `/tmp` não é `C:/tmp`.
- PDF e Word do fornecedor ficam em `docs/manuais/` no `.gitignore` (têm contatos). `gerar.py` e `gerar_docx.py` precisam de `dados/contatos-assistentes.csv`.
- Conector Supabase do claude.ai às vezes volta para a conta pessoal (erro de permissão ou só "LLMSync"): usar apenas `cmvhbcmolvolxoperdin`. Coluna do documento é `dados`; `pg_size_pretty` pede cast para bigint.
- Testes locais: harness com stub de banco na pasta de rascunho (some entre sessões). Teste em produção pelo Chrome exige dados marcados TESTE e limpeza depois.
- Tráfego se mede no painel do Supabase; o conector não mostra uso.

## Não tocar / regras
- **Nunca** tocar no projeto Supabase `fgsxqiywncarflpbxxgm` (produção de outro sistema, mesma organização).
- LGPD: `dados/` e `_entrega-original/` nunca versionar. Repositório público: sem nomes, e-mails ou telefones.
- Não ler as pastas dos outros projetos (`projeto-*`, `pessoal-*`) sem pedido.
- Não repetir a bateria SQL em transação desfeita sem pedir. Ação destrutiva no Supabase só com confirmação.

## Como retomar
1. Ver se a gestora mandou retorno; tratar por gravidade.
2. Corrigir `gravarForn` e o reenvio de correção (pendência 1), testar e subir como 1.6.2.
3. Perguntar ao usuário: decisão do backup e quando fazer o teste de login com o Gmail de teste.
