-- Preços são gravados por posição. Cada resposta passa a guardar a lista de itens usada (itensCotados):
--   * resposta sobre itens antigos não é devolvida ao fornecedor nem bloqueia um novo envio;
--   * envio de uma página aberta antes da mudança dos itens é recusado.

-- ---------------------------------------------------------------- internas (não chamáveis pela API)
create or replace function public.cot_chave(itens jsonb)
returns jsonb language sql immutable set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_array(coalesce(x->>'descricao',''), coalesce(x->>'unidade',''), coalesce(x->>'quantidade','')) order by o), '[]'::jsonb)
    from jsonb_array_elements(coalesce(itens, '[]'::jsonb)) with ordinality t(x,o)
$$;

-- respostas antigas, sem a lista gravada, só dá para conferir pela quantidade de itens
create or replace function public.cot_antiga(r jsonb, itens jsonb)
returns boolean language sql immutable set search_path = public as $$
  select case
    when r is null then false
    when r ? 'itensCotados' then public.cot_chave(r->'itensCotados') is distinct from public.cot_chave(itens)
    else coalesce((r->>'nItens')::int, jsonb_array_length(r->'precos')) is distinct from jsonb_array_length(itens)
  end
$$;

create or replace function public.cot_link(p_token text)
returns jsonb language plpgsql stable security definer set search_path = public as $$
declare l jsonb; f jsonb; h jsonb; st jsonb; ped jsonb; r jsonb;
begin
  if p_token is null or p_token !~ '^[a-f0-9]{32}$' then raise exception 'Link inválido.'; end if;
  select dados into l from public.docs where path = 'data/suprimentos/links/' || p_token;
  if l is null then raise exception 'Link inválido.'; end if;
  if coalesce(l->>'status','') = 'encerrado' then raise exception 'Este link foi encerrado pelo Setor de Suprimentos.'; end if;
  if (l->>'expiraEm')::timestamptz < now() then raise exception 'O prazo deste link terminou. Fale com o Setor de Suprimentos.'; end if;
  select dados into f from public.docs where path = 'data/suprimentos/fornecedores/' || (l->>'fid');
  if f is null or coalesce(jsonb_typeof(f->'impedimento'),'null') = 'object' then raise exception 'Este link não está disponível. Fale com o Setor de Suprimentos.'; end if;
  select dados into h from public.docs where path = 'data/suprimentos/homologacoes/' || (l->>'pid');
  select dados into st from public.docs where path = 'data/suprimentos/andamento/' || (l->>'pid');
  if coalesce(h->>'status','') in ('pendente','homologado')
     or coalesce(st->>'status','') in ('devolvida','cancelada','comprada','pendencia','entregue') then
    raise exception 'Esta cotação já foi encerrada ou está em revisão. Fale com o Setor de Suprimentos.';
  end if;
  select dados into ped from public.docs where path = 'pedidos/' || (l->>'uid') || '/lista/' || (l->>'pid');
  if ped is null then raise exception 'Esta cotação não está mais disponível.'; end if;
  if public.cot_chave(ped->'itens') is distinct from public.cot_chave(l->'itens') then
    raise exception 'Os itens deste pedido mudaram. Peça um novo envio ao Setor de Suprimentos.';
  end if;
  select dados into r from public.docs
   where path = 'data/suprimentos/cotacoes/' || (l->>'pid') || '/respostas/link-' || (l->>'fid');
  if r is not null and coalesce(r->>'origem','') <> 'link' and not public.cot_antiga(r, l->'itens') then
    raise exception 'Sua proposta já está em análise pelo Setor de Suprimentos. Para alterar, fale com o setor.';
  end if;
  return l;
end $$;

