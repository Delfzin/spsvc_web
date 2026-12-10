"""Cria e atualiza as tabelas do banco a partir do catálogo.

Rodar:  flask --app spsvc atualizar-banco

Ele é "idempotente": pode rodar quantas vezes quiser. Só cria o que falta
(tabelas e colunas novas) e coloca os dados iniciais (terminais, regiões,
perguntas do checklist...) se a tabela estiver vazia. Nunca apaga nada.

Limite: se você MUDAR o tipo de um campo que já existe, faça a mudança
na mão no banco (ALTER TABLE ... ALTER COLUMN ... TYPE ...).
"""
from .banco import consultar, consultar_um, executar
from .campos import TIPOS_SQL
from .catalogo import CADASTROS
from .perguntas_inspecao import SECOES

TABELAS_FIXAS = """
CREATE TABLE IF NOT EXISTS usuarios (
    id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome          text NOT NULL,
    email         text NOT NULL UNIQUE,
    senha_hash    text NOT NULL,
    perfil        text NOT NULL CHECK (perfil IN ('operador', 'gestor', 'admin')),
    terminal_id   bigint REFERENCES terminais(id),
    colaborador_id bigint REFERENCES colaboradores(id),
    modulos       text[],          -- vazio = todos os módulos do perfil
    ativo         boolean NOT NULL DEFAULT true,
    criado_em     timestamp NOT NULL DEFAULT localtimestamp,
    ultimo_acesso timestamp
);

CREATE TABLE IF NOT EXISTS historico (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    quando      timestamp NOT NULL DEFAULT localtimestamp,
    usuario_id  bigint REFERENCES usuarios(id),
    tabela      text NOT NULL,
    registro_id bigint,
    acao        text NOT NULL,
    dados       jsonb
);
CREATE INDEX IF NOT EXISTS historico_registro ON historico (tabela, registro_id);

CREATE TABLE IF NOT EXISTS inspecao_secoes (
    id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    inspecao_id  bigint NOT NULL REFERENCES inspecoes(id) ON DELETE CASCADE,
    secao_ordem  integer NOT NULL,
    secao        text NOT NULL,
    situacao     text NOT NULL CHECK (situacao IN ('Inspecionar', 'Não aplica')),
    observacoes  text,
    foto_1 text, foto_2 text, foto_3 text,
    UNIQUE (inspecao_id, secao_ordem)
);

CREATE TABLE IF NOT EXISTS inspecao_respostas (
    id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    inspecao_id    bigint NOT NULL REFERENCES inspecoes(id) ON DELETE CASCADE,
    pergunta_id    bigint REFERENCES checklist_perguntas(id),
    pergunta_texto text NOT NULL,   -- cópia do texto, caso a pergunta mude depois
    resposta       text,
    UNIQUE (inspecao_id, pergunta_id)
);

CREATE UNIQUE INDEX IF NOT EXISTS terminais_sigla ON terminais (upper(sigla));
"""

TERMINAIS = [
    ("TAP", "Água Espraiada"), ("TBA", "Bandeira"), ("TCC", "Cantinho do Céu"), ("TCP", "Capelinha"),
    ("TGR", "Grajaú"), ("TGU", "Guarapiranga"), ("TJA", "Jardim Ângela"), ("TJD", "João Dias"),
    ("TMP", "Mar Paulista"), ("TPA", "Parelheiros"), ("TSA", "Santo Amaro"), ("TVA", "Varginha"),
    ("TEV", "Estação Varginha"),
]
# Pontos de leitura que existiam na lista do AppSheet
HIDROMETROS = [
    ("TAP", "Água Espraiada"), ("TBA", "Bandeira ADM"), ("TBA", "Bandeira Plat. 1 WC"),
    ("TCC", "Cantinho do Céu"), ("TCP", "Capelinha"), ("TGR", "Grajaú"), ("TGU", "Guarapiranga"),
    ("TJA", "Jardim Ângela"), ("TJD", "João Dias"), ("TMP", "Mar Paulista"), ("TPA", "Parelheiros"),
    ("TSA", "Santo Amaro Centro de Apoio"), ("TSA", "Santo Amaro Caixa d'Água"), ("TVA", "Varginha"),
    ("TEV", "Estação Varginha"),
]
MATERIAIS_DESCARTAVEIS = [
    "ALCOOL EM GEL", "SABONETE LIQUIDO", "SACO DE RESIDUOS 60 LITROS", "SACO DE RESIDUOS 100 LITROS AZUL",
    "SACO DE RESIDUOS 100 LITROS PRETO", "SACO DE RESIDUOS 200 LITROS MARROM",
    "SACO DE RESIDUOS 200 LITROS PRETO", "SACO DE RESIDUOS 200 LITROS AZUL",
]


