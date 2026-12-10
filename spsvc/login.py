"""Login, perfis e permissões.

Perfis (do menor para o maior):
  operador  -> registra e consulta. Se tiver terminal, só vê o próprio terminal.
  gestor    -> vê todos os terminais, dados sensíveis, exporta, mexe nos cadastros básicos.
  admin     -> tudo do gestor + usuários, histórico e apagar registros.

A senha nunca é guardada: guardamos só um "hash" (uma impressão digital
da senha). Na hora do login, comparamos as impressões digitais.
"""
import secrets
from functools import wraps

from flask import Blueprint, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from .banco import consultar_um, executar

bp = Blueprint("login", __name__)

NIVEL = {"operador": 1, "gestor": 2, "admin": 3}


def carregar_usuario():
    g.usuario = None
    uid = session.get("uid")
    if uid:
        g.usuario = consultar_um("SELECT * FROM usuarios WHERE id = %s AND ativo", [uid])
        if g.usuario is None:
            session.clear()


def nivel(usuario=None):
    usuario = usuario or g.usuario
    return NIVEL.get(usuario["perfil"], 0) if usuario else 0


def eh_gestor():
    return nivel() >= NIVEL["gestor"]


def eh_admin():
    return nivel() >= NIVEL["admin"]


def terminal_restrito():
    """Id do terminal ao qual o usuário está preso (só operador com terminal)."""
    u = g.usuario
    if u and u["perfil"] == "operador" and u["terminal_id"]:
        return u["terminal_id"]
    return None


def pode_ver_modulo(modulo):
    u = g.usuario
    if not u or nivel() < NIVEL[modulo.get("perfil_minimo", "operador")]:
        return False
    return not u["modulos"] or modulo["slug"] in u["modulos"] or eh_admin()


def pode_editar(cad):
    return eh_gestor() if cad.base else bool(g.usuario)


# --- proteção contra formulários falsos vindos de outros sites (CSRF) ------
def token_csrf():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


def conferir_csrf():
    if request.method == "POST":
        enviado = request.form.get("_csrf") or request.headers.get("X-CSRF")
        if not enviado or enviado != session.get("csrf"):
            abort(400, "Formulário expirado. Volte, recarregue a página e tente de novo.")


# --- "porteiros" para colocar em cima das rotas ---------------------------
def precisa_login(funcao):
    @wraps(funcao)
    def interna(*args, **kwargs):
        if g.usuario is None:
            return redirect(url_for("login.entrar", proximo=request.full_path))
        return funcao(*args, **kwargs)
    return interna


def precisa_perfil(perfil):
    def decorador(funcao):
        @wraps(funcao)
        @precisa_login
        def interna(*args, **kwargs):
            if nivel() < NIVEL[perfil]:
                abort(403)
            return funcao(*args, **kwargs)
        return interna
    return decorador


# --- telas -----------------------------------------------------------------
@bp.route("/entrar", methods=["GET", "POST"])
def entrar():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")
        u = consultar_um("SELECT * FROM usuarios WHERE lower(email) = %s AND ativo", [email])
        if u and check_password_hash(u["senha_hash"], senha):
            session.clear()
            session["uid"] = u["id"]
            session.permanent = True
            executar("UPDATE usuarios SET ultimo_acesso = localtimestamp WHERE id = %s", [u["id"]])
            proximo = request.args.get("proximo") or ""
            return redirect(proximo if proximo.startswith("/") and not proximo.startswith("//") else url_for("telas.inicio"))
        flash("E-mail ou senha errados.", "erro")
    return render_template("entrar.html")


@bp.route("/sair", methods=["POST"])
def sair():
    session.clear()
    return redirect(url_for("login.entrar"))


@bp.route("/minha-senha", methods=["GET", "POST"])
@precisa_login
def minha_senha():
    if request.method == "POST":
        atual, nova = request.form.get("atual", ""), request.form.get("nova", "")
        if not check_password_hash(g.usuario["senha_hash"], atual):
            flash("A senha atual está errada.", "erro")
        elif len(nova) < 8:
            flash("A nova senha precisa ter pelo menos 8 caracteres.", "erro")
        else:
            executar("UPDATE usuarios SET senha_hash = %s WHERE id = %s", [generate_password_hash(nova), g.usuario["id"]])
            flash("Senha trocada.", "ok")
            return redirect(url_for("telas.inicio"))
    return render_template("minha_senha.html")


def gerar_hash(senha):
    return generate_password_hash(senha)
