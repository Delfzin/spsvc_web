"""O "motor": monta as consultas, lê formulários, salva e formata valores.

Tudo aqui funciona para QUALQUER cadastro do catálogo. É por isso que não
precisamos escrever uma tela nova para cada tabela.
"""
import base64
import json
import os
import uuid
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal, InvalidOperation
from zoneinfo import ZoneInfo

from flask import current_app, g
from PIL import Image, ImageOps

from . import regras
from .banco import consultar, consultar_um, executar
from .catalogo import CADASTROS
from .login import eh_gestor, terminal_restrito

try:
    FUSO = ZoneInfo("America/Sao_Paulo")
except Exception:  # Windows sem base de fusos: horário de Brasília fixo (sem horário de verão desde 2019)
    FUSO = timezone(timedelta(hours=-3))
TIPOS_TEXTO = ("texto", "texto_longo", "opcao", "email", "telefone", "cpf")


def agora():
    return datetime.now(FUSO).replace(tzinfo=None, second=0, microsecond=0)


# ---------------------------------------------------------------------------
# CONSULTAS
# ---------------------------------------------------------------------------
def alvo(campo):
    return CADASTROS["terminais" if campo.tipo == "terminal" else campo.ref]


def select_completo(cad):
    """SELECT com a linha toda + o 'nome' das ligações (ex.: sigla do terminal)."""
    colunas, juncoes = ["t.*"], []
    for c in cad.campos:
        if c.tipo in ("ref", "terminal"):
            ref, a = alvo(c), f"r_{c.nome}"
            juncoes.append(f"LEFT JOIN {ref.slug} {a} ON {a}.id = t.{c.nome}")
            colunas.append(f"({ref.rotulo.format(t=a)}) AS {c.nome}__rotulo")
        elif c.tipo == "calc":
            colunas.append(f"({c.sql}) AS {c.nome}")
        elif c.tipo == "refs":
            ref, j = alvo(c), f"{cad.slug}__{c.nome}"
            colunas.append(f"(SELECT string_agg({ref.rotulo.format(t='x')}, ', ') FROM {j} jj "
                           f"JOIN {ref.slug} x ON x.id = jj.ref_id WHERE jj.registro_id = t.id) AS {c.nome}__rotulo")
            colunas.append(f"ARRAY(SELECT ref_id FROM {j} jj WHERE jj.registro_id = t.id) AS {c.nome}")
    return f"SELECT {', '.join(colunas)} FROM {cad.slug} t {' '.join(juncoes)}"


def filtro_escopo(cad):
    """Operador preso a um terminal só enxerga linhas daquele terminal."""
    tid = terminal_restrito()
    if not tid:
        return [], []
    if cad.campo_terminal:
        return [f"t.{cad.campo_terminal} = %s"], [tid]
    if cad.terminal_via:
        campo, pai = cad.terminal_via
        return [f"t.{campo} IN (SELECT id FROM {pai} WHERE {CADASTROS[pai].campo_terminal} = %s)"], [tid]
    return [], []


def montar_filtros(cad, args):
    """Transforma os filtros da tela (busca, terminal, datas, opções) em SQL."""
    where, params = filtro_escopo(cad)
    busca = (args.get("q") or "").strip()
    if busca:
        partes = [f"t.{c.nome}::text" for c in cad.campos if c.tipo in TIPOS_TEXTO and not c.sensivel]
        partes += [f"({alvo(c).rotulo.format(t='r_' + c.nome)})" for c in cad.campos if c.tipo in ("ref", "terminal")]
        partes.append("t.id::text")
        where.append(f"concat_ws(' ', {', '.join(partes)}) ILIKE %s")
        params.append(f"%{busca}%")
    if cad.campo_data:
        if args.get("de"):
            where.append(f"t.{cad.campo_data} >= %s")
            params.append(args["de"])
        if args.get("ate"):
            where.append(f"t.{cad.campo_data} < (%s::date + 1)")
            params.append(args["ate"])
    for c in cad.campos:
        valor = args.get("f_" + c.nome)
        if not valor:
            continue
        if c.tipo in ("opcao", "texto"):
            where.append(f"t.{c.nome} = %s")
            params.append(valor)
        elif c.tipo == "opcoes":
            where.append(f"%s = ANY(t.{c.nome})")
            params.append(valor)
        elif c.tipo in ("ref", "terminal") and valor.isdigit():
            where.append(f"t.{c.nome} = %s")
            params.append(int(valor))
    from .pendencias import PENDENCIAS  # evitar import circular
    p = PENDENCIAS.get(args.get("pendencia", ""))
    if p and p["cadastro"] == cad.slug:
        where.append(p["where"])
    return where, params


