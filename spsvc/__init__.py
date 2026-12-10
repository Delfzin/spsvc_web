"""Ponto de partida do sistema SPSVC Web.

Rodar em desenvolvimento:  flask --app spsvc run --debug
Comandos úteis:
  flask --app spsvc atualizar-banco   -> cria/atualiza tabelas e dados iniciais
  flask --app spsvc criar-usuario     -> cria um usuário (pergunta os dados)
  flask --app spsvc dados-demo        -> cria dados FALSOS para testar
  flask --app spsvc gerar-sql         -> escreve docs/banco.sql (para ler o desenho do banco)
"""
import os
import secrets
from datetime import timedelta

import click
from flask import Flask, g

from . import banco


def create_app():
    app = Flask(__name__)
    chave = os.environ.get("SECRET_KEY")
    if not chave:
        print("AVISO: SECRET_KEY não definida. Usando uma chave temporária (todos serão deslogados ao reiniciar).")
        chave = secrets.token_hex(32)
    app.config.update(
        SECRET_KEY=chave,
        MAX_CONTENT_LENGTH=40 * 1024 * 1024,  # até 40 MB por envio (várias fotos)
        PASTA_ARQUIVOS=os.path.abspath(os.environ.get("PASTA_ARQUIVOS", "arquivos")),
        PERMANENT_SESSION_LIFETIME=timedelta(hours=12),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SEGURO", "0") == "1",
    )
    os.makedirs(app.config["PASTA_ARQUIVOS"], exist_ok=True)

    from . import dados, login, telas
    from .catalogo import CADASTROS, MODULOS, modulo

    app.register_blueprint(login.bp)
    app.register_blueprint(telas.bp)
    app.teardown_appcontext(banco.fechar)

    @app.before_request
    def antes():
        login.carregar_usuario()
        login.conferir_csrf()

    @app.context_processor
    def para_os_modelos():
        return {
            "usuario": g.get("usuario"), "csrf": login.token_csrf, "mostrar": dados.mostrar,
            "valor_input": dados.valor_input, "ve_sensivel": login.eh_gestor, "eh_gestor": login.eh_gestor,
            "eh_admin": login.eh_admin, "pode_editar": login.pode_editar, "pode_ver_modulo": login.pode_ver_modulo,
            "MODULOS": MODULOS, "CADASTROS": CADASTROS, "modulo": modulo, "visivel": dados.visivel,
        }

    app.jinja_env.filters["num"] = lambda v: dados.numero_br(v)

    @app.errorhandler(403)
    def proibido(_e):
        return "Você não tem permissão para isso.", 403

    registrar_comandos(app)
    return app


def registrar_comandos(app):
    @app.cli.command("atualizar-banco")
    def atualizar_banco():
        """Cria/atualiza as tabelas e coloca os dados iniciais."""
        from .esquema import atualizar
        atualizar()
        banco.salvar()
        click.echo("Banco atualizado.")

    @app.cli.command("gerar-sql")
    def gerar_sql():
        """Escreve docs/banco.sql com o desenho completo do banco."""
        from .esquema import sql_criacao
        os.makedirs("docs", exist_ok=True)
        with open("docs/banco.sql", "w", encoding="utf-8") as f:
            f.write("-- Gerado automaticamente a partir de spsvc/catalogo.py. Não edite à mão.\n\n")
            f.write(sql_criacao())
        click.echo("docs/banco.sql escrito.")

    @app.cli.command("criar-usuario")
    @click.option("--nome", prompt="Nome")
    @click.option("--email", prompt="E-mail")
    @click.option("--perfil", prompt="Perfil", type=click.Choice(["operador", "gestor", "admin"]), default="admin")
    @click.option("--senha", prompt="Senha (mín. 8)", hide_input=True, confirmation_prompt=True)
    def criar_usuario(nome, email, perfil, senha):
        """Cria um usuário (use para o primeiro administrador)."""
        from .login import gerar_hash
        if len(senha) < 8:
            raise click.ClickException("A senha precisa ter pelo menos 8 caracteres.")
        banco.executar("INSERT INTO usuarios (nome, email, senha_hash, perfil) VALUES (%s, %s, %s, %s)",
                       [nome, email.strip().lower(), gerar_hash(senha), perfil])
        banco.salvar()
        click.echo(f"Usuário {email} criado.")

    @app.cli.command("dados-demo")
    @click.option("--senha", prompt="Senha dos usuários de teste", hide_input=True)
    def dados_demo(senha):
        """Cria usuários e registros FALSOS para testar. Não use em produção."""
        from .demo import criar
        criar(senha)
        banco.salvar()
        click.echo("Dados de demonstração criados.")
