"""As páginas do sistema (rotas). Uma rota = um endereço, ex.: /c/achados/novo."""
import csv
import io
import os
from datetime import timedelta

from flask import (Blueprint, Response, abort, flash, g, redirect, render_template, request,
                   send_from_directory, url_for)

from . import dados as D
from .banco import consultar, consultar_um, executar
from .catalogo import CADASTROS, MODULOS, do_modulo, modulo
from .login import (eh_admin, eh_gestor, gerar_hash, pode_editar, pode_ver_modulo, precisa_login,
                    precisa_perfil, terminal_restrito)
from .pendencias import PENDENCIAS

bp = Blueprint("telas", __name__)
POR_PAGINA = 50


def pegar_cadastro(slug):
    cad = CADASTROS.get(slug)
    if not cad or not pode_ver_modulo(modulo(cad.modulo)):
        abort(404)
    return cad


# ---------------------------------------------------------------------------
@bp.route("/")
@precisa_login
def inicio():
    modulos = [m for m in MODULOS if pode_ver_modulo(m)]
    avisos = []
    for chave, p in PENDENCIAS.items():
        cad = CADASTROS[p["cadastro"]]
        if not pode_ver_modulo(modulo(cad.modulo)):
            continue
        where, params = D.filtro_escopo(cad)
        where.append(p["where"])
        n = consultar_um(f"SELECT count(*) AS n FROM {cad.slug} t WHERE {' AND '.join(where)}", params)["n"]
        if n:
            avisos.append({"titulo": p["titulo"], "n": n, "url": url_for("telas.lista", slug=cad.slug, pendencia=chave)})
    return render_template("inicio.html", modulos=modulos, avisos=avisos)


@bp.route("/m/<slug>")
@precisa_login
def ver_modulo(slug):
    m = modulo(slug)
    if not m or not pode_ver_modulo(m):
        abort(404)
    cads = do_modulo(slug)
    return render_template("modulo.html", m=m,
                           principais=[c for c in cads if not c.base and not c.filho],
                           filhos=[c for c in cads if c.filho],
                           basicos=[c for c in cads if c.base])


# ---------------------------------------------------------------------------
@bp.route("/c/<slug>")
@precisa_login
def lista(slug):
    cad = pegar_cadastro(slug)
    if request.args.get("formato") == "csv":
        if not eh_gestor():
            abort(403)
        return exportar_csv(cad)
    pagina = max(1, request.args.get("pagina", 1, type=int))
    linhas, total = D.listar(cad, request.args, POR_PAGINA, (pagina - 1) * POR_PAGINA)
    filtros = [c for c in cad.campos if c.tipo in ("opcao", "opcoes") and c.opcoes and len(c.opcoes) <= 25]
    terminais = None
    if cad.campo_terminal and not terminal_restrito():
        terminais = D.opcoes_ref(cad.campo(cad.campo_terminal))
    args = request.args.to_dict()
    pendencia = PENDENCIAS.get(args.get("pendencia", ""))
    return render_template("lista.html", cad=cad, linhas=linhas, total=total, pagina=pagina,
                           paginas=(total + POR_PAGINA - 1) // POR_PAGINA, filtros=filtros,
                           terminais=terminais, args=args, pendencia=pendencia)


