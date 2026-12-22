# Compras - ISV

> Regras e estado atual. O porquê de cada decisão e o registro por versão estão em `docs/historico.md` (ler só quando precisar).

## Última sessão (lida automaticamente)

@docs/sessao.md

## O projeto

Sistema de solicitações de compras do Instituto São Vicente (ISV; Orós, Lavras da Mangabeira e sede): pedido da unidade, cotação, mapa, homologação, pedido de compra, recebimento, nota fiscal e relatório. TI responsável: Henrique. Dona do sistema: Coordenação de Suprimentos.

- **Produção: 1.10.4** (21/12/2026) em `https://compras.institutosaovicente.com.br/` (GitHub Pages).
- Página única `index.html` (HTML + CSS + JS, sem build). `js/supabase-adapter.js` implementa `window.claude.use(...)` sobre o Supabase (documentos na tabela `docs`, login por link no e-mail). `js/acompanhamento.js` é a aba da TI. `cotacao.html` e `pedido.html` são as páginas públicas do fornecedor.
- Documentação completa (regras, perfis, modelo de dados): `docs/documentacao-tecnica.md`.
- Comandos e agentes em `~/.claude/`; padrões comuns em `Desenvolvimento/shared/` e `Desenvolvimento/shared/ux/`. **Não ler as pastas de outros projetos** (`Desenvolvimento/sistemas/`) sem pedido.

## Regras de trabalho

- Ciclo: publicar → usuário manda à gestora → ela testa → retorno → corrigir. Subir direto após testar, sem perguntar.
- A cada subida, atualizar versão e data no rodapé (`<footer id="versao">`). Ao mudar um arquivo em `js/`, trocar o `?v=` da tag.
- Semantic Versioning e Conventional Commits.
- **LGPD:** repositório público. Nunca versionar `dados/`, `_entrega-original/` nem `backup-compras-*.json`; sem nomes, e-mails ou telefones em arquivos.
- Alterou manual: gerar HTML, PDF e Word juntos, sem perguntar.
- Testes: harness com banco em memória em 127.0.0.1. A bateria SQL em transação desfeita foi recusada: não repetir sem pedir.

## Supabase

- Projeto `cmvhbcmolvolxoperdin` (org ISV Summit, plano gratuito). **Nunca tocar** no `fgsxqiywncarflpbxxgm` (outro sistema em produção). O conector às vezes volta para a conta pessoal (aparece só "LLMSync").
- Migrations em `supabase/migrations/`. Ação destrutiva só com confirmação.
- `cot_*` e `pc_abrir` são públicas de propósito (link do fornecedor). `cot_abrir`/`pc_abrir` embrulham `*_dados`: **alterar o retorno do link só nas funções `*_dados`**.
- Limites: 500 MB de banco (anexos em base64), 5 GB/mês de tráfego (compartilhado na organização; telas de assistente consultam a cada 20 s), pausa após 7 dias parado.
- Acesso: `@institutosaovicente.com.br`, qualquer `@gmail.com` e a lista `public.convites`. Níveis: `interact` (solicitante), `admin` (assistente), `owner` (dona).
- No painel (fora do Git): URL Configuration e SMTP do Titan.

## Regras de negócio que não mudar sem a gestora

- Mínimo de 3 fornecedores, com exceção justificada. Acima do menor preço não trava.
- Prazo interno: 7 dias úteis (emergencial 2). Link de cotação: 3 dias úteis; copiar ou enviar renova, nunca encurta.
- Certidões: emissão no mês, conferidas só na compra (sem aviso na nota fiscal). A trava vale no navegador. "Lançar à mão" sem PDF continua.
- Fornecedor confiável: libera negativa vencida ou de mês anterior (as 5 lançadas), com motivo, até o fim do mês. Nunca libera CNPJ diferente, impedido, positiva ou não anexada.
- Nota fiscal: PDF com texto, assinatura gov.br íntegra, CNPJ do fornecedor e soma até o total do pedido de compra. Uma nota aceita por fornecedor basta, mesmo abaixo do total.
- Concluir só com a entrega conferida e sem divergência; "Preciso do que faltou" não impede.
- Observação da NF e endereço por unidade: `DADOS_NF` no `index.html`. Faltam os endereços do CEO e da Epidemiologia de Orós.

## Backup

- Automático: tarefa do Windows "Backup Compras ISV" (segunda, 10h) roda `scripts/baixar-backup.py`; conferir `dados/backups/backup.log`. A chave secreta fica cifrada em `%LOCALAPPDATA%\compras-isv`; nunca em arquivo, chat ou linha de comando.
- Regra de 21/12: o automático basta toda segunda. A cópia manual (aba Equipe, só donas) só quando o `backup.log` mostrar falha. Uma vez por mês, levar uma cópia para fora do computador (destino: subpasta "Backups Compras" dentro da pasta TI da Área de Trabalho, no mesmo computador; não propor Google). Restauração: `scripts/restaurar-backup.py` (só confere; `--aplicar` grava). Nunca testada no Supabase real.

## Manuais

Fontes em `docs/manuais/fonte/`; `gerar.py` (PDF) e `gerar_docx.py` (Word, Python 3.12; sobrescreve edições feitas no Word). Contatos vêm de `dados/contatos-assistentes.csv`: PDF e Word do fornecedor ficam no `.gitignore`.

## Pendências que duram

- Gestora: os dois endereços de Orós e uma nota fiscal real de exemplo (conferir contrato na nota).
- 💤 Adiado: itens corrigidos depois de pedido de compra, exceção de teto ou recebimento continuam valendo.
- 🟡 O mapa aberto não se redesenha quando outro usuário muda o fornecedor (de propósito: apagaria texto em digitação).
- 🔭 **Escalonamento (em avaliação, decisão da diretoria; sem prazo):** liberar para outros municípios. Nada feito. Plano combinado em 21/12: ver memória `escalonamento-municipios`. Resumo: Supabase Pro em organização própria; anexos no Storage; tempo real no lugar da consulta a cada 20 s; ambiente de teste separado; dados separados por município (RLS), acesso só por convite, limite nos links públicos do fornecedor, auditoria externa; piloto com um município. Domínio: `compras.` já é CNAME do GitHub Pages (oficial), sem migrar; só mudar se o repositório virar privado.
- 💡 Comparar `obs` dos itens (JS e SQL); desempate pela data da 1ª resposta.
