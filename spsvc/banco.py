"""Conversa com o banco de dados (PostgreSQL).

Aqui ficam só funções pequenas para rodar SQL. Exemplo de uso:

    linhas = consultar("SELECT * FROM terminais WHERE sigla = %s", ["TAP"])
    uma = consultar_um("SELECT * FROM terminais WHERE id = %s", [1])
    executar("UPDATE terminais SET nome = %s WHERE id = %s", ["Novo", 1])

O "%s" é um espaço reservado: o valor vai separado do SQL. Isso impede
que alguém digite um texto malicioso e altere o comando (injeção de SQL).
"""
import os

import psycopg
from psycopg.rows import dict_row
from flask import g


def conectar():
    """Abre (uma vez por pedido do navegador) a conexão com o banco."""
    if "conexao" not in g:
        g.conexao = psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row,
                                    options="-c timezone=" + os.environ.get("DB_FUSO", "America/Sao_Paulo"))
    return g.conexao


def fechar(_erro=None):
    conexao = g.pop("conexao", None)
    if conexao is not None:
        if _erro is None:
            conexao.commit()
        else:
            conexao.rollback()
        conexao.close()


def consultar(sql, parametros=()):
    with conectar().cursor() as cur:
        cur.execute(sql, parametros)
        return cur.fetchall()


def consultar_um(sql, parametros=()):
    with conectar().cursor() as cur:
        cur.execute(sql, parametros)
        return cur.fetchone()


def executar(sql, parametros=()):
    """Roda um comando. Se o comando tiver RETURNING, devolve a primeira linha."""
    with conectar().cursor() as cur:
        cur.execute(sql, parametros)
        return cur.fetchone() if cur.description else None


def salvar():
    conectar().commit()