def exportar_csv(cad):
    linhas, _ = D.listar(cad, request.args, limite=100000)
    campos = [c for c in cad.campos if c.tipo not in ("assinatura",)]
    saida = io.StringIO()
    escritor = csv.writer(saida, delimiter=";")
    escritor.writerow(["ID"] + [c.rotulo for c in campos])
    for l in linhas:
        escritor.writerow([l["id"]] + [D.mostrar(c, l, True) for c in campos])
    D.registrar_historico(cad, None, "exportou CSV", dict(request.args))
    return Response("﻿" + saida.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename={cad.slug}.csv"})


@bp.route("/c/<slug>/graficos")
@precisa_login
def graficos(slug):
    cad = pegar_cadastro(slug)
    args = request.args.to_dict()
    if cad.campo_data and "de" not in args:
        args["de"] = (D.agora().date() - timedelta(days=90)).isoformat()
    where, params = D.montar_filtros(cad, args)
    juncoes = " ".join(f"LEFT JOIN {D.alvo(c).slug} r_{c.nome} ON r_{c.nome}.id = t.{c.nome}"
                       for c in cad.campos if c.tipo in ("ref", "terminal"))
    resultado = []
    for titulo, agrupar, medida in cad.graficos:
        de = "FROM {} t {}".format(cad.slug, juncoes)
        if ":" in agrupar:
            modo, nome = agrupar.split(":")
            fmt, trunc = ("DD/MM", "day") if modo == "dia" else ("MM/YYYY", "month")
            chave = f"to_char(date_trunc('{trunc}', t.{nome}), '{fmt}')"
            ordem = f"min(date_trunc('{trunc}', t.{nome}))"
        else:
            c = cad.campo(agrupar)
            if c.tipo in ("ref", "terminal"):
                chave = f"({D.alvo(c).rotulo.format(t='r_' + c.nome)})"
            elif c.tipo == "opcoes":
                de += f" CROSS JOIN LATERAL unnest(t.{c.nome}) AS u(valor)"
                chave = "u.valor"
            else:
                chave = f"t.{c.nome}"
            ordem = "2 DESC"
        valor = "count(*)" if medida == "contagem" else f"coalesce(sum(t.{medida.split(':')[1]}), 0)"
        sql = f"SELECT coalesce({chave}::text, '(vazio)') AS rotulo, {valor} AS valor {de}"
        if where:
            sql += " WHERE " + " AND ".join(where)
        sql += f" GROUP BY {chave} ORDER BY {ordem} LIMIT 40"
        barras = consultar(sql, params)
        maior = max([b["valor"] for b in barras] or [0]) or 1
        total = sum(b["valor"] for b in barras)
        resultado.append({"titulo": titulo, "barras": barras, "maior": maior, "total": total})
    terminais = D.opcoes_ref(cad.campo(cad.campo_terminal)) if cad.campo_terminal and not terminal_restrito() else None
    return render_template("graficos.html", cad=cad, graficos=resultado, args=args, terminais=terminais)


# ---------------------------------------------------------------------------
def contexto_formulario(cad, linha):
    refs = {c.nome: D.opcoes_ref(c) for c in cad.campos if c.tipo in ("ref", "terminal", "refs")}
    return {"refs": refs, "terminal_fixo": terminal_restrito()}


@bp.route("/c/<slug>/novo", methods=["GET", "POST"])
@precisa_login
def novo(slug):
    cad = pegar_cadastro(slug)
    if not pode_editar(cad):
        abort(403)
    linha, erros = D.linha_nova(cad, request.args), {}
    if request.method == "POST":
        dados, erros = D.ler_formulario(cad, request.form, request.files)
        linha.update(dados)
        if not erros:
            id_ = D.gravar(cad, dados)
            flash(f"{cad.item.capitalize()} salvo(a).", "ok")
            if request.form.get("_depois") == "outro":
                return redirect(url_for("telas.novo", slug=slug, **request.args))
            volta = request.args.get("voltar")
            if volta and volta.startswith("/") and not volta.startswith("//"):
                return redirect(volta)
            return redirect(url_for("telas.detalhe", slug=slug, id_=id_))
        flash("Confira os campos marcados.", "erro")
    return render_template("formulario.html", cad=cad, linha=linha, erros=erros, novo=True,
                           **contexto_formulario(cad, linha))


@bp.route("/c/<slug>/<int:id_>")
@precisa_login
def detalhe(slug, id_):
    cad = pegar_cadastro(slug)
    linha = D.buscar(cad, id_)
    if not linha:
        abort(404)
    acoes = [(i, a) for i, a in enumerate(cad.acoes) if a.se is None or a.se(linha)] if pode_editar(cad) else []
    extra = {}
    if slug == "inspecoes":
        extra["checklist"] = consultar(
            "SELECT s.secao_ordem, s.secao, s.situacao, s.observacoes, s.foto_1, s.foto_2, s.foto_3, "
            "coalesce(json_agg(json_build_object('p', r.pergunta_texto, 'r', r.resposta) ORDER BY cp.ordem) "
            "FILTER (WHERE r.id IS NOT NULL), '[]') AS respostas "
            "FROM inspecao_secoes s LEFT JOIN inspecao_respostas r ON r.inspecao_id = s.inspecao_id "
            "AND r.pergunta_id IN (SELECT id FROM checklist_perguntas WHERE secao_ordem = s.secao_ordem) "
            "LEFT JOIN checklist_perguntas cp ON cp.id = r.pergunta_id "
            "WHERE s.inspecao_id = %s GROUP BY s.id ORDER BY s.secao_ordem", [id_])
    historico = consultar("SELECT h.*, u.nome AS usuario FROM historico h LEFT JOIN usuarios u ON u.id = h.usuario_id "
                          "WHERE h.tabela = %s AND h.registro_id = %s ORDER BY h.quando DESC LIMIT 30",
                          [slug, id_]) if eh_admin() else []
    return render_template("detalhe.html", cad=cad, linha=linha, acoes=acoes, filhos=D.filhos_de(cad, linha),
                           historico=historico, **extra)


@bp.route("/c/<slug>/<int:id_>/editar", methods=["GET", "POST"])
@precisa_login
def editar(slug, id_):
    cad = pegar_cadastro(slug)
    antiga = D.buscar(cad, id_)
    if not antiga or not pode_editar(cad):
        abort(404)
    linha, erros = dict(antiga), {}
    if request.method == "POST":
        dados, erros = D.ler_formulario(cad, request.form, request.files, antiga)
        linha.update(dados)
        if not erros:
            D.gravar(cad, dados, id_, antiga)
            flash("Alterações salvas.", "ok")
            return redirect(url_for("telas.detalhe", slug=slug, id_=id_))
        flash("Confira os campos marcados.", "erro")
    return render_template("formulario.html", cad=cad, linha=linha, erros=erros, novo=False,
                           **contexto_formulario(cad, linha))


@bp.route("/c/<slug>/<int:id_>/acao/<int:n>", methods=["POST"])
@precisa_login
def acao(slug, id_, n):
    cad = pegar_cadastro(slug)
    linha = D.buscar(cad, id_)
    if not linha or not pode_editar(cad) or n >= len(cad.acoes):
        abort(404)
    a = cad.acoes[n]
    if a.se and not a.se(linha):
        flash("Esta ação não vale mais para este registro.", "erro")
    else:
        D.gravar(cad, {k: D.resolver_valor(v) for k, v in a.valores.items()}, id_, linha, acao=a.rotulo)
        flash(f"Feito: {a.rotulo}.", "ok")
    return redirect(request.form.get("voltar") or url_for("telas.detalhe", slug=slug, id_=id_))


@bp.route("/c/<slug>/<int:id_>/apagar", methods=["POST"])
@precisa_perfil("admin")
def apagar(slug, id_):
    cad = pegar_cadastro(slug)
    linha = D.buscar(cad, id_)
    if not linha:
        abort(404)
    try:
        executar(f"DELETE FROM {slug} WHERE id = %s", [id_])
    except Exception:
        g.conexao.rollback()
        flash("Não dá para apagar: outros registros apontam para este. Apague ou mude esses primeiro.", "erro")
        return redirect(url_for("telas.detalhe", slug=slug, id_=id_))
    D.registrar_historico(cad, id_, "apagou")
    flash("Registro apagado.", "ok")
    return redirect(url_for("telas.lista", slug=slug))


@bp.route("/arquivo/<path:caminho>")
@precisa_login
def arquivo(caminho):
    return send_from_directory(D.pasta_arquivos(), caminho, max_age=86400)


# ---------------------------------------------------------------------------
# Checklist da inspeção de segurança (tela feita sob medida)
# ---------------------------------------------------------------------------
@bp.route("/inspecoes/<int:id_>/checklist", methods=["GET", "POST"])
@precisa_login
def checklist(id_):
    cad = pegar_cadastro("inspecoes")
    insp = D.buscar(cad, id_)
    if not insp:
        abort(404)
    perguntas = consultar("SELECT * FROM checklist_perguntas WHERE ativa = 'SIM' ORDER BY secao_ordem, ordem")
    secoes = {}
    for p in perguntas:
        secoes.setdefault(p["secao_ordem"], {"ordem": p["secao_ordem"], "nome": p["secao"], "perguntas": []})
        secoes[p["secao_ordem"]]["perguntas"].append(p)
    if request.method == "POST":
        faltando = 0
        for s in secoes.values():
            situacao = request.form.get(f"s{s['ordem']}_situacao", "Inspecionar")
            atual = consultar_um("SELECT * FROM inspecao_secoes WHERE inspecao_id = %s AND secao_ordem = %s",
                                 [id_, s["ordem"]]) or {}
            fotos = {}
            for i in (1, 2, 3):
                arq = request.files.get(f"s{s['ordem']}_foto_{i}")
                fotos[f"foto_{i}"] = D.salvar_foto(arq) if arq and arq.filename else atual.get(f"foto_{i}")
            executar("""INSERT INTO inspecao_secoes (inspecao_id, secao_ordem, secao, situacao, observacoes, foto_1, foto_2, foto_3)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (inspecao_id, secao_ordem) DO UPDATE SET situacao = EXCLUDED.situacao,
                        observacoes = EXCLUDED.observacoes, foto_1 = EXCLUDED.foto_1, foto_2 = EXCLUDED.foto_2,
                        foto_3 = EXCLUDED.foto_3""",
                     [id_, s["ordem"], s["nome"], situacao, request.form.get(f"s{s['ordem']}_obs") or None,
                      fotos["foto_1"], fotos["foto_2"], fotos["foto_3"]])
            for p in s["perguntas"]:
                r = "N.A." if situacao == "Não aplica" else request.form.get(f"p{p['id']}")
                if r is None:
                    faltando += 1
                executar("""INSERT INTO inspecao_respostas (inspecao_id, pergunta_id, pergunta_texto, resposta)
                            VALUES (%s, %s, %s, %s) ON CONFLICT (inspecao_id, pergunta_id)
                            DO UPDATE SET resposta = EXCLUDED.resposta, pergunta_texto = EXCLUDED.pergunta_texto""",
                         [id_, p["id"], p["pergunta"], r])
        D.registrar_historico(cad, id_, "preencheu checklist")
        if faltando:
            flash(f"Checklist salvo, mas {faltando} pergunta(s) ficaram sem resposta.", "erro")
        else:
            flash("Checklist salvo.", "ok")
        return redirect(url_for("telas.detalhe", slug="inspecoes", id_=id_))
    salvas = {r["pergunta_id"]: r["resposta"] for r in
              consultar("SELECT pergunta_id, resposta FROM inspecao_respostas WHERE inspecao_id = %s", [id_])}
    sec_salvas = {r["secao_ordem"]: r for r in
                  consultar("SELECT * FROM inspecao_secoes WHERE inspecao_id = %s", [id_])}
    return render_template("checklist.html", insp=insp, secoes=list(secoes.values()), salvas=salvas,
                           sec_salvas=sec_salvas)


# ---------------------------------------------------------------------------
# Administração: usuários e histórico
# ---------------------------------------------------------------------------
@bp.route("/usuarios")
@precisa_perfil("admin")
def usuarios():
    lista_u = consultar("SELECT u.*, t.sigla FROM usuarios u LEFT JOIN terminais t ON t.id = u.terminal_id ORDER BY u.nome")
    return render_template("usuarios.html", usuarios=lista_u)


@bp.route("/usuarios/novo", methods=["GET", "POST"], defaults={"id_": None})
@bp.route("/usuarios/<int:id_>", methods=["GET", "POST"])
@precisa_perfil("admin")
def usuario_form(id_):
    u = consultar_um("SELECT * FROM usuarios WHERE id = %s", [id_]) if id_ else {"perfil": "operador", "ativo": True, "modulos": []}
    if id_ and not u:
        abort(404)
    if request.method == "POST":
        f = request.form
        valores = {
            "nome": f.get("nome", "").strip(), "email": f.get("email", "").strip().lower(),
            "perfil": f.get("perfil") if f.get("perfil") in ("operador", "gestor", "admin") else "operador",
            "terminal_id": int(f["terminal_id"]) if f.get("terminal_id", "").isdigit() else None,
            "colaborador_id": int(f["colaborador_id"]) if f.get("colaborador_id", "").isdigit() else None,
            "modulos": f.getlist("modulos") or None, "ativo": f.get("ativo") == "1",
        }
        senha = f.get("senha", "")
        erro = None
        if not valores["nome"] or "@" not in valores["email"]:
            erro = "Preencha nome e e-mail."
        elif (not id_ or senha) and len(senha) < 8:
            erro = "A senha precisa ter pelo menos 8 caracteres."
        elif consultar_um("SELECT 1 FROM usuarios WHERE lower(email) = %s AND id <> %s", [valores["email"], id_ or 0]):
            erro = "Já existe um usuário com este e-mail."
        if erro:
            flash(erro, "erro")
            u = {**u, **valores}
        else:
            if senha:
                valores["senha_hash"] = gerar_hash(senha)
            cols = list(valores)
            if id_:
                executar(f"UPDATE usuarios SET {', '.join(c + ' = %s' for c in cols)} WHERE id = %s",
                         [valores[c] for c in cols] + [id_])
            else:
                executar(f"INSERT INTO usuarios ({', '.join(cols)}) VALUES ({', '.join(['%s'] * len(cols))})",
                         [valores[c] for c in cols])
            flash("Usuário salvo.", "ok")
            return redirect(url_for("telas.usuarios"))
    terminais = consultar("SELECT id, sigla, nome FROM terminais ORDER BY sigla")
    colaboradores = consultar("SELECT id, coalesce(re || ' - ', '') || nome AS rotulo FROM colaboradores ORDER BY nome")
    return render_template("usuario_form.html", u=u, terminais=terminais, colaboradores=colaboradores, modulos=MODULOS)


@bp.route("/historico")
@precisa_perfil("admin")
def historico():
    linhas = consultar("SELECT h.*, u.nome AS usuario FROM historico h LEFT JOIN usuarios u ON u.id = h.usuario_id "
                       "ORDER BY h.quando DESC LIMIT 300")
    return render_template("historico.html", linhas=linhas)
