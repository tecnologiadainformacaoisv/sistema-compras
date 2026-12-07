-- O fornecedor pode enviar as certidões (CNDs) pelo link de cotação. Elas NÃO entram no cadastro:
-- ficam em data/suprimentos/certrecebidas/<fid> até a equipe conferir e salvar (ou descartar).
-- O PDF sobe pelo mesmo cot_anexo da proposta; esta função só confere e registra.
create or replace function public.cot_certidao(p_token text, p_tipo text, p_anexo jsonb)
returns void language plpgsql security definer set search_path = public as $$
declare
  l jsonb := public.cot_link(p_token);
  base text; partes int; achadas int; inicio text; caminho text; ant text;
begin
  if p_tipo is null or p_tipo not in ('federal','trabalhista','fgts','estadual','municipal') then
    raise exception 'Tipo de certidão inválido.';
  end if;
  if coalesce(p_anexo->>'envio','') !~ '^[a-f0-9]{16}$' or coalesce(p_anexo->>'partes','') !~ '^[0-9]{1,2}$' then
    raise exception 'Anexo inválido.';
  end if;
  partes := (p_anexo->>'partes')::int;
  if partes < 1 or partes > 40 then raise exception 'Certidão muito grande (máx. 5 MB).'; end if;
  base := 'data/suprimentos/cotacoes/' || (l->>'pid') || '/anexos/link-' || (l->>'fid') || '-' || (p_anexo->>'envio');
  select count(*) into achadas from public.docs
   where path in (select base || '/partes/' || g from generate_series(0, partes-1) g);
  if achadas <> partes then raise exception 'O PDF não chegou completo. Anexe novamente.'; end if;
  select dados->>'b64' into inicio from public.docs where path = base || '/partes/0';
  if left(inicio, 6) <> 'JVBERi' then raise exception 'A certidão precisa ser um arquivo PDF.'; end if;

  caminho := 'data/suprimentos/certrecebidas/' || (l->>'fid');
  select dados->p_tipo->>'base' into ant from public.docs where path = caminho;
  insert into public.docs (path, dados) values (caminho, jsonb_build_object(p_tipo, jsonb_build_object(
      'nome', left(coalesce(p_anexo->>'nome','certidao.pdf'), 150), 'partes', partes, 'base', base,
      'protocolo', l->>'protocolo', 'em', to_char(now() at time zone 'utc', 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"'))))
  on conflict (path) do update set dados = docs.dados || excluded.dados, atualizado_em = now(), atualizado_por = null;
  -- reenvio do mesmo tipo: apaga o arquivo anterior ainda não conferido
  if ant is not null and ant <> base then
    delete from public.docs where starts_with(path, ant || '/partes/');
  end if;
end $$;

create or replace function public.cot_abrir(p_token text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare l jsonb := public.cot_link(p_token); r jsonb; c jsonb;
begin
  select dados into r from public.docs
   where path = 'data/suprimentos/cotacoes/' || (l->>'pid') || '/respostas/link-' || (l->>'fid');
  if public.cot_antiga(r, l->'itens') then r := null; end if;
  select jsonb_object_agg(k, v->>'nome') into c
    from public.docs d, jsonb_each(d.dados) e(k, v)
   where d.path = 'data/suprimentos/certrecebidas/' || (l->>'fid');
  return jsonb_build_object(
    'protocolo', l->'protocolo', 'fornecedor', l->'fornecedor', 'categoria', l->'categoria',
    'municipio', l->'municipio', 'tipo', l->'tipo', 'itens', l->'itens', 'expiraEm', l->'expiraEm',
    'certidoes', coalesce(c, '{}'::jsonb),
    'resposta', case when r is null then null else jsonb_build_object(
        'precos', r->'precos', 'marcas', r->'marcas', 'prazoEntrega', r->'prazoEntrega', 'validade', r->'validade',
        'pagamento', r->'pagamento', 'frete', r->'frete', 'obs', r->'obs', 'anexoNome', r->'anexo'->'nome',
        'enviadoEm', r->'em') end);
end $$;

revoke all on function public.cot_certidao(text, text, jsonb), public.cot_abrir(text) from public;
grant execute on function public.cot_certidao(text, text, jsonb), public.cot_abrir(text) to anon, authenticated;
