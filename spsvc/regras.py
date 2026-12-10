"""REGRAS: os cálculos que o sistema faz sozinho ao salvar.

No AppSheet isso eram fórmulas nas colunas (ex.: turno pelo horário,
consumo = leitura − anterior). Aqui cada regra é uma função Python comum.

- antes_de_salvar(slug, dados, linha): ajusta `dados` antes de gravar.
  `linha` tem a linha completa (o que já estava no banco + o que mudou).
- depois_de_salvar(slug, id, linha): mexe em OUTRAS linhas/tabelas.
"""
from datetime import datetime, time

from .banco import executar


def turno_por_hora(h):
    """Regra do AppSheet: 06:00–13:59 = 1º, 14:00–21:59 = 2º, resto = 3º."""
    if h is None:
        return None
    if time(6) <= h < time(14):
        return "1º TURNO"
    if time(14) <= h < time(22):
        return "2º TURNO"
    return "3º TURNO"


def turno_nome(h):
    """Mesma regra, mas com nome (usado nas retiradas de descartáveis)."""
    return {"1º TURNO": "Manhã", "2º TURNO": "Tarde", "3º TURNO": "Noite"}.get(turno_por_hora(h))


def duracao(inicio, fim):
    """Diferença entre dois horários, ex.: '1h 05min'. Se passar da meia-noite, soma 24h."""
    if not inicio or not fim:
        return None
    minutos = (fim.hour * 60 + fim.minute) - (inicio.hour * 60 + inicio.minute)
    if minutos < 0:
        minutos += 24 * 60
    return f"{minutos // 60}h {minutos % 60:02d}min"


def nota_da_chave(codigo, tipo_servico):
    """A chave de acesso da NF-e tem 44 dígitos; o número da nota fica nas posições 26 a 34."""
    if not codigo:
        return None
    codigo = codigo.strip()
    if tipo_servico == "Corretiva" or len(codigo) < 34:
        return codigo
    return codigo[25:34]


def antes_de_salvar(slug, dados, linha):
    if slug == "atendimentos_mal_subito":
        dados["turno"] = turno_por_hora(linha.get("hora_inicio"))
        dados["tempo"] = duracao(linha.get("hora_inicio"), linha.get("hora_final"))
    elif slug == "atendimentos_pcd":
        dados["turno"] = turno_por_hora(linha.get("inicio"))
        dados["tempo"] = duracao(linha.get("inicio"), linha.get("hora_fim"))
    elif slug == "claviculario":
        dados["status"] = "DEVOLVIDA" if linha.get("hora_devolucao") else "PENDENTE"
    elif slug == "bike_movimentos":
        dados["status"] = "Ok" if linha.get("data_retirada") else "Pendente"
    elif slug == "desc_retiradas":
        quando = linha.get("data")
        dados["turno"] = turno_nome(quando.time()) if isinstance(quando, datetime) else None
    elif slug == "recebimentos_material":
        dados["nota_fiscal"] = nota_da_chave(linha.get("codigo_barras"), linha.get("corretiva_preventiva"))
    elif slug == "achados" and not linha.get("status"):
        dados["status"] = "Perdido"


def depois_de_salvar(slug, id_, linha):
    if slug == "leituras_hidrometro" and linha.get("hidrometro_id"):
        # Recalcula "leitura anterior" e "consumo" de todas as leituras do ponto.
        # Assim, se alguém corrigir uma leitura antiga, as seguintes se ajustam.
        executar("""
            UPDATE leituras_hidrometro l
               SET leitura_anterior = x.anterior, consumo = l.leitura - x.anterior
              FROM (SELECT id, lag(leitura) OVER (ORDER BY data, horario, id) AS anterior
                      FROM leituras_hidrometro WHERE hidrometro_id = %s) x
             WHERE x.id = l.id""", [linha["hidrometro_id"]])
    elif slug == "leituras_energia" and linha.get("comercio_id"):
        executar("""
            UPDATE leituras_energia l
               SET leitura_anterior = x.anterior, consumo = l.leitura - x.anterior
              FROM (SELECT id, lag(leitura) OVER (ORDER BY data_hora, id) AS anterior
                      FROM leituras_energia WHERE comercio_id = %s) x
             WHERE x.id = l.id""", [linha["comercio_id"]])
    elif slug == "achados_saidas" and linha.get("achado_id"):
        executar("UPDATE achados SET status = %s, atualizado_em = localtimestamp WHERE id = %s",
                 [linha.get("tipo"), linha["achado_id"]])
