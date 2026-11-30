-- A homologação feita sobre itens antigos (pedido corrigido depois) não bloqueia mais o link do fornecedor.
-- homologacoes.itens é o texto JSON [[descricao, unidade, quantidade]], o mesmo formato de cot_chave.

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
  select dados into ped from public.docs where path = 'pedidos/' || (l->>'uid') || '/lista/' || (l->>'pid');
  if ped is null then raise exception 'Esta cotação não está mais disponível.'; end if;
  if (coalesce(h->>'status','') in ('pendente','homologado')
        and (h->>'itens' is null or (h->>'itens')::jsonb = public.cot_chave(ped->'itens')))
     or coalesce(st->>'status','') in ('devolvida','cancelada','comprada','pendencia','entregue') then
    raise exception 'Esta cotação já foi encerrada ou está em revisão. Fale com o Setor de Suprimentos.';
  end if;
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

revoke all on function public.cot_link(text) from public, anon, authenticated;