def listar(cad, args, limite=50, offset=0):
    where, params = montar_filtros(cad, args)
    sql = select_completo(cad)
    if where:
        sql += " WHERE " + " AND ".join(where)
    total = consultar_um(f"SELECT count(*) AS n FROM ({sql}) s", params)["n"]
    sql += f" ORDER BY {cad.ordem} LIMIT {int(limite)} OFFSET {int(offset)}"
    return consultar(sql, params), total


def buscar(cad, id_):
    where, params = filtro_escopo(cad)
    where.insert(0, "t.id = %s")
    params.insert(0, id_)
    return consultar_um(select_completo(cad) + " WHERE " + " AND ".join(where), params)


def opcoes_ref(campo):
    """Itens para preencher um <select> de ligação."""
    ref = alvo(campo)
    where, params = ([], []) if ref.slug == "colaboradores" else filtro_escopo(ref)
    extra = ", t.terminal_id AS terminal" if ref.campo_terminal == "terminal_id" else ", NULL AS terminal"
    if ref.slug == "terminais":
        where.append("coalesce(t.ativo, 'SIM') = 'SIM'")
    if ref.slug == "colaboradores":
        where.append("coalesce(t.status, 'Ativo') <> 'Desligado'")
    sql = f"SELECT t.id, ({ref.rotulo.format(t='t')}) AS rotulo{extra} FROM {ref.slug} t"
    if where:
        sql += " WHERE " + " AND ".join(where)
    return consultar(sql + " ORDER BY 2", params)


def filhos_de(cad, linha):
    """Registros de outras tabelas que apontam para esta linha (ex.: itens do protocolo)."""
    resultado = []
    for slug_filho, campo in cad.filhos:
        filho = CADASTROS[slug_filho]
        linhas = consultar(select_completo(filho) + f" WHERE t.{campo} = %s ORDER BY {filho.ordem} LIMIT 200",
                           [linha["id"]])
        resultado.append({"cad": filho, "campo": campo, "linhas": linhas})
    return resultado


# ---------------------------------------------------------------------------
# VALORES PADRÃO E FORMULÁRIO
# ---------------------------------------------------------------------------
def valor_padrao(campo):
    p = campo.padrao
    u = g.usuario
    if p == "hoje":
        return agora().date()
    if p == "agora":
        return agora()
    if p == "hora":
        return agora().time()
    if p == "eu":
        return u["colaborador_id"]
    if p == "meu_terminal":
        return u["terminal_id"]
    return p


def linha_nova(cad, args):
    linha = {c.nome: valor_padrao(c) for c in cad.campos}
    for c in cad.campos:  # valores vindos do endereço (ex.: ?achado_id=5)
        if args.get(c.nome):
            try:
                linha[c.nome] = converter(c, args[c.nome])
            except ValueError:
                pass
    return linha


def converter(campo, bruto):
    """Texto do formulário -> valor Python. Levanta ValueError se for inválido."""
    if bruto is None:
        return None
    bruto = bruto.strip()
    if bruto == "":
        return None
    t = campo.tipo
    if t in ("numero", "dinheiro"):
        try:
            return Decimal(bruto.replace(".", "").replace(",", ".") if "," in bruto else bruto)
        except InvalidOperation:
            raise ValueError
    if t in ("inteiro", "ref", "terminal"):
        return int(bruto)
    if t == "data":
        return date.fromisoformat(bruto)
    if t == "hora":
        return time.fromisoformat(bruto)
    if t == "data_hora":
        return datetime.fromisoformat(bruto)
    if t == "opcao":
        if campo.opcoes and bruto not in campo.opcoes:
            raise ValueError
        return bruto
    if t == "cpf":
        numeros = "".join(ch for ch in bruto if ch.isdigit())
        if len(numeros) != 11:
            raise ValueError
        return f"{numeros[:3]}.{numeros[3:6]}.{numeros[6:9]}-{numeros[9:]}"
    return bruto


