-- Link para o fornecedor baixar o pedido de compra em PDF, sem login.
-- A equipe grava data/suprimentos/pclinks/<código> (+ /partes/N) ao enviar; o visitante só chama pc_abrir.
create or replace function public.pc_abrir(p_token text)
returns jsonb language plpgsql stable security definer set search_path = public as $$
declare l jsonb; n int; achadas int; conteudo text; base text;
begin
  if p_token is null or p_token !~ '^[a-f0-9]{32}$' then raise exception 'Link inválido.'; end if;
  base := 'data/suprimentos/pclinks/' || p_token;
  select dados into l from public.docs where path = base;
  if l is null then raise exception 'Link inválido.'; end if;
  if (l->>'expiraEm')::timestamptz < now() then raise exception 'Este link expirou. Peça o pedido de compra ao Setor de Suprimentos.'; end if;
  if exists (select 1 from public.docs where path = 'data/suprimentos/andamento/' || (l->>'pid') and dados->>'status' = 'cancelada') then
    raise exception 'Este pedido foi cancelado. Fale com o Setor de Suprimentos.';
  end if;
  n := (l->>'partes')::int;
  select count(*), string_agg(d.dados->>'b64', '' order by g) into achadas, conteudo
    from generate_series(0, n-1) g join public.docs d on d.path = base || '/partes/' || g;
  if achadas <> n then raise exception 'O arquivo não está disponível. Peça o pedido de compra ao Setor de Suprimentos.'; end if;
  return jsonb_build_object('numero', l->'numero', 'fornecedor', l->'fornecedor', 'nome', l->'nome', 'b64', conteudo);
end $$;

revoke all on function public.pc_abrir(text) from public;
grant execute on function public.pc_abrir(text) to anon, authenticated;
