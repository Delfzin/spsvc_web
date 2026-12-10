"""Avisos da tela inicial (o que no AppSheet ficava espalhado em bots e filtros).

Cada pendência é um filtro SQL sobre um cadastro. A tela inicial conta
quantas linhas caem no filtro e mostra um cartão com link para a lista.
Para criar um aviso novo, acrescente um item aqui.
"""
PENDENCIAS = {
    "chaves": {
        "titulo": "Chaves não devolvidas", "cadastro": "claviculario",
        "where": "t.status = 'PENDENTE'",
    },
    "bikes_24h": {
        "titulo": "Bicicletas há mais de 24h", "cadastro": "bike_movimentos",
        "where": "t.status = 'Pendente' AND (t.data_entrada + t.hora_entrada) < localtimestamp - interval '24 hours'",
    },
    "descartaveis": {
        "titulo": "Descartáveis acabando", "cadastro": "desc_itens",
        "where": "((SELECT coalesce(sum(quantidade),0) FROM desc_recebimentos r WHERE r.item_id = t.id) - "
                 "(SELECT coalesce(sum(quantidade),0) FROM desc_retiradas s WHERE s.item_id = t.id)) <= t.limite_alerta",
    },
    "achados_30d": {
        "titulo": "Itens achados há mais de 30 dias", "cadastro": "achados",
        "where": "t.status = 'Perdido' AND t.data < current_date - 30",
    },
    "interrupcoes": {
        "titulo": "Interrupções sem retorno", "cadastro": "interrupcoes",
        "where": "t.retorno IS NULL",
    },
    "esit_pendente": {
        "titulo": "Itens do e-SIT pendentes", "cadastro": "esit_itens",
        "where": "t.status = 'Pendente'",
    },
    "nr_vencendo": {
        "titulo": "NRs vencidas ou vencendo em 30 dias", "cadastro": "colaboradores",
        "where": "coalesce(t.status, 'Ativo') = 'Ativo' AND least(t.venc_nr10, t.venc_nr18, t.venc_nr33, "
                 "t.venc_nr35, t.venc_sep) < current_date + 30",
    },
    "protocolos": {
        "titulo": "Protocolos com conferência pendente", "cadastro": "protocolos",
        "where": "coalesce(t.conf_estoque, 'PENDENTE') <> 'CONCLUÍDO'",
    },
}