def pasta_arquivos():
    return current_app.config["PASTA_ARQUIVOS"]


def salvar_foto(arquivo):
    """Guarda a foto reduzida (máx. 1600 px) em JPEG. Devolve o caminho relativo."""
    try:
        img = ImageOps.exif_transpose(Image.open(arquivo.stream))
    except Exception:
        raise ValueError
    img = img.convert("RGB")
    img.thumbnail((1600, 1600))
    relativo = os.path.join(agora().strftime("%Y/%m"), uuid.uuid4().hex + ".jpg")
    destino = os.path.join(pasta_arquivos(), relativo)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    img.save(destino, "JPEG", quality=80)
    return relativo


def salvar_assinatura(data_url):
    prefixo = "data:image/png;base64,"
    if not data_url.startswith(prefixo):
        raise ValueError
    conteudo = base64.b64decode(data_url[len(prefixo):])
    relativo = os.path.join(agora().strftime("%Y/%m"), uuid.uuid4().hex + ".png")
    destino = os.path.join(pasta_arquivos(), relativo)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "wb") as f:
        f.write(conteudo)
    return relativo


def visivel(campo, linha):
    if not campo.mostrar_se:
        return True
    outro, valores = campo.mostrar_se
    v = linha.get(outro)
    if isinstance(v, list):
        return any(x in valores for x in v)
    return v in valores


def ler_formulario(cad, form, arquivos, antiga=None):
    """Lê o que a pessoa digitou. Devolve (dados, erros)."""
    dados, erros = {}, {}
    tid = terminal_restrito()
    for c in cad.campos:
        if c.calculado or c.tipo == "calc":
            continue
        if c.tipo == "terminal" and tid:
            dados[c.nome] = tid
            continue
        try:
            if c.tipo == "opcoes":
                dados[c.nome] = [v for v in form.getlist(c.nome) if v in (c.opcoes or [])] or None
            elif c.tipo == "refs":
                dados[c.nome] = [int(v) for v in form.getlist(c.nome) if v.isdigit()]
            elif c.tipo == "foto":
                arq = arquivos.get(c.nome)
                if arq and arq.filename:
                    dados[c.nome] = salvar_foto(arq)
                elif form.get(c.nome + "__apagar"):
                    dados[c.nome] = None
            elif c.tipo == "assinatura":
                bruto = form.get(c.nome, "")
                if bruto.startswith("data:"):
                    dados[c.nome] = salvar_assinatura(bruto)
                elif form.get(c.nome + "__apagar"):
                    dados[c.nome] = None
            else:
                bruto = form.get(c.nome)
                if c.sensivel and not eh_gestor() and antiga and not (bruto or "").strip():
                    continue  # campo oculto para esta pessoa: mantém o que já estava
                dados[c.nome] = converter(c, bruto)
        except ValueError:
            erros[c.nome] = "Valor inválido."
    linha = {**(antiga or {}), **dados}
    for c in cad.campos:
        if c.tipo == "calc" or c.calculado:
            continue
        if not visivel(c, linha):
            if c.tem_coluna:
                dados[c.nome] = None
            continue
        if c.obrigatorio and c.nome not in erros and linha.get(c.nome) in (None, "", []):
            erros[c.nome] = "Preencha este campo."
    return dados, erros


# ---------------------------------------------------------------------------
# GRAVAR
# ---------------------------------------------------------------------------
def _para_historico(cad, dados):
    saida = {}
    for k, v in dados.items():
        c = cad.campo(k)
        saida[k] = "(alterado)" if c and c.sensivel and v is not None else v
    return json.loads(json.dumps(saida, default=str))


def registrar_historico(cad, id_, acao, dados=None):
    executar("INSERT INTO historico (usuario_id, tabela, registro_id, acao, dados) VALUES (%s, %s, %s, %s, %s)",
             [g.usuario["id"] if g.usuario else None, cad.slug, id_, acao,
              json.dumps(_para_historico(cad, dados or {}))])