-- ---------------------------------------------------------------- abrir
create or replace function public.cot_abrir(p_token text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare l jsonb := public.cot_link(p_token); r jsonb;
begin
  select dados into r from public.docs
   where path = 'data/suprimentos/cotacoes/' || (l->>'pid') || '/respostas/link-' || (l->>'fid');
  if public.cot_antiga(r, l->'itens') then r := null; end if;
  return jsonb_build_object(
    'protocolo', l->'protocolo', 'fornecedor', l->'fornecedor', 'categoria', l->'categoria',
    'municipio', l->'municipio', 'tipo', l->'tipo', 'itens', l->'itens', 'expiraEm', l->'expiraEm',
    'resposta', case when r is null then null else jsonb_build_object(
        'precos', r->'precos', 'marcas', r->'marcas', 'prazoEntrega', r->'prazoEntrega', 'validade', r->'validade',
        'pagamento', r->'pagamento', 'frete', r->'frete', 'obs', r->'obs', 'anexoNome', r->'anexo'->'nome',
        'enviadoEm', r->'em') end);
end $$;

-- ---------------------------------------------------------------- enviar / reenviar
create or replace function public.cot_enviar(p_token text, p_resposta jsonb)
returns text language plpgsql security definer set search_path = public as $$
declare
  l jsonb := public.cot_link(p_token);
  n int; i int; v jsonb; precos jsonb := '[]'; marcas jsonb := '[]'; obsitens jsonb := '[]'; algum boolean := false;
  ant jsonb; anexo jsonb; a jsonb; base text; partes int; achadas int; inicio text; agora text; caminho text;
  k text;
begin
  if public.cot_chave(p_resposta->'itens') is distinct from public.cot_chave(l->'itens') then
    raise exception 'Os itens deste pedido mudaram. Recarregue a página e confira os preços.';
  end if;
  n := jsonb_array_length(l->'itens');
  if jsonb_typeof(p_resposta->'precos') <> 'array' or jsonb_array_length(p_resposta->'precos') <> n then
    raise exception 'Preços incompletos. Recarregue a página.';
  end if;
  for i in 0..n-1 loop
    v := p_resposta->'precos'->i;
    if jsonb_typeof(v) = 'number' then
      if (v#>>'{}')::numeric <= 0 or (v#>>'{}')::numeric >= 1000000000 then raise exception 'Valor inválido no item %.', i+1; end if;
      precos := precos || jsonb_build_array(round((v#>>'{}')::numeric, 4)); algum := true;
    else
      precos := precos || '[null]'::jsonb;
    end if;
    marcas := marcas || jsonb_build_array(left(coalesce(p_resposta->'marcas'->>i, ''), 200));
    obsitens := obsitens || '[""]'::jsonb;
  end loop;
  if not algum then raise exception 'Preencha o valor de pelo menos um item.'; end if;
  foreach k in array array['prazoEntrega','validade','pagamento','frete'] loop
    if length(trim(coalesce(p_resposta->>k, ''))) = 0 then raise exception 'Preencha prazo de entrega, validade, pagamento e frete.'; end if;
  end loop;

  caminho := 'data/suprimentos/cotacoes/' || (l->>'pid') || '/respostas/link-' || (l->>'fid');
  select dados into ant from public.docs where path = caminho;
  -- o PDF de uma resposta sobre itens antigos não serve para os atuais
  if public.cot_antiga(ant, l->'itens') then ant := null; end if;

  a := p_resposta->'anexo';
  if jsonb_typeof(a) = 'object' then
    if coalesce(a->>'envio','') !~ '^[a-f0-9]{16}$' or coalesce(a->>'partes','') !~ '^[0-9]{1,2}$' then raise exception 'Anexo inválido.'; end if;
    partes := (a->>'partes')::int;
    base := 'data/suprimentos/cotacoes/' || (l->>'pid') || '/anexos/link-' || (l->>'fid') || '-' || (a->>'envio');
    select count(*) into achadas from public.docs
     where path in (select base || '/partes/' || g from generate_series(0, partes-1) g);
    if partes < 1 or achadas <> partes then raise exception 'O PDF não chegou completo. Anexe novamente.'; end if;
    select dados->>'b64' into inicio from public.docs where path = base || '/partes/0';
    if left(inicio, 6) <> 'JVBERi' then raise exception 'A proposta precisa ser um arquivo PDF.'; end if;
    anexo := jsonb_build_object('nome', left(coalesce(a->>'nome','proposta.pdf'), 150), 'tipo', 'application/pdf',
             'tamanho', case when coalesce(a->>'tamanho','') ~ '^[0-9]{1,9}$' then (a->>'tamanho')::int else 0 end,
             'partes', partes, 'base', base);
  else
    anexo := ant->'anexo';
  end if;
  if anexo is null or jsonb_typeof(anexo) <> 'object' then
    raise exception 'Anexe a proposta em papel timbrado e assinada (PDF).';
  end if;

  agora := to_char(now() at time zone 'utc', 'YYYY-MM-DD"T"HH24:MI:SS.MS"Z"');
  insert into public.docs (path, dados) values (caminho, jsonb_build_object(
      'fornecedor', l->>'fornecedor', 'fid', l->>'fid', 'origem', 'link', 'arquivoNome', '',
      'precos', precos, 'marcas', marcas, 'obsItens', obsitens,
      'prazoEntrega', left(p_resposta->>'prazoEntrega', 200), 'validade', left(p_resposta->>'validade', 200),
      'pagamento', left(p_resposta->>'pagamento', 200), 'frete', left(p_resposta->>'frete', 200),
      'obs', left(coalesce(p_resposta->>'obs',''), 1000), 'nItens', n, 'itensCotados', l->'itens',
      'cotadoEm', agora, 'em', agora, 'anexo', anexo, 'porNome', 'Fornecedor (link)'))
  on conflict (path) do update set dados = excluded.dados, atualizado_em = now(), atualizado_por = null;

  update public.docs set dados = dados || jsonb_build_object('respondidoEm', agora), atualizado_em = now()
   where path = 'data/suprimentos/links/' || p_token;
  return agora;
end $$;

-- ---------------------------------------------------------------- permissões
revoke all on function public.cot_chave(jsonb), public.cot_antiga(jsonb, jsonb), public.cot_link(text) from public, anon, authenticated;
