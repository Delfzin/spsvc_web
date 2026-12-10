"""As "peças" que descrevem cada tela do sistema.

Pense assim: no AppSheet você abria a tabela e configurava cada coluna
(tipo, se é obrigatória, opções...). Aqui fazemos a mesma coisa, só que
escrevendo em Python, no arquivo catalogo.py, usando estas três peças:

- Campo:    uma coluna (ex.: "Data", "Terminal", "Foto").
- Acao:     um botão que muda a linha (ex.: "Registrar entrega da chave").
- Cadastro: uma tabela inteira com seus campos, botões e gráficos.

Tipos de campo que existem (o segundo valor é o tipo no PostgreSQL):
"""
from dataclasses import dataclass, field

TIPOS_SQL = {
    "texto": "text",
    "texto_longo": "text",
    "numero": "numeric",
    "inteiro": "integer",
    "dinheiro": "numeric(14,2)",
    "data": "date",
    "hora": "time",
    "data_hora": "timestamp",
    "opcao": "text",          # uma escolha de uma lista fixa
    "opcoes": "text[]",       # várias escolhas de uma lista fixa
    "email": "text",
    "telefone": "text",
    "cpf": "text",
    "foto": "text",           # guarda o caminho do arquivo da foto
    "assinatura": "text",     # assinatura desenhada na tela, salva como imagem
    "gps": "text",            # "latitude,longitude"
    "terminal": "bigint REFERENCES terminais(id)",
    "ref": "bigint REFERENCES {ref}(id)",   # ligação com outra tabela
    # "refs" (várias ligações) vira uma tabela de ligação separada.
    # "calc" não vira coluna: é calculado na hora com SQL.
}


@dataclass
class Campo:
    nome: str                      # nome da coluna no banco (sem acento/espaço)
    rotulo: str                    # como aparece na tela
    tipo: str = "texto"
    opcoes: list = None            # para "opcao"/"opcoes"
    ref: str = None                # para "ref"/"refs": qual cadastro
    obrigatorio: bool = False
    padrao: object = None          # "hoje", "agora", "hora", "eu" (colaborador logado) ou um valor
    mostrar_se: tuple = None       # ("campo", ["valor1", "valor2"])
    sensivel: bool = False         # dado pessoal sensível (LGPD): escondido de quem não é gestor
    calculado: bool = False        # preenchido pelo sistema (regras.py), não pela pessoa
    sql: str = None                # para "calc": expressão SQL (use t. para a linha)
    ajuda: str = None              # texto pequeno embaixo do campo

    @property
    def tem_coluna(self):
        return self.tipo not in ("calc", "refs")


@dataclass
class Acao:
    rotulo: str
    valores: dict                  # coluna -> novo valor ("hoje", "agora", "hora" ou valor fixo)
    se: object = None              # função(linha) -> True/False: quando o botão aparece
    confirmar: str = None          # pergunta antes de executar


@dataclass
class Cadastro:
    slug: str                      # nome da tabela no banco e no endereço da página
    titulo: str                    # ex.: "Leituras de hidrômetro"
    modulo: str
    campos: list
    item: str = "registro"         # nome de UMA linha, ex.: "leitura"
    lista: list = None             # colunas mostradas na lista
    rotulo: str = "'#' || {t}.id"  # SQL que dá o "nome" da linha quando outra tabela aponta para ela
    ordem: str = "t.id DESC"
    base: bool = False             # cadastro básico: só gestor/administrador altera
    filhos: list = field(default_factory=list)   # [("slug_filho", "campo_que_aponta_pra_mim")]
    acoes: list = field(default_factory=list)
    graficos: list = field(default_factory=list)  # [("Título", "agrupar_por", "medida")]
    terminal_via: tuple = None     # (campo_ref, cadastro_pai) quando o terminal está na tabela pai
    filho: bool = False            # só aparece dentro de outro cadastro
    descricao: str = None
    novo_titulo: str = None        # texto do botão de novo registro

    def campo(self, nome):
        for c in self.campos:
            if c.nome == nome:
                return c
        return None

    @property
    def campo_terminal(self):
        for c in self.campos:
            if c.tipo == "terminal":
                return c.nome
        return None

    @property
    def campo_data(self):
        for c in self.campos:
            if c.tipo in ("data", "data_hora"):
                return c.nome
        return None

    @property
    def colunas_lista(self):
        if self.lista:
            return [self.campo(n) or Campo(n, "Nº", "inteiro") for n in self.lista]
        visiveis = [c for c in self.campos
                    if not c.sensivel and c.tipo not in ("foto", "assinatura", "gps", "texto_longo", "refs")]
        return visiveis[:5]