def gravar(cad, dados, id_=None, antiga=None, acao=None):
    """Insere (id_ vazio) ou atualiza. Roda as regras antes e depois."""
    linha = {**(antiga or {}), **dados}
    regras.antes_de_salvar(cad.slug, dados, linha)
    linha.update(dados)
    multiplos = {c.nome: dados.pop(c.nome) for c in cad.campos if c.tipo == "refs" and c.nome in dados}
    colunas = [k for k in dados if cad.campo(k) and cad.campo(k).tem_coluna]
    valores = [dados[k] for k in colunas]
    if id_:
        if colunas:
            sets = ", ".join(f"{k} = %s" for k in colunas)
            executar(f"UPDATE {cad.slug} SET {sets}, atualizado_em = localtimestamp WHERE id = %s", valores + [id_])
    else:
        nomes = ", ".join(colunas + ["criado_por"])
        marcas = ", ".join(["%s"] * (len(colunas) + 1))
        id_ = executar(f"INSERT INTO {cad.slug} ({nomes}) VALUES ({marcas}) RETURNING id",
                       valores + [g.usuario["id"]])["id"]
    for nome, ids in multiplos.items():
        tabela = f"{cad.slug}__{nome}"
        executar(f"DELETE FROM {tabela} WHERE registro_id = %s", [id_])
        for ref_id in set(ids):
            executar(f"INSERT INTO {tabela} (registro_id, ref_id) VALUES (%s, %s)", [id_, ref_id])
    registrar_historico(cad, id_, acao or ("editou" if antiga else "criou"), {**dados, **multiplos})
    regras.depois_de_salvar(cad.slug, id_, linha)
    return id_


def resolver_valor(v):
    if v == "hoje":
        return agora().date()
    if v == "agora":
        return agora()
    if v == "hora":
        return agora().time()
    if v == "eu":
        return g.usuario["colaborador_id"]
    return v


# ---------------------------------------------------------------------------
# MOSTRAR VALORES NA TELA
# ---------------------------------------------------------------------------
def mascarar(texto):
    texto = str(texto)
    return "•••" + texto[-2:] if len(texto) > 4 else "•••"


def numero_br(v, casas=None):
    if v is None:
        return ""
    if casas is not None:
        s = f"{v:,.{casas}f}"
    else:
        v = Decimal(v).normalize() if isinstance(v, Decimal) else v
        s = f"{v:,f}" if isinstance(v, Decimal) else f"{v:,}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def mostrar(campo, linha, ver_sensivel):
    """Valor pronto para aparecer na tela (texto simples)."""
    v = linha.get(campo.nome)
    if campo.tipo in ("ref", "terminal", "refs"):
        v = linha.get(campo.nome + "__rotulo")
    if v is None or v == "" or v == []:
        return ""
    if campo.sensivel and not ver_sensivel:
        return mascarar(v) if campo.tipo in ("cpf", "telefone", "texto") else "(oculto)"
    if isinstance(v, datetime):
        return v.strftime("%d/%m/%Y %H:%M")
    if isinstance(v, date):
        return v.strftime("%d/%m/%Y")
    if isinstance(v, time):
        return v.strftime("%H:%M")
    if campo.tipo == "dinheiro":
        return "R$ " + numero_br(v, 2)
    if isinstance(v, (Decimal, int, float)) and not isinstance(v, bool):
        return numero_br(v)
    if isinstance(v, list):
        return ", ".join(str(x) for x in v)
    return str(v)


def valor_input(campo, linha):
    """Valor no formato que o <input> do HTML entende."""
    v = linha.get(campo.nome)
    if v is None:
        return ""
    if campo.sensivel and not eh_gestor() and linha.get("id"):
        return ""
    if isinstance(v, datetime):
        return v.strftime("%Y-%m-%dT%H:%M")
    if isinstance(v, date):
        return v.isoformat()
    if isinstance(v, time):
        return v.strftime("%H:%M")
    if isinstance(v, Decimal):
        return format(v.normalize(), "f")
    return v