def _ordem_criacao():
    """Cadastros na ordem certa: quem é apontado nasce antes de quem aponta."""
    feitos, ordem = set(), []

    def visitar(slug):
        if slug in feitos:
            return
        feitos.add(slug)
        for c in CADASTROS[slug].campos:
            alvo = "terminais" if c.tipo == "terminal" else c.ref
            if alvo and alvo != slug:
                visitar(alvo)
        ordem.append(slug)

    for slug in CADASTROS:
        visitar(slug)
    return ordem


def sql_criacao():
    """Monta o SQL completo (também usado para gerar docs/banco.sql)."""
    partes = []
    for slug in _ordem_criacao():
        cad = CADASTROS[slug]
        colunas = [
            "    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY",
            "    criado_em timestamp NOT NULL DEFAULT localtimestamp",
            "    criado_por bigint",
            "    atualizado_em timestamp",
        ]
        for c in cad.campos:
            if c.tem_coluna:
                tipo = TIPOS_SQL[c.tipo].format(ref=c.ref)
                colunas.append(f"    {c.nome} {tipo}")
        partes.append(f"-- {cad.titulo}\nCREATE TABLE IF NOT EXISTS {slug} (\n" + ",\n".join(colunas) + "\n);")
        for c in cad.campos:
            if c.tipo == "refs":
                partes.append(
                    f"CREATE TABLE IF NOT EXISTS {slug}__{c.nome} (\n"
                    f"    registro_id bigint NOT NULL REFERENCES {slug}(id) ON DELETE CASCADE,\n"
                    f"    ref_id bigint NOT NULL REFERENCES {c.ref}(id),\n"
                    f"    PRIMARY KEY (registro_id, ref_id)\n);")
    partes.append(TABELAS_FIXAS)
    return "\n\n".join(partes)


def atualizar():
    executar(sql_criacao())
    # Colunas novas (campos acrescentados no catálogo depois da 1ª criação)
    for slug in _ordem_criacao():
        for c in CADASTROS[slug].campos:
            if c.tem_coluna:
                tipo = TIPOS_SQL[c.tipo].format(ref=c.ref)
                executar(f"ALTER TABLE {slug} ADD COLUMN IF NOT EXISTS {c.nome} {tipo}")
        existe = consultar_um("SELECT 1 FROM pg_constraint WHERE conname = %s", [f"{slug}_criado_por_fk"])
        if not existe:
            executar(f"ALTER TABLE {slug} ADD CONSTRAINT {slug}_criado_por_fk "
                     f"FOREIGN KEY (criado_por) REFERENCES usuarios(id)")
        # Índices nas colunas de ligação deixam as listas rápidas
        for c in CADASTROS[slug].campos:
            if c.tipo in ("ref", "terminal"):
                executar(f"CREATE INDEX IF NOT EXISTS {slug}_{c.nome}_idx ON {slug} ({c.nome})")
    _dados_iniciais()


def _vazia(tabela):
    return consultar_um(f"SELECT count(*) AS n FROM {tabela}")["n"] == 0


def _dados_iniciais():
    if _vazia("regioes"):
        for nome in ["SUL", "EXPRESSO", "NORTE", "LESTE", "LANÇAS"]:
            executar("INSERT INTO regioes (nome) VALUES (%s)", [nome])
    if _vazia("terminais"):
        for sigla, nome in TERMINAIS:
            executar("INSERT INTO terminais (sigla, nome, ativo) VALUES (%s, %s, 'SIM')", [sigla, nome])
    ids = {r["sigla"]: r["id"] for r in consultar("SELECT id, sigla FROM terminais")}
    if _vazia("hidrometros"):
        for sigla, nome in HIDROMETROS:
            if sigla in ids:
                executar("INSERT INTO hidrometros (terminal_id, nome) VALUES (%s, %s)", [ids[sigla], nome])
    if _vazia("desc_materiais"):
        for ordem, nome in enumerate(MATERIAIS_DESCARTAVEIS, start=1):
            executar("INSERT INTO desc_materiais (nome, ordem) VALUES (%s, %s)", [nome, ordem])
    if _vazia("checklist_perguntas"):
        for s_ordem, (secao, perguntas) in enumerate(SECOES, start=1):
            for ordem, (pergunta, respostas) in enumerate(perguntas, start=1):
                executar("INSERT INTO checklist_perguntas (secao_ordem, secao, ordem, pergunta, respostas, ativa) "
                         "VALUES (%s, %s, %s, %s, %s, 'SIM')", [s_ordem, secao, ordem, pergunta, respostas])
