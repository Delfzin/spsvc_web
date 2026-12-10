"""CATÁLOGO: a descrição de TODAS as telas do sistema.

Este é o arquivo que você mais vai mexer. Cada `Cadastro(...)` vira:
  - uma tabela no banco de dados;
  - uma lista com busca e filtros;
  - um formulário para criar/editar;
  - uma página de detalhe (com botões e registros ligados);
  - uma página de gráficos (se tiver `graficos`).

Quer um campo novo? Acrescente um `Campo(...)` na lista e rode
`flask --app spsvc atualizar-banco`. Pronto.

Regras de cálculo (turno, consumo, status...) ficam em regras.py.
"""
from .campos import Acao, Cadastro, Campo

# ---------------------------------------------------------------------------
# Listas de opções usadas em mais de um lugar
# ---------------------------------------------------------------------------
SIM_NAO = ["SIM", "NÃO"]
TURNOS = ["1º TURNO", "2º TURNO", "3º TURNO"]
TURNOS_NOME = ["MANHÃ", "TARDE", "NOITE"]
EMPRESAS_ONIBUS = [
    "A2 TRANSPORTES", "CAMPO BELO", "GATUSA", "KBPX - PIONEIRA", "METROPOLE PAULISTA",
    "MOBI BRASIL", "TRANSWOLFF", "VIA SUDESTE", "VIAÇÃO GRAJAU", "MIRACATIBA", "TRANSCAP",
    "ALFARODOBUS", "SAMBAIBA", "AMBIENTAL", "SPTRANS (AQUATICO)", "BK",
    "INTERNACIONAL MARITIMA", "F. ANDREIS", "MAR FORT",
]
REGIOES = ["SUL", "EXPRESSO", "NORTE", "LESTE", "LANÇAS"]


def terminal(obrigatorio=True):
    """Campo padrão de terminal. Para o operador ele já vem preenchido e travado."""
    return Campo("terminal_id", "Terminal", "terminal", obrigatorio=obrigatorio, padrao="meu_terminal")


def funcionario(nome="funcionario_id", rotulo="Funcionário", padrao="eu", obrigatorio=False):
    return Campo(nome, rotulo, "ref", ref="colaboradores", padrao=padrao, obrigatorio=obrigatorio)


def fotos(qtd, prefixo="foto", rotulo="Foto"):
    return [Campo(f"{prefixo}_{i}", f"{rotulo} {i}", "foto") for i in range(1, qtd + 1)]


# ---------------------------------------------------------------------------
# MÓDULOS (os "botões grandes" da tela inicial)
# perfil_minimo: quem pode ver (operador < gestor < admin)
# ---------------------------------------------------------------------------
MODULOS = [
    {"slug": "operacao", "titulo": "Operação dos terminais", "icone": "🚌", "perfil_minimo": "operador",
     "paineis": [("Painel Hidrômetro", "leituras_hidrometro"), ("Painel Antifumo", "orientacoes_fumantes"),
                 ("Painel PcD", "atendimentos_pcd"), ("Painel Mal Súbito", "atendimentos_mal_subito")]},
    {"slug": "achados", "titulo": "Achados e perdidos", "icone": "🎒", "perfil_minimo": "operador"},
    {"slug": "bicicletario", "titulo": "Bicicletário", "icone": "🚲", "perfil_minimo": "operador",
     "paineis": [("Painel Bicicletário", "bike_movimentos")]},
    {"slug": "pessoas", "titulo": "Pessoas perdidas", "icone": "🧒", "perfil_minimo": "operador"},
    {"slug": "descartaveis", "titulo": "Materiais descartáveis", "icone": "🧴", "perfil_minimo": "operador"},
    {"slug": "materiais", "titulo": "Almoxarifado de manutenção", "icone": "📦", "perfil_minimo": "operador",
     "paineis": [("Painel de Estoque", "estoque")]},
    {"slug": "seguranca", "titulo": "Segurança do trabalho", "icone": "🦺", "perfil_minimo": "operador"},
    {"slug": "esit", "titulo": "e-SIT (inspeção predial e elétrica)", "icone": "⚡", "perfil_minimo": "operador"},
    {"slug": "epis", "titulo": "EPIs", "icone": "🧤", "perfil_minimo": "operador"},
    {"slug": "cadastros", "titulo": "Cadastros gerais", "icone": "🗂️", "perfil_minimo": "gestor"},
]

CADASTROS = {}


def cadastro(**kw):
    c = Cadastro(**kw)
    CADASTROS[c.slug] = c
    return c


# ===========================================================================
# CADASTROS GERAIS (base para o resto)
# ===========================================================================
cadastro(
    slug="regioes", titulo="Regiões", item="região", modulo="cadastros", base=True,
    rotulo="{t}.nome", ordem="t.nome",
    campos=[Campo("nome", "Nome", obrigatorio=True)],
)
cadastro(
    slug="terminais", titulo="Terminais", item="terminal", modulo="cadastros", base=True,
    descricao="Cadastro único de terminais. Todo o sistema usa a SIGLA (TAP, TBA...).",
    rotulo="{t}.sigla", ordem="t.sigla",
    campos=[
        Campo("sigla", "Sigla", obrigatorio=True, ajuda="Ex.: TAP. Única para cada terminal."),
        Campo("nome", "Nome", obrigatorio=True),
        Campo("regiao_id", "Região", "ref", ref="regioes"),
        Campo("ativo", "Ativo?", "opcao", opcoes=SIM_NAO, padrao="SIM"),
    ],
)
cadastro(
    slug="colaboradores", titulo="Colaboradores", item="colaborador", modulo="cadastros", base=True,
    descricao="Junta as 3 bases antigas: Funcionários (manutenção), Colaboradores SPSUL e Ativos (Lanças).",
    rotulo="coalesce({t}.re || ' - ', '') || {t}.nome", ordem="t.nome",
    lista=["nome", "re", "equipe", "funcao", "terminal_id", "status"],
    campos=[
        Campo("nome", "Nome", obrigatorio=True),
        Campo("re", "RE (matrícula)"),
        Campo("equipe", "Equipe", "opcao", opcoes=["Operação SPSUL", "Manutenção", "Lanças", "Outra"], obrigatorio=True),
        Campo("funcao", "Função / cargo", ajuda="Ex.: Agente, Técnico, Engenheiro, Encarregado, Eletrotécnico"),
        Campo("regiao_id", "Região", "ref", ref="regioes"),
        Campo("terminal_id", "Terminal (semana)", "terminal"),
        Campo("terminal_fds_id", "Terminal (fim de semana)", "ref", ref="terminais"),
        Campo("turno", "Turno", "opcao", opcoes=["Manhã", "Tarde", "Noite", "Integral"]),
        Campo("letra_escala", "Letra da escala", "opcao", opcoes=["A", "B", "C"]),
        Campo("status", "Situação", "opcao", opcoes=["Ativo", "Afastado", "Desligado"], padrao="Ativo"),
        Campo("email", "E-mail", "email"),
        Campo("telefone", "Telefone", "telefone", sensivel=True),
        Campo("rg", "RG", sensivel=True),
        Campo("cpf", "CPF", "cpf", sensivel=True),
        Campo("data_nascimento", "Data de nascimento", "data", sensivel=True),
        Campo("data_admissao", "Admissão", "data"),
        Campo("data_demissao", "Demissão", "data"),
        Campo("venc_nr10", "Vencimento NR-10", "data"),
        Campo("venc_nr18", "Vencimento NR-18", "data"),
        Campo("venc_nr33", "Vencimento NR-33", "data"),
        Campo("venc_nr35", "Vencimento NR-35", "data"),
        Campo("venc_sep", "Vencimento SEP", "data"),
        Campo("venc_brigadista", "Vencimento brigadista", "data"),
        Campo("ult_curso_dea", "Último curso DEA", "data"),
        Campo("tam_uniforme", "Tamanho calça/camisa"),
        Campo("tam_bota", "Tamanho da bota", "inteiro"),
        Campo("foto", "Foto", "foto", sensivel=True),
    ],
    graficos=[("Por equipe", "equipe", "contagem"), ("Por terminal", "terminal_id", "contagem")],
)

# ===========================================================================
# OPERAÇÃO DOS TERMINAIS
# ===========================================================================
cadastro(
    slug="hidrometros", titulo="Hidrômetros (pontos de leitura)", item="hidrômetro", modulo="operacao", base=True,
    rotulo="{t}.nome", ordem="t.nome",
    campos=[terminal(), Campo("nome", "Nome do ponto", obrigatorio=True)],
)
cadastro(
    slug="leituras_hidrometro", titulo="Hidrômetro", item="leitura", modulo="operacao",
    descricao="Leitura de 2 em 2 horas. O consumo é calculado sozinho (leitura − leitura anterior do mesmo ponto).",
    lista=["terminal_id", "hidrometro_id", "data", "horario", "leitura", "consumo"],
    ordem="t.data DESC, t.horario DESC",
    campos=[
        terminal(),
        Campo("hidrometro_id", "Ponto de leitura", "ref", ref="hidrometros", obrigatorio=True),
        Campo("data", "Data", "data", padrao="hoje", obrigatorio=True),
        Campo("horario", "Horário", "opcao", obrigatorio=True,
              opcoes=["02:00", "04:00", "06:00", "08:00", "10:00", "12:00", "14:00", "16:00",
                      "18:00", "20:00", "22:00", "23:59"]),
        Campo("leitura", "Leitura do hidrômetro (m³)", "numero", obrigatorio=True),
        Campo("leitura_anterior", "Leitura anterior", "numero", calculado=True),
        Campo("consumo", "Consumo (m³)", "numero", calculado=True),
        Campo("observacao", "Observação", "texto_longo"),
    ],
    graficos=[("Consumo por dia (m³)", "dia:data", "soma:consumo"),
              ("Consumo por ponto (m³)", "hidrometro_id", "soma:consumo"),
              ("Consumo por terminal (m³)", "terminal_id", "soma:consumo")],
)
cadastro(
    slug="comercios", titulo="Comércios / quiosques", item="comércio", modulo="operacao", base=True,
    rotulo="{t}.nome", ordem="t.nome",
    campos=[terminal(), Campo("nome", "Nome", obrigatorio=True), Campo("codigo", "Código / ID"),
            Campo("area", "Área"), Campo("plataforma", "Plataforma"), Campo("foto", "Foto do quiosque", "foto")],
)
cadastro(
    slug="leituras_energia", titulo="Leitura elétrica dos quiosques", item="leitura", modulo="operacao",
    lista=["terminal_id", "comercio_id", "data_hora", "leitura", "consumo"],
    campos=[
        terminal(),
        Campo("comercio_id", "Comércio", "ref", ref="comercios", obrigatorio=True),
        Campo("data_hora", "Data e hora", "data_hora", padrao="agora", obrigatorio=True),
        Campo("leitura", "Leitura (kWh)", "numero", obrigatorio=True),
        Campo("leitura_anterior", "Leitura anterior", "numero", calculado=True),
        Campo("consumo", "Consumo (kWh)", "numero", calculado=True),
        Campo("foto", "Foto do relógio", "foto"),
    ],
    graficos=[("Consumo por comércio (kWh)", "comercio_id", "soma:consumo"),
              ("Consumo por mês (kWh)", "mes:data_hora", "soma:consumo")],
)
cadastro(
    slug="atendimentos_mal_subito", titulo="Atendimento mal súbito", item="atendimento", modulo="operacao",
    lista=["data", "hora_inicio", "terminal_id", "turno", "ocorrencias"],
    campos=[
        Campo("data", "Data", "data", padrao="hoje", obrigatorio=True),
        Campo("hora_inicio", "Horário de início", "hora", padrao="hora", obrigatorio=True),
        terminal(),
        Campo("turno", "Turno", "opcao", opcoes=TURNOS, calculado=True),
        Campo("nome", "Nome da pessoa atendida", sensivel=True),
        Campo("idade", "Idade", "inteiro"),
        Campo("sexo", "Sexo", "opcao", opcoes=["Feminino", "Masculino", "Prefere não informar"]),
        Campo("documento", "Documento de identificação", sensivel=True),
        Campo("endereco", "Endereço", sensivel=True),
        Campo("ocorrencias", "Ocorrência", "opcoes", obrigatorio=True, opcoes=[
            "Ansiedade / Pânico", "Convulsão", "Desmaio", "Distúrbio de pressão arterial",
            "Dores generalizadas", "Lesão/Escoriações", "Náusea", "Problemas respiratórios",
            "Queda em mesmo nível", "Queda em altura", "Substâncias tóxicas", "Vômito", "Outras"]),
        Campo("descricao_1", "1ª descrição", "texto_longo"),
        Campo("funcionarios", "Funcionários que atenderam", "refs", ref="colaboradores"),
        Campo("transporte", "Meio de transporte utilizado", "opcao", opcoes=["Coletivo", "Samu", "Outros", "Se recusou"]),
        Campo("descricao_2", "2ª descrição", "texto_longo"),
        Campo("hora_final", "Horário final", "hora", padrao="hora"),
        Campo("tempo", "Tempo de atendimento", calculado=True),
        Campo("recusa", "Declaração de recusa (DRA)", mostrar_se=("transporte", ["Se recusou"])),
        Campo("foto_dra", "Foto da DRA", "foto", sensivel=True, mostrar_se=("transporte", ["Se recusou"])),
    ],
    graficos=[("Por terminal", "terminal_id", "contagem"), ("Por tipo de ocorrência", "ocorrencias", "contagem"),
              ("Por turno", "turno", "contagem"), ("Por mês", "mes:data", "contagem")],
)
cadastro(
    slug="atendimentos_pcd", titulo="Atendimento PcD", item="atendimento", modulo="operacao",
    lista=["data", "inicio", "terminal_id", "codigo", "destino"],
    campos=[
        Campo("data", "Data", "data", padrao="hoje", obrigatorio=True),
        Campo("inicio", "Início", "hora", padrao="hora", obrigatorio=True),
        Campo("turno", "Turno", "opcao", opcoes=TURNOS, calculado=True),
        terminal(),
        Campo("codigo", "Tipo de deficiência", "opcao", obrigatorio=True, opcoes=[
            "A - Deficiente Visual", "B - Deficiente Físico C/ Cadeira de Rodas",
            "C - Deficiente Físico S/ Cadeira de Rodas", "D - Deficiência Não Visível (Oculta)"]),
        Campo("nome", "Nome da pessoa", sensivel=True),
        Campo("local", "Local de origem"),
        Campo("destino", "Destino"),
        Campo("hora_fim", "Hora do fim", "hora"),
        Campo("tempo", "Tempo de atendimento", calculado=True),
        funcionario(),
    ],
    graficos=[("Por terminal", "terminal_id", "contagem"), ("Por tipo", "codigo", "contagem"),
              ("Por turno", "turno", "contagem"), ("Por mês", "mes:data", "contagem")],
)
cadastro(
    slug="sanitarios", titulo="Sanitários (WCs)", item="sanitário", modulo="operacao", base=True,
    rotulo="{t}.nome", ordem="t.nome",
    campos=[terminal(), Campo("nome", "Nome do WC", obrigatorio=True)],
)
cadastro(
    slug="lavacoes_wc", titulo="Lavação de WCs", item="lavação", modulo="operacao",
    lista=["terminal_id", "sanitario_id", "inicio", "termino"],
    campos=[
        terminal(),
        Campo("sanitario_id", "WC", "ref", ref="sanitarios", obrigatorio=True),
        Campo("inicio", "Início", "data_hora", obrigatorio=True),
        Campo("termino", "Término", "data_hora", padrao="agora"),
        Campo("enceradeira", "Usou enceradeira?", "opcao", opcoes=SIM_NAO),
        Campo("hidrojateadora", "Usou hidrojateadora?", "opcao", opcoes=SIM_NAO),
        Campo("observacao", "Observação", "texto_longo"),
    ],
    graficos=[("Por WC", "sanitario_id", "contagem"), ("Por dia", "dia:inicio", "contagem")],
)
cadastro(
    slug="locais_fumo", titulo="Locais (orientação fumantes)", item="local", modulo="operacao", base=True,
    rotulo="{t}.nome", ordem="t.nome",
    campos=[terminal(), Campo("nome", "Local", obrigatorio=True)],
)
cadastro(
    slug="orientacoes_fumantes", titulo="Orientação a fumantes", item="orientação", modulo="operacao",
    lista=["data_hora", "terminal_id", "local_id", "tipo", "acatou"],
    campos=[
        Campo("data_hora", "Data e hora", "data_hora", padrao="agora", obrigatorio=True),
        terminal(),
        Campo("local_id", "Local", "ref", ref="locais_fumo"),
        Campo("tipo", "Quem foi orientado", "opcao", obrigatorio=True, opcoes=[
            "USUARIO", "OPERADOR", "COMERCIANTE", "AMBULANTE", "TERCEIRIZADO / OUTROS", "SPTRANS"]),
        Campo("empresa", "Empresa", "opcao", opcoes=EMPRESAS_ONIBUS, mostrar_se=("tipo", ["OPERADOR"])),
        funcionario("quem_orientou_id", "Quem orientou"),
        Campo("acatou", "Acatou?", "opcao", opcoes=SIM_NAO, obrigatorio=True),
        Campo("resistencia", "Houve resistência?", "opcao", opcoes=SIM_NAO),
        Campo("foto", "Imagem", "foto"),
        Campo("observacoes", "Observações", "texto_longo"),
    ],
    graficos=[("Acatou?", "acatou", "contagem"), ("Por tipo", "tipo", "contagem"),
              ("Por local", "local_id", "contagem"), ("Por dia", "dia:data_hora", "contagem")],
)
cadastro(
    slug="sugestoes", titulo="Sugestão / reclamação / elogio", item="manifestação", modulo="operacao",
    lista=["data", "terminal_id", "tipo", "assunto"],
    campos=[
        Campo("data", "Data", "data", padrao="hoje", obrigatorio=True),
        terminal(),
        Campo("tipo", "Tipo", "opcao", opcoes=["Sugestão", "Reclamação", "Elogio"], obrigatorio=True),
        Campo("turno", "Turno", "opcao", opcoes=["1º", "2º", "3º"]),
        Campo("nome", "Nome", sensivel=True),
        Campo("rg", "RG", sensivel=True),
        Campo("endereco", "Endereço (rua, nº, complemento)", sensivel=True),
        Campo("bairro", "Bairro"),
        Campo("cep", "CEP", sensivel=True),
        Campo("cidade", "Cidade"),
        Campo("estado", "Estado"),
        Campo("email", "E-mail", "email", sensivel=True),
        Campo("celular", "Celular", "telefone", sensivel=True),
        Campo("assunto", "Assunto", obrigatorio=True),
        Campo("historico", "Histórico", "texto_longo", obrigatorio=True),
        funcionario("atendente_id", "Atendente"),
        funcionario("supervisor_id", "Supervisor", padrao=None),
    ],
    graficos=[("Por tipo", "tipo", "contagem"), ("Por terminal", "terminal_id", "contagem")],
)


def _acionamento(slug, titulo, quem):
    """Zoonoses e Comércio informal têm o mesmo formato."""
    return cadastro(
        slug=slug, titulo=titulo, item="acionamento", modulo="operacao",
        lista=["data", "hora_acionamento", "terminal_id", "cadastro_operacional"],
        campos=[
            terminal(),
            Campo("data", "Data", "data", padrao="hoje", obrigatorio=True),
            *( [Campo("hora_constatado", "Horário constatado", "hora", padrao="hora"),
                Campo("hora_orientacao", "Horário da orientação", "hora", padrao="hora")] if quem == "VTR" else [] ),
            Campo("hora_acionamento", "Horário do acionamento", "hora", padrao="hora"),
            Campo("chegada", f"Horário de chegada ({quem})", "hora", ajuda="Deixe vazio se não chegou."),
            Campo("hora_saida", f"Horário de saída ({quem})", "hora"),
            Campo("cadastro_operacional", "Cadastro operacional"),
            Campo("observacao", "Observação", "texto_longo"),
            Campo("cftv", "Imagens do CFTV arquivadas?", "opcao", opcoes=SIM_NAO, padrao="NÃO"),
            Campo("camera", "Câmera nº", mostrar_se=("cftv", ["SIM"])),
            Campo("cftv_inicio", "Imagens: início", "hora", mostrar_se=("cftv", ["SIM"])),
            Campo("cftv_termino", "Imagens: término", "hora", mostrar_se=("cftv", ["SIM"])),
        ],
        graficos=[("Por terminal", "terminal_id", "contagem"), ("Por mês", "mes:data", "contagem")],
    )


_acionamento("zoonoses", "Acionamento Zoonoses", "Zoonoses")
_acionamento("comercio_informal", "Comércio informal", "VTR")

cadastro(
    slug="claviculario", titulo="Claviculário (chaves)", item="retirada de chave", modulo="operacao",
    novo_titulo="Registrar retirada de chave",
    lista=["data", "terminal_id", "sala", "nome", "status"],
    campos=[
        terminal(),
        Campo("data", "Data da retirada", "data", padrao="hoje", obrigatorio=True),
        Campo("hora_retirada", "Horário da retirada", "hora", padrao="hora", obrigatorio=True),
        Campo("nome", "Quem retirou", obrigatorio=True),
        Campo("empresa", "Empresa"),
        Campo("sala", "Nº da sala / chave", obrigatorio=True),
        funcionario("entregou_id", "Funcionário que entregou a chave"),
        Campo("data_devolucao", "Data da devolução", "data"),
        Campo("hora_devolucao", "Horário da devolução", "hora"),
        funcionario("recebeu_id", "Funcionário que recebeu de volta", padrao=None),
        Campo("observacoes", "Observações", "texto_longo"),
        Campo("status", "Situação", "opcao", opcoes=["PENDENTE", "DEVOLVIDA"], calculado=True),
    ],
    acoes=[Acao("Registrar devolução da chave",
                {"data_devolucao": "hoje", "hora_devolucao": "hora", "recebeu_id": "eu", "status": "DEVOLVIDA"},
                se=lambda l: l["status"] != "DEVOLVIDA")],
)
cadastro(
    slug="interrupcoes", titulo="Controle de interrupção (água/energia)", item="interrupção", modulo="operacao",
    lista=["terminal_id", "tipo", "inicio", "retorno"],
    campos=[
        terminal(),
        Campo("tipo", "Interrupção", "opcao", opcoes=["Fornecimento de Água", "Fornecimento de Energia"], obrigatorio=True),
        Campo("inicio", "Início da interrupção", "data_hora", padrao="agora", obrigatorio=True),
        Campo("retorno", "Retorno", "data_hora"),
        Campo("obs", "Observação", "texto_longo"),
    ],
    acoes=[Acao("Registrar retorno agora", {"retorno": "agora"}, se=lambda l: not l["retorno"])],
    graficos=[("Por tipo", "tipo", "contagem"), ("Por terminal", "terminal_id", "contagem")],
)
cadastro(
    slug="rdos", titulo="RDO (relatório diário)", item="RDO", modulo="operacao",
    lista=["data", "turno", "terminal_id", "emitente"],
    campos=[
        terminal(),
        Campo("turno", "Turno", "opcao", opcoes=TURNOS_NOME, obrigatorio=True),
        Campo("data", "Data", "data", padrao="hoje", obrigatorio=True),
        funcionario("emitente_id", "Emitente"),
        Campo("encarregado", "Encarregado"),
        funcionario("supervisor_id", "Supervisor de terminal", padrao=None),
        funcionario("gerente_id", "Gerente", padrao=None),
        Campo("registro_sim", "Nº registro SIM"),
        Campo("vig_encarregado", "Vigilância: encarregado/líder"),
        Campo("vig_supervisor", "Vigilância: supervisor/engenheiro"),
        Campo("limp_encarregado", "Limpeza: encarregado/líder"),
        Campo("limp_supervisor", "Limpeza: supervisor/engenheiro"),
        Campo("man_encarregado", "Manutenção: encarregado/líder"),
        Campo("man_supervisor", "Manutenção: supervisor/engenheiro"),
        Campo("bil_encarregado", "Bilheteria: encarregado/líder"),
        Campo("bil_supervisor", "Bilheteria: supervisor/engenheiro"),
        Campo("cam_rdc", "CAM RDC"),
        Campo("rdc", "RDC", "texto_longo"),
        Campo("ocorrencias", "Ocorrências", "texto_longo"),
    ],
)
cadastro(
    slug="residuos", titulo="Controle de resíduos", item="coleta", modulo="operacao",
    lista=["data_retirada", "terminal_id", "sacos_nao_reciclavel", "sacos_reciclavel", "mtr"],
    campos=[
        terminal(),
        Campo("data_retirada", "Data da retirada", "data", padrao="hoje", obrigatorio=True),
        Campo("hora_retirada", "Hora da retirada", "hora", padrao="hora"),
        Campo("sacos_nao_reciclavel", "Sacos 100L NÃO recicláveis", "inteiro"),
        Campo("sacos_reciclavel", "Sacos 100L recicláveis", "inteiro"),
        Campo("mtr", "MTR"),
        funcionario("acompanhado_por_id", "Acompanhado por"),
        Campo("responsavel_coleta", "Responsável pela coleta"),
        Campo("placa", "Placa do caminhão"),
    ],
    graficos=[("Sacos não recicláveis por mês", "mes:data_retirada", "soma:sacos_nao_reciclavel"),
              ("Sacos recicláveis por mês", "mes:data_retirada", "soma:sacos_reciclavel")],
)
cadastro(
    slug="ocorrencias_ambientais", titulo="Ocorrências ambientais", item="ocorrência", modulo="operacao",
    lista=["data_hora", "terminal_id", "tipo", "criticidade"],
    campos=[
        Campo("data_hora", "Data e hora do apontamento", "data_hora", padrao="agora", obrigatorio=True),
        terminal(),
        Campo("tipo", "Tipo de ocorrência", "opcao", obrigatorio=True, opcoes=[
            "Cor errada do saco de resíduo no coletor", "Alocação errada de resíduos no abrigo",
            "Coletor de resíduos transbordando", "Derramamento de óleo coletivo", "Queda de árvore",
            "Animal atropelado", "Vazamento de água em grande volume"]),
        Campo("localizacao", "Localização exata"),
        Campo("criticidade", "Criticidade", "opcao", opcoes=["Baixa", "Média", "Alta"], obrigatorio=True),
        *fotos(2),
        Campo("observacoes", "Observações", "texto_longo"),
    ],
    graficos=[("Por tipo", "tipo", "contagem"), ("Por criticidade", "criticidade", "contagem")],
)

# ===========================================================================
# ACHADOS E PERDIDOS
# ===========================================================================
cadastro(
    slug="achados", titulo="Itens achados", item="item achado", modulo="achados",
    novo_titulo="Registrar item achado",
    rotulo="'#' || {t}.id || ' ' || left({t}.descricao, 40)",
    lista=["id", "data", "terminal_id", "categoria", "descricao", "localizacao", "status"],
    campos=[
        terminal(),
        Campo("categoria", "Categoria", "opcao", opcoes=["Objeto", "Documento", "Eletrônico", "Diverso"], obrigatorio=True),
        Campo("data", "Data", "data", padrao="hoje", obrigatorio=True),
        Campo("horario", "Horário", "hora", padrao="hora"),
        Campo("descricao", "Descrição", "texto_longo", obrigatorio=True),
        Campo("local_achado", "Onde foi achado"),
        Campo("num_documento", "Nº do documento", sensivel=True, mostrar_se=("categoria", ["Documento"])),
        Campo("nome_documento", "Nome no documento", sensivel=True, mostrar_se=("categoria", ["Documento"])),
        *fotos(3),
        Campo("localizacao", "Onde está guardado", "opcao",
              opcoes=["Terminal", "Central de Achados e Perdidos"], padrao="Terminal"),
        funcionario(),
        Campo("status", "Situação", "opcao", opcoes=["Perdido", "Devolvido", "Doado", "Descartado"],
              padrao="Perdido", calculado=True),
    ],
    filhos=[("achados_saidas", "achado_id")],
    acoes=[Acao("Transferir para a Central", {"localizacao": "Central de Achados e Perdidos"},
                se=lambda l: l["localizacao"] != "Central de Achados e Perdidos" and l["status"] == "Perdido",
                confirmar="Confirmar a transferência para a Central de Achados e Perdidos?")],
    graficos=[("Por situação", "status", "contagem"), ("Por categoria", "categoria", "contagem"),
              ("Por terminal", "terminal_id", "contagem")],
)
cadastro(
    slug="achados_saidas", titulo="Devolução / doação / descarte", item="saída", modulo="achados", filho=True,
    terminal_via=("achado_id", "achados"),
    lista=["data_hora", "achado_id", "tipo", "nome"],
    campos=[
        Campo("achado_id", "Item", "ref", ref="achados", obrigatorio=True),
        Campo("tipo", "O que aconteceu", "opcao", opcoes=["Devolvido", "Doado", "Descartado"], obrigatorio=True),
        Campo("data_hora", "Data e hora", "data_hora", padrao="agora", obrigatorio=True),
        Campo("nome", "Nome de quem retirou", sensivel=True, mostrar_se=("tipo", ["Devolvido"])),
        Campo("cpf", "CPF", "cpf", sensivel=True, mostrar_se=("tipo", ["Devolvido"])),
        Campo("celular", "Celular", "telefone", sensivel=True, mostrar_se=("tipo", ["Devolvido"])),
        Campo("email", "E-mail", "email", sensivel=True, mostrar_se=("tipo", ["Devolvido"])),
        Campo("foto_canhoto", "Foto do canhoto assinado", "foto", sensivel=True),
        funcionario(),
    ],
)

# ===========================================================================
# BICICLETÁRIO
# ===========================================================================
cadastro(
    slug="bike_vagas", titulo="Vagas do bicicletário", item="vaga", modulo="bicicletario", base=True,
    rotulo="{t}.nome", ordem="t.nome",
    campos=[terminal(), Campo("nome", "Vaga", obrigatorio=True), Campo("situacao", "Situação")],
)
cadastro(
    slug="bike_usuarios", titulo="Usuários do bicicletário", item="usuário", modulo="bicicletario",
    descricao="Contém dados pessoais sensíveis (LGPD). Só gestores veem CPF, raça, gênero e documentos.",
    rotulo="'Nº ' || {t}.id || ' - ' || {t}.nome", ordem="t.nome",
    lista=["id", "nome", "terminal_id", "status", "termo_atualizado"],
    campos=[
        Campo("nome", "Nome", obrigatorio=True),
        Campo("cpf", "CPF", "cpf", sensivel=True, obrigatorio=True),
        Campo("genero", "Gênero", "opcao", opcoes=["Masculino", "Feminino", "Prefiro não informar"], sensivel=True),
        Campo("raca", "Cor/raça", "opcao", opcoes=["Preto", "Pardo", "Branco", "Amarelo", "Indígena", "Prefiro não informar"], sensivel=True),
        Campo("email", "E-mail", "email", sensivel=True),
        Campo("celular", "Celular", "telefone", sensivel=True),
        Campo("cep", "CEP", sensivel=True),
        Campo("data_nascimento", "Data de nascimento", "data", sensivel=True),
        Campo("foto_documento", "Foto do documento", "foto", sensivel=True),
        Campo("foto_comprovante", "Foto do comprovante de residência", "foto", sensivel=True),
        Campo("foto_usuario", "Foto do usuário", "foto", sensivel=True),
        terminal(),
        Campo("termo_atualizado", "Termo assinado/atualizado?", "opcao", opcoes=SIM_NAO),
        Campo("status", "Situação do cadastro", "opcao", opcoes=["ATIVO", "BLOQUEADO", "CANCELADO"], padrao="ATIVO"),
        Campo("pendencia", "Pendência", "opcao", opcoes=[
            "Cartão não devolvido/danificado", "Prazo vencido 1x - 24h", "Prazo vencido 2x - 2 semanas",
            "Prazo vencido 3x - 1 mês", "Prazo vencido 4x - 2 meses", "Prazo vencido 5x - 4 meses",
            "CADASTRO CANCELADO"]),
        Campo("id_api_smt", "ID na API SMT", "inteiro"),
        Campo("gps", "Local do cadastro", "gps"),
    ],
    filhos=[("bike_movimentos", "usuario_id"), ("bike_ocorrencias", "usuario_id")],
    graficos=[("Por situação", "status", "contagem"), ("Por terminal", "terminal_id", "contagem")],
)
cadastro(
    slug="bike_movimentos", titulo="Entrada e retirada de bicicletas", item="entrada", modulo="bicicletario",
    novo_titulo="Registrar entrada de bicicleta",
    lista=["data_entrada", "hora_entrada", "terminal_id", "usuario_id", "vaga_id", "status"],
    ordem="t.data_entrada DESC, t.hora_entrada DESC",
    campos=[
        terminal(),
        Campo("usuario_id", "Usuário", "ref", ref="bike_usuarios", obrigatorio=True),
        Campo("data_entrada", "Data de entrada", "data", padrao="hoje", obrigatorio=True),
        Campo("hora_entrada", "Horário de entrada", "hora", padrao="hora", obrigatorio=True),
        Campo("vaga_id", "Vaga", "ref", ref="bike_vagas"),
        Campo("foto_bicicleta", "Foto da bicicleta", "foto"),
        Campo("etiqueta", "Etiqueta / lacre"),
        funcionario(),
        Campo("destino", "Destino", "opcao", opcoes=["Santo Amaro", "Retirada"]),
        Campo("data_retirada", "Data da retirada", "data"),
        Campo("hora_retirada", "Horário da retirada", "hora"),
        Campo("status", "Situação", "opcao", opcoes=["Pendente", "Ok"], calculado=True),
    ],
    acoes=[Acao("Registrar retirada", {"destino": "Retirada", "data_retirada": "hoje",
                                       "hora_retirada": "hora", "status": "Ok"},
                se=lambda l: l["status"] != "Ok")],
    graficos=[("Entradas por dia", "dia:data_entrada", "contagem"), ("Por terminal", "terminal_id", "contagem"),
              ("Situação", "status", "contagem")],
)
cadastro(
    slug="bike_ocorrencias", titulo="Ocorrências e penalidades", item="ocorrência", modulo="bicicletario",
    terminal_via=None,
    lista=["data_hora", "usuario_id", "ocorrencia", "status"],
    campos=[
        Campo("data_hora", "Data e hora", "data_hora", padrao="agora", obrigatorio=True),
        Campo("usuario_id", "Usuário", "ref", ref="bike_usuarios", obrigatorio=True),
        terminal(),
        Campo("ocorrencia", "Ocorrência", obrigatorio=True),
        Campo("punicao", "Punição"),
        Campo("penalidade", "Penalidade atual (nº de vezes)", "inteiro"),
        Campo("data_liberacao", "Data de liberação", "data"),
        funcionario(),
        Campo("observacao", "Observação", "texto_longo"),
        Campo("status", "Situação", "opcao", opcoes=["Em aberto", "Cumprida", "Cancelada"], padrao="Em aberto"),
    ],
)

# ===========================================================================
# PESSOAS PERDIDAS
# ===========================================================================
cadastro(
    slug="pp_responsaveis", titulo="Responsáveis / família", item="responsável", modulo="pessoas",
    rotulo="{t}.nome", ordem="t.nome",
    campos=[
        Campo("nome", "Nome do responsável", obrigatorio=True),
        Campo("tipo_documento", "Tipo de documento", "opcao", opcoes=["RG", "CPF"]),
        Campo("numero_documento", "Nº do documento", sensivel=True),
        Campo("foto_documento", "Foto do documento", "foto", sensivel=True),
        Campo("telefone", "Telefone", "telefone", sensivel=True),
        Campo("telefone_2", "Telefone complementar", "telefone", sensivel=True),
        Campo("email", "E-mail", "email", sensivel=True),
        Campo("contato_extra", "Contato extra: nome"),
        Campo("contato_extra_tel", "Contato extra: telefone", "telefone", sensivel=True),
        Campo("contato_extra_parentesco", "Contato extra: parentesco"),
    ],
)
cadastro(
    slug="pp_pessoas", titulo="Pessoas perdidas", item="pessoa", modulo="pessoas",
    descricao="Pode envolver menores e PcD: dados protegidos pela LGPD.",
    rotulo="{t}.nome", ordem="t.id DESC",
    lista=["nome", "responsavel_id", "pcd"],
    campos=[
        Campo("nome", "Nome", obrigatorio=True),
        Campo("data_nascimento", "Data de nascimento", "data", sensivel=True),
        Campo("tipo_documento", "Tipo de documento", "opcao", opcoes=["RG", "CPF"]),
        Campo("numero_documento", "Nº do documento", sensivel=True),
        Campo("foto_documento", "Foto do documento", "foto", sensivel=True),
        Campo("responsavel_id", "Responsável", "ref", ref="pp_responsaveis"),
        Campo("pcd", "É pessoa com deficiência?", "opcao", opcoes=SIM_NAO, padrao="NÃO"),
        Campo("descricao_pcd", "Descrição (PcD)", "texto_longo", sensivel=True, mostrar_se=("pcd", ["SIM"])),
        Campo("tem_endereco", "Informar endereço?", "opcao", opcoes=SIM_NAO, padrao="NÃO"),
        Campo("endereco", "Endereço (rua, nº, complemento)", sensivel=True, mostrar_se=("tem_endereco", ["SIM"])),
        Campo("bairro", "Bairro", mostrar_se=("tem_endereco", ["SIM"])),
        Campo("cep", "CEP", sensivel=True, mostrar_se=("tem_endereco", ["SIM"])),
    ],
    filhos=[("pp_ocorrencias", "pessoa_id")],
)
cadastro(
    slug="pp_ocorrencias", titulo="Ocorrências de pessoas perdidas", item="ocorrência", modulo="pessoas",
    lista=["horario", "terminal_id", "pessoa_id", "acionou_agente"],
    campos=[
        terminal(),
        Campo("pessoa_id", "Pessoa", "ref", ref="pp_pessoas", obrigatorio=True),
        Campo("horario", "Data e hora", "data_hora", padrao="agora", obrigatorio=True),
        Campo("local", "Local da ocorrência", "texto_longo"),
        Campo("foto", "Foto", "foto", sensivel=True),
        funcionario(),
        Campo("acionou_agente", "Acionou agente social?", "opcao", opcoes=SIM_NAO, padrao="NÃO"),
        Campo("agentes", "Quem foi acionado", "opcoes", opcoes=["SAMU", "GCM", "OUTRO"], mostrar_se=("acionou_agente", ["SIM"])),
        Campo("protocolo_gcm", "Protocolo GCM", mostrar_se=("acionou_agente", ["SIM"])),
        Campo("agente_gcm", "Agente GCM", mostrar_se=("acionou_agente", ["SIM"])),
        Campo("protocolo_samu", "Protocolo SAMU", mostrar_se=("acionou_agente", ["SIM"])),
        Campo("agente_samu", "Agente SAMU", mostrar_se=("acionou_agente", ["SIM"])),
        Campo("outro_nome", "Outro: nome", mostrar_se=("acionou_agente", ["SIM"])),
        Campo("outro_protocolo", "Outro: protocolo", mostrar_se=("acionou_agente", ["SIM"])),
        Campo("outro_agente", "Outro: agente", mostrar_se=("acionou_agente", ["SIM"])),
        Campo("desfecho", "Desfecho", "texto_longo"),
    ],
    graficos=[("Por terminal", "terminal_id", "contagem"), ("Por mês", "mes:horario", "contagem")],
)

# ===========================================================================
# MATERIAIS DESCARTÁVEIS POR TERMINAL
# ===========================================================================
cadastro(
    slug="desc_materiais", titulo="Materiais descartáveis", item="material", modulo="descartaveis", base=True,
    rotulo="{t}.nome", ordem="t.ordem NULLS LAST, t.nome",
    campos=[
        Campo("nome", "Nome do material", obrigatorio=True),
        Campo("unidades_por_fardo", "Unidades por fardo/caixa", "inteiro",
              ajuda="Usado no Pedido do Mês. Vazio = pedir em unidades."),
        Campo("ordem", "Ordem na lista", "inteiro"),
    ],
)
_estoque = "(SELECT coalesce(sum(quantidade),0) FROM desc_recebimentos r WHERE r.item_id = t.id) - " \
           "(SELECT coalesce(sum(quantidade),0) FROM desc_retiradas s WHERE s.item_id = t.id)"
cadastro(
    slug="desc_itens", titulo="Estoque por terminal", item="item de estoque", modulo="descartaveis",
    descricao="O estoque é calculado: tudo que foi recebido − tudo que foi retirado.",
    rotulo="(SELECT sigla FROM terminais WHERE id={t}.terminal_id) || ' - ' || (SELECT nome FROM desc_materiais WHERE id={t}.material_id)",
    ordem="t.terminal_id, (SELECT ordem FROM desc_materiais m WHERE m.id = t.material_id) NULLS LAST",
    lista=["terminal_id", "material_id", "estoque", "minimo_mes", "situacao", "pedido_fardos"],
    campos=[
        terminal(),
        Campo("material_id", "Material", "ref", ref="desc_materiais", obrigatorio=True),
        Campo("minimo_mes", "Mínimo por mês", "inteiro", obrigatorio=True),
        Campo("limite_alerta", "Avisar quando chegar em", "inteiro", obrigatorio=True),
        Campo("estoque", "Estoque atual", "calc", sql=_estoque),
        Campo("situacao", "Situação", "calc",
              sql=f"CASE WHEN ({_estoque}) <= t.limite_alerta THEN 'ACABANDO' ELSE 'OK' END"),
        Campo("pedido", "Pedido do mês (unidades)", "calc", sql=f"greatest(0, t.minimo_mes - ({_estoque}))"),
        Campo("pedido_fardos", "Pedido do mês (fardos)", "calc",
              sql=f"ceil(greatest(0, t.minimo_mes - ({_estoque}))::numeric / "
                  f"coalesce((SELECT nullif(unidades_por_fardo,0) FROM desc_materiais m WHERE m.id = t.material_id), 1))"),
    ],
    filhos=[("desc_recebimentos", "item_id"), ("desc_retiradas", "item_id")],
)
cadastro(
    slug="desc_recebimentos", titulo="Recebimentos", item="recebimento", modulo="descartaveis",
    terminal_via=("item_id", "desc_itens"),
    lista=["data", "item_id", "tipo", "quantidade"],
    campos=[
        Campo("item_id", "Item", "ref", ref="desc_itens", obrigatorio=True),
        Campo("data", "Data", "data_hora", padrao="agora", obrigatorio=True),
        Campo("tipo", "Tipo", "opcao", opcoes=["Recebido", "Estoque Inicial", "Ajuste de Saldo"], padrao="Recebido"),
        Campo("quantidade", "Quantidade", "inteiro", obrigatorio=True, ajuda="Para ajuste negativo, use número negativo."),
        funcionario("cadastrado_por_id", "Cadastrado por"),
        funcionario("conferido_por_id", "Conferido por", padrao=None),
    ],
)
cadastro(
    slug="desc_retiradas", titulo="Retiradas", item="retirada", modulo="descartaveis",
    terminal_via=("item_id", "desc_itens"),
    lista=["data", "item_id", "turno", "quantidade", "entregue_para"],
    campos=[
        Campo("item_id", "Item", "ref", ref="desc_itens", obrigatorio=True),
        Campo("data", "Data", "data_hora", padrao="agora", obrigatorio=True),
        Campo("turno", "Turno", "opcao", opcoes=["Manhã", "Tarde", "Noite"], calculado=True),
        Campo("tipo", "Tipo", "opcao", opcoes=["Retirada", "Ajuste de Saldo"], padrao="Retirada"),
        Campo("quantidade", "Quantidade", "inteiro", obrigatorio=True),
        funcionario("cadastrado_por_id", "Cadastrado por"),
        Campo("entregue_para", "Entregue para"),
    ],
    graficos=[("Retiradas por item", "item_id", "soma:quantidade"), ("Por turno", "turno", "soma:quantidade")],
)

# ===========================================================================
# ALMOXARIFADO DE MANUTENÇÃO (materiais)
# ===========================================================================
cadastro(
    slug="planilhao", titulo="Planilhão (O.S., compras e locação)", item="linha", modulo="materiais",
    descricao="Planejamento de O.S./compras/locação. Hoje é alimentado de fora; aqui dá para consultar e dar o 'check' de recebimento.",
    rotulo="coalesce({t}.num_os::text, '') || ' ' || coalesce(left({t}.descricao, 40), '')",
    lista=["data_inclusao", "terminal_id", "num_os", "descricao", "qtde", "check_status"],
    campos=[
        Campo("data_inclusao", "Data de inclusão", "data", padrao="hoje"),
        Campo("mes_ref", "Mês ref. da O.S."),
        Campo("servico_preventiva", "Serviço preventiva"),
        Campo("item_num", "#"),
        terminal(obrigatorio=False),
        Campo("regiao_id", "Região", "ref", ref="regioes"),
        Campo("num_os", "Nº O.S.", "inteiro"),
        Campo("num_ci", "Nº CI", "inteiro"),
        Campo("ci_erpflex", "CI ERPFLEX"),
        Campo("grupo", "Grupo"),
        Campo("subgrupo", "Subgrupo"),
        Campo("descricao", "Descrição", obrigatorio=True),
        Campo("unidade", "Unidade"),
        Campo("qtde", "Quantidade", "numero"),
        Campo("custo_unit", "Custo unitário", "dinheiro"),
        Campo("custo_total", "Custo total", "dinheiro"),
        Campo("entrega_inicio", "Início da entrega", "data"),
        Campo("entrega_fim", "Fim da entrega", "data"),
        Campo("status_planejamento", "Status planejamento"),
        Campo("obs", "Obs.", "texto_longo"),
        Campo("status_obra", "Status obra"),
        Campo("inicio_obra", "Início da obra", "data"),
        Campo("status_estoque", "Status estoque"),
        Campo("ok", "Tipo", "opcao", opcoes=["NA", "2.COMPRAR", "3.LOCAÇÃO"]),
        Campo("status_pc", "Status PC"),
        Campo("data_pc", "Data PC", "data"),
        Campo("fornecedor", "Fornecedor"),
        Campo("pedido_compras", "Pedido de compras"),
        Campo("local_entrega", "Local de entrega"),
        Campo("nota_fiscal", "Nota fiscal"),
        Campo("data_boleto", "Recebimento do boleto", "data"),
        Campo("valor_unit_pc", "Valor unit. PC", "dinheiro"),
        Campo("valor_total_pc", "Valor total PC", "dinheiro"),
        Campo("previsao_entrega", "Previsão de entrega", "data"),
        Campo("status_entrega", "Status entrega"),
        Campo("protocolo_saida", "Protocolo saída estoque"),
        Campo("retorno_protocolo", "Retorno protocolo saída"),
        Campo("obs_locacao", "Observações / contratos de locação", "texto_longo"),
        Campo("contrato_inicio", "Início do contrato", "data"),
        Campo("contrato_fim", "Término do contrato", "data"),
        Campo("solicitacao_retirada", "Solicitação de retirada", "data"),
        Campo("status_locacao", "Status locação"),
        Campo("prazo", "Prazo"),
        Campo("acao_reuniao", "Ação reunião diária", "texto_longo"),
        Campo("status_reuniao", "Status reunião diária"),
        Campo("check_status", "Check", "opcao", opcoes=["Aguardando", "Recebido", "Divergente", "Em uso"], padrao="Aguardando"),
        Campo("tipo_ressalva", "Tipo de ressalva", "opcao", mostrar_se=("check_status", ["Divergente"]),
              opcoes=["Quantidade diferente", "Especificação diferente", "Quantidade e Especificação diferentes"]),
        Campo("qtd_recebida", "Quantidade recebida", "numero", mostrar_se=("check_status", ["Divergente"])),
        Campo("observacoes", "Observações do recebimento", "texto_longo"),
        Campo("dia_hora_check", "Dia e hora do check", "data_hora"),
        Campo("data_acao", "Data da ação", "data"),
        Campo("local_acao", "Local da ação"),
    ],
    acoes=[
        Acao("Marcar como recebido", {"check_status": "Recebido", "dia_hora_check": "agora"},
             se=lambda l: l["check_status"] in (None, "Aguardando") and l["ok"] != "3.LOCAÇÃO"),
        Acao("Marcar como em uso (locação)", {"check_status": "Em uso", "dia_hora_check": "agora"},
             se=lambda l: l["check_status"] in (None, "Aguardando") and l["ok"] == "3.LOCAÇÃO"),
        Acao("Desfazer check", {"check_status": "Aguardando", "dia_hora_check": None},
             se=lambda l: l["check_status"] in ("Recebido", "Em uso")),
    ],
    graficos=[("Por check", "check_status", "contagem"), ("Por terminal", "terminal_id", "contagem")],
)
cadastro(
    slug="recebimentos_material", titulo="Recebimento de material/equipamento", item="recebimento", modulo="materiais",
    lista=["data", "tipo", "terminal_id", "corretiva_preventiva", "nota_fiscal"],
    campos=[
        Campo("tipo", "Material ou equipamento?", "opcao", opcoes=["Material", "Equipamento"], obrigatorio=True),
        funcionario(),
        terminal(),
        Campo("corretiva_preventiva", "Corretiva ou preventiva", "opcao", opcoes=["Corretiva", "Preventiva", "Requalificação"]),
        Campo("rm", "RM", mostrar_se=("corretiva_preventiva", ["Corretiva"])),
        Campo("os", "O.S.", mostrar_se=("corretiva_preventiva", ["Preventiva", "Requalificação"])),
        Campo("data", "Data", "data_hora", padrao="agora", obrigatorio=True),
        Campo("codigo_barras", "Código de barras / chave da NF", ajuda="No celular, use o leitor de código do teclado."),
        Campo("nota_fiscal", "Nota fiscal", calculado=True, ajuda="Calculada a partir da chave de acesso."),
        Campo("fornecedor_mat", "Fornecedor", mostrar_se=("tipo", ["Material"])),
        Campo("material_completo", "Material completo?", "opcao", opcoes=["Sim", "Não"], mostrar_se=("tipo", ["Material"])),
        Campo("foto_material_1", "Foto do material 1", "foto", mostrar_se=("tipo", ["Material"])),
        Campo("foto_material_2", "Foto do material 2", "foto", mostrar_se=("tipo", ["Material"])),
        Campo("foto_material_3", "Foto do material 3", "foto", mostrar_se=("tipo", ["Material"])),
        Campo("foto_comprovante", "Foto do comprovante", "foto", mostrar_se=("tipo", ["Material"])),
        Campo("contrato", "Contrato", mostrar_se=("tipo", ["Equipamento"])),
        Campo("fornecedor_loc", "Fornecedor (locação)", mostrar_se=("tipo", ["Equipamento"])),
        Campo("equipamento_completo", "Equipamento completo?", "opcao", opcoes=["Sim", "Não"], mostrar_se=("tipo", ["Equipamento"])),
        Campo("equipamento_bom_estado", "Equipamento em bom estado?", "opcao", opcoes=["Sim", "Não"], mostrar_se=("tipo", ["Equipamento"])),
        Campo("foto_equip_1", "Foto do equipamento 1", "foto", mostrar_se=("tipo", ["Equipamento"])),
        Campo("foto_equip_2", "Foto do equipamento 2", "foto", mostrar_se=("tipo", ["Equipamento"])),
        Campo("foto_equip_3", "Foto do equipamento 3", "foto", mostrar_se=("tipo", ["Equipamento"])),
        Campo("foto_checklist", "Foto do checklist", "foto", mostrar_se=("tipo", ["Equipamento"])),
        Campo("observacoes", "Observações", "texto_longo"),
        Campo("tratativa", "Tratativa", "opcao", opcoes=[
            "Aceitar parcial e devolver itens errados para o fornecedor",
            "Aceitar parcial e devolver itens errados para o canteiro", "Aceitar total", "Rejeitar total"]),
    ],
)
cadastro(
    slug="estoque", titulo="Estoque (por RM / sala)", item="item de estoque", modulo="materiais",
    rotulo="coalesce({t}.rm, '') || ' ' || coalesce({t}.descricao_ci, '')",
    lista=["terminal_id", "rm", "descricao_ci", "quantidade", "endereco", "conferencia"],
    campos=[
        Campo("regiao_id", "Região", "ref", ref="regioes"),
        Campo("rm", "RM"),
        terminal(obrigatorio=False),
        Campo("num_ci", "Nº CI"),
        Campo("quantidade", "Quantidade", "numero"),
        Campo("qt_atual", "Quantidade atual", "numero"),
        Campo("unidade", "Unidade"),
        Campo("descricao_ci", "Descrição CI", obrigatorio=True),
        Campo("data_abertura_sm", "Abertura da SM", "data"),
        Campo("nivel", "Nível"),
        Campo("prazo_interno", "Vencimento do prazo interno", "data"),
        Campo("status_sm", "Status SM"),
        Campo("conferencia", "Conferência de estoque", "opcao", opcoes=[
            "1.ESTOQUE", "2.COMPRAR", "3.EST. RESERVADO", "4.CONSERTO", "5.LOCAÇÃO", "6.EXTINTORES", "7.MANGUEIRAS"]),
        Campo("endereco", "Endereço (sala/prateleira)"),
    ],
    acoes=[Acao("Marcar: 1.ESTOQUE", {"conferencia": "1.ESTOQUE"}),
           Acao("Marcar: 2.COMPRAR", {"conferencia": "2.COMPRAR"}),
           Acao("Marcar: 3.EST. RESERVADO", {"conferencia": "3.EST. RESERVADO"})],
    graficos=[("Por conferência", "conferencia", "contagem"), ("Por terminal", "terminal_id", "contagem"),
              ("Por endereço (sala)", "endereco", "contagem")],
)
cadastro(
    slug="base_ci", titulo="Base CI (endereços)", item="produto", modulo="materiais", base=True,
    rotulo="coalesce({t}.ci::text || ' - ', '') || {t}.produto", ordem="t.produto",
    lista=["ci", "produto", "quantidade_atual", "localizacao", "local"],
    campos=[
        Campo("produto", "Produto", obrigatorio=True),
        Campo("ci", "CI", "inteiro"),
        Campo("quantidade_atual", "Quantidade atual", "numero"),
        Campo("quantidade_prev", "Quantidade prevista", "numero"),
        Campo("custo_std", "Custo padrão", "dinheiro"),
        Campo("peso_bruto", "Peso bruto", "numero"),
        Campo("localizacao", "Localização física"),
        Campo("ponto_pedido", "Ponto de pedido"),
        Campo("local", "Local"),
        Campo("alteracao", "Última alteração", "data_hora"),
        Campo("check_revisao", "Check revisão"),
    ],
    acoes=[Acao("Marcar alteração agora", {"alteracao": "agora"})],
)
cadastro(
    slug="catalogo", titulo="Catálogo de produtos", item="produto", modulo="materiais", base=True,
    rotulo="{t}.ci || ' - ' || {t}.produto", ordem="t.produto",
    lista=["ci", "produto", "categoria", "localizacao"],
    campos=[
        Campo("produto", "Produto", obrigatorio=True),
        Campo("ci", "CI", obrigatorio=True),
        Campo("localizacao", "Localização"),
        Campo("imagem", "Imagem", "foto"),
        Campo("categoria", "Categoria", "opcao", opcoes=[
            "HIDRAULICA", "BEBEDOUROS", "BOMBAS", "BOTAS E BOTINAS", "EQUIPAMENTOS E FERRAMENTAS", "CIVIL",
            "ELETRICA", "CAPACETES E LUVAS", "MASCARAS OCULOS E PROTETORES", "EXTINTORES", "UNIFORMES",
            "CACAMBA", "EPC", "HIDRANTES", "CAMINHOES E TRATORES", "SINALIZACAO", "LIMPEZA", "CONSERTO",
            "MAQUINAS", "ROUPAS ESPECIAIS", "PAPELARIA DO ESCRITORIO", "CINTOS E TRAVAS", "EPI"]),
        Campo("grupo", "Grupo", "opcao", opcoes=["Hidráulica", "Elétrica"]),
        Campo("descricao", "Descrição", "texto_longo"),
        Campo("medidas", "Medidas"),
        Campo("peso", "Peso"),
    ],
)
cadastro(
    slug="protocolos", titulo="Protocolos de entrega", item="protocolo", modulo="materiais",
    rotulo="{t}.numero", lista=["numero", "data_envio", "regiao_resp", "corr_prev", "conf_estoque"],
    campos=[
        Campo("numero", "Nº do protocolo", obrigatorio=True),
        Campo("data_envio", "Data de envio", "data", padrao="hoje"),
        Campo("regiao_resp", "Região responsável", "opcao", opcoes=["SUL", "EXPRESSO", "NORTE", "LESTE"]),
        Campo("regiao", "Região / destino"),
        Campo("kg_total", "Peso total (kg)", "numero"),
        Campo("corr_prev", "Corretiva/preventiva", "opcao", opcoes=["CORRETIVA", "PREVENTIVA"]),
        Campo("assinatura_transp", "Assinatura do transportador", "assinatura"),
        funcionario("resp_receb_id", "Responsável pelo recebimento", padrao=None),
        Campo("assinatura_term", "Assinatura no terminal", "assinatura"),
        Campo("conf_estoque", "Conferência do estoque", "opcao", opcoes=["PENDENTE", "CONCLUÍDO"], padrao="PENDENTE"),
    ],
    filhos=[("protocolo_itens", "protocolo_id")],
    acoes=[Acao("Concluir conferência", {"conf_estoque": "CONCLUÍDO"}, se=lambda l: l["conf_estoque"] != "CONCLUÍDO")],
)
cadastro(
    slug="protocolo_itens", titulo="Itens de protocolo", item="item", modulo="materiais", filho=True,
    lista=["protocolo_id", "terminal_id", "rm", "descricao_ci", "qtde", "status"],
    campos=[
        Campo("protocolo_id", "Protocolo", "ref", ref="protocolos", obrigatorio=True),
        Campo("regiao", "Região", "opcao", opcoes=REGIOES),
        terminal(obrigatorio=False),
        Campo("rm", "RM"),
        Campo("descricao_ci", "Descrição CI", obrigatorio=True),
        Campo("fornecedor", "Fornecedor"),
        Campo("local_entrega", "Local de entrega"),
        Campo("nivel", "Nível"),
        Campo("data", "Data", "data", padrao="hoje"),
        Campo("unidade", "Unidade"),
        Campo("qtde", "Quantidade", "numero"),
        Campo("kg", "Peso (kg)", "numero"),
        Campo("data_protocolo", "Data do protocolo", "data"),
        Campo("status", "Situação", "opcao", opcoes=["PENDENTE", "CONFERIDO", "ENTREGUE", "ERRO"], padrao="PENDENTE"),
        Campo("data_hora_terminal", "Recebido no terminal em", "data_hora"),
        Campo("corr_prev", "Corretiva/preventiva", "opcao", opcoes=["CORRETIVA", "PREVENTIVA"]),
    ],
    acoes=[Acao("Conferido no estoque", {"status": "CONFERIDO"}),
           Acao("Entregue no terminal", {"status": "ENTREGUE", "data_hora_terminal": "agora"}),
           Acao("Erro na entrega", {"status": "ERRO", "data_hora_terminal": "agora"})],
)

# ===========================================================================
# SEGURANÇA DO TRABALHO
# ===========================================================================
def _equipe_seg():
    return [
        Campo("data", "Data", "data_hora", padrao="agora", obrigatorio=True),
        Campo("prev_corr", "Preventiva/corretiva", "opcao", opcoes=["PREVENTIVA", "CORRETIVA"], obrigatorio=True),
        terminal(),
        Campo("os", "O.S."),
        funcionario("tecnico_id", "Técnico", obrigatorio=True),
        funcionario("engenheiro_id", "Engenheiro", padrao=None),
        Campo("equipe", "Equipe (encarregados, eletrotécnicos, agentes)", "refs", ref="colaboradores"),
    ]


cadastro(
    slug="inspecoes", titulo="Inspeção de segurança", item="inspeção", modulo="seguranca",
    descricao="Depois de criar, use o botão 'Preencher checklist' (8 seções com SIM/NÃO/N.A./CORRIGIDO).",
    lista=["data", "terminal_id", "prev_corr", "tecnico_id"],
    campos=[*_equipe_seg(), Campo("assinatura", "Assinatura", "assinatura"), Campo("gps", "Localização", "gps")],
    graficos=[("Por terminal", "terminal_id", "contagem"), ("Por mês", "mes:data", "contagem")],
)
cadastro(
    slug="checklist_perguntas", titulo="Perguntas do checklist de inspeção", item="pergunta", modulo="seguranca", base=True,
    rotulo="{t}.pergunta", ordem="t.secao_ordem, t.ordem",
    lista=["secao_ordem", "secao", "ordem", "pergunta"],
    campos=[
        Campo("secao_ordem", "Nº da seção", "inteiro", obrigatorio=True),
        Campo("secao", "Seção", obrigatorio=True),
        Campo("ordem", "Ordem", "inteiro", obrigatorio=True),
        Campo("pergunta", "Pergunta", "texto_longo", obrigatorio=True),
        Campo("respostas", "Respostas possíveis", "opcoes", opcoes=["SIM", "NÃO", "N.A.", "CORRIGIDO"]),
        Campo("ativa", "Ativa?", "opcao", opcoes=SIM_NAO, padrao="SIM"),
    ],
)
for _slug, _titulo in (("vistorias", "Vistoria"), ("orientacoes_seg", "Orientação de segurança")):
    cadastro(
        slug=_slug, titulo=_titulo, item=_titulo.lower(), modulo="seguranca",
        lista=["data", "terminal_id", "prev_corr", "tecnico_id"],
        campos=[*_equipe_seg(), Campo("observacoes", "Observações", "texto_longo"), *fotos(6),
                Campo("assinatura", "Assinatura", "assinatura"), Campo("gps", "Localização", "gps")],
        graficos=[("Por terminal", "terminal_id", "contagem"), ("Por mês", "mes:data", "contagem")],
    )

# ===========================================================================
# e-SIT (inspeção predial e elétrica)
# ===========================================================================
cadastro(
    slug="esit_itens", titulo="e-SIT: itens de inspeção predial", item="item", modulo="esit",
    descricao="Cada local tem itens a inspecionar. Use os botões OK / NOK / N.A. Para QR code: imprima o link da página filtrada pelo local.",
    rotulo="{t}.local || ' - ' || left({t}.item, 40)",
    lista=["terminal_id", "local", "item", "status", "resposta", "data_inspecao"],
    campos=[
        terminal(),
        Campo("grupo_local", "Grupo do local"),
        Campo("local", "Local", obrigatorio=True),
        Campo("categoria", "Categoria"),
        Campo("item", "Item", "texto_longo", obrigatorio=True),
        Campo("descricao", "Descrição"),
        Campo("status", "Status", "opcao", opcoes=["Pendente", "Realizado"], padrao="Pendente"),
        funcionario("responsavel_id", "Responsável", padrao=None),
        Campo("resposta", "Resposta", "opcao", opcoes=["Sim - OK", "Não - NOK", "Não Aplica - NA"]),
        Campo("foto", "Foto", "foto"),
        Campo("motivo_falha", "Motivo da falha", "opcao", mostrar_se=("resposta", ["Não - NOK"]), opcoes=[
            "Desgaste por uso", "Entupido", "Equipamento/máquina inoperante", "Furto/Vandalismo", "Limpeza",
            "Quebrado", "Vazamento"]),
        Campo("com_sm", "Com SM?", "opcao", opcoes=SIM_NAO),
        Campo("obs", "Obs.", "texto_longo"),
        Campo("data_inspecao", "Data da inspeção", "data_hora"),
    ],
    acoes=[Acao("OK", {"resposta": "Sim - OK", "status": "Realizado", "data_inspecao": "agora"}),
           Acao("NOK", {"resposta": "Não - NOK", "status": "Realizado", "data_inspecao": "agora"}),
           Acao("N.A.", {"resposta": "Não Aplica - NA", "status": "Realizado", "data_inspecao": "agora"})],
    graficos=[("Por resposta", "resposta", "contagem"), ("Motivos de falha", "motivo_falha", "contagem"),
              ("Por terminal", "terminal_id", "contagem")],
)
cadastro(
    slug="avaliacoes", titulo="e-SIT: avaliação de locais", item="avaliação", modulo="esit",
    lista=["terminal_id", "local", "item", "nota", "data_avaliacao"],
    campos=[
        terminal(),
        Campo("grupo_local", "Grupo do local"),
        Campo("local", "Local", obrigatorio=True),
        Campo("categoria", "Categoria"),
        Campo("item", "Item", obrigatorio=True),
        Campo("cargo", "Cargo de quem avalia"),
        Campo("status", "Status", "opcao", opcoes=["Realizado", "Pendente"], padrao="Realizado"),
        Campo("data_avaliacao", "Data da avaliação", "data_hora", padrao="agora"),
        Campo("nota", "Nota", "opcao", opcoes=["10", "9", "8", "7", "6", "5", "4", "3", "2", "1", "NA"]),
        Campo("foto", "Foto", "foto"),
        Campo("obs", "Observação", "texto_longo"),
        Campo("vira_preventiva", "Vira preventiva?", "opcao", opcoes=[
            "Não", "Sim - Baixa urgência", "Sim - Média urgência", "Sim - Alta urgência"]),
    ],
    graficos=[("Por nota", "nota", "contagem"), ("Vira preventiva?", "vira_preventiva", "contagem"),
              ("Por local", "local", "contagem")],
)
cadastro(
    slug="equipamentos_eletricos", titulo="Equipamentos elétricos", item="equipamento", modulo="esit",
    rotulo="{t}.nome", ordem="t.nome",
    lista=["terminal_id", "nome", "tipo", "local", "proxima_prev"],
    campos=[
        terminal(),
        Campo("nome", "Equipamento (identificação)", obrigatorio=True),
        Campo("tipo", "Tipo"),
        Campo("marca", "Marca"),
        Campo("serie", "Nº de série"),
        Campo("modelo", "Modelo"),
        Campo("potencia", "Potência"),
        Campo("tensao", "Tensão"),
        Campo("frequencia", "Frequência"),
        Campo("corrente", "Corrente"),
        Campo("data_fabricacao", "Data de fabricação"),
        Campo("fabricante", "Fabricante"),
        Campo("local", "Local"),
        Campo("proxima_prev", "Próxima preventiva", "data"),
        Campo("data_laudo", "Último laudo gerado em", "data_hora"),
    ],
    filhos=[("inspecoes_eletricas", "equipamento_id"), ("ocorrencias_equipamento", "equipamento_id")],
    acoes=[Acao("Gerar laudo (marcar data)", {"data_laudo": "agora"})],
)
cadastro(
    slug="inspecoes_eletricas", titulo="Inspeções de equipamentos", item="inspeção", modulo="esit", filho=True,
    terminal_via=("equipamento_id", "equipamentos_eletricos"),
    lista=["data", "equipamento_id", "tipo_inspecao", "inspecao", "resposta"],
    campos=[
        Campo("equipamento_id", "Equipamento", "ref", ref="equipamentos_eletricos", obrigatorio=True),
        Campo("tipo", "Tipo"),
        Campo("tipo_inspecao", "Tipo de inspeção", "opcao", opcoes=["Conformidade", "Medição", "Atividade", "Situação"]),
        Campo("inspecao", "Inspeção", obrigatorio=True),
        Campo("resposta_conf", "Resposta (conformidade)", "opcao", opcoes=["Conforme", "Não conforme", "Não Aplica"],
              mostrar_se=("tipo_inspecao", ["Conformidade"])),
        Campo("resposta", "Resposta / medição / atividade"),
        Campo("data", "Data", "data", padrao="hoje"),
        funcionario("responsavel_id", "Responsável"),
        Campo("observacao", "Observação", "texto_longo"),
    ],
)
cadastro(
    slug="ocorrencias_equipamento", titulo="Ocorrências de equipamentos", item="ocorrência", modulo="esit", filho=True,
    terminal_via=("equipamento_id", "equipamentos_eletricos"),
    lista=["data", "equipamento_id", "ocorrencia"],
    campos=[
        Campo("data", "Data", "data_hora", padrao="agora"),
        Campo("equipamento_id", "Equipamento", "ref", ref="equipamentos_eletricos", obrigatorio=True),
        Campo("ocorrencia", "Ocorrência", "texto_longo", obrigatorio=True),
        funcionario("responsavel_id", "Responsável"),
    ],
)
cadastro(
    slug="inventario_sptrans", titulo="Inventário SPTrans", item="item", modulo="esit",
    lista=["terminal_id", "equipamento", "tag", "tipo", "situacao"],
    campos=[
        terminal(),
        Campo("equipamento", "Equipamento", obrigatorio=True),
        Campo("tag", "TAG"),
        Campo("tipo", "Tipo"),
        Campo("estado", "Estado"),
        Campo("foto", "Foto", "foto"),
        Campo("situacao", "Situação no inventário", "opcao", opcoes=["OK", "DEVOLVER", "NÃO LOCALIZADO"]),
    ],
    graficos=[("Situação", "situacao", "contagem"), ("Por terminal", "terminal_id", "contagem")],
)

# ===========================================================================
# EPIs
# ===========================================================================
cadastro(
    slug="epis", titulo="Lista de EPIs", item="EPI", modulo="epis", base=True,
    rotulo="{t}.nome", ordem="t.nome",
    campos=[Campo("ci", "CI", "inteiro"), Campo("nome", "Item", obrigatorio=True), Campo("ca", "CA padrão")],
)
cadastro(
    slug="epi_entregas", titulo="Entregas de EPI", item="entrega", modulo="epis",
    descricao="Depois de salvar, adicione os itens entregues (sem limite de 15).",
    lista=["data", "colaborador_id", "motivo", "responsavel_id"],
    campos=[
        Campo("data", "Data", "data", padrao="hoje", obrigatorio=True),
        funcionario("colaborador_id", "Colaborador que recebeu", padrao=None, obrigatorio=True),
        Campo("motivo", "Motivo", "opcao", obrigatorio=True,
              opcoes=["1ª Aquisição", "Gasto Normal", "Danos", "Extravio", "Acidentes"]),
        Campo("foto_entrega", "Foto da entrega", "foto"),
        Campo("assinatura", "Assinatura de quem recebeu", "assinatura"),
        funcionario("responsavel_id", "Responsável pela entrega"),
    ],
    filhos=[("epi_entrega_itens", "entrega_id")],
    graficos=[("Por motivo", "motivo", "contagem"), ("Por mês", "mes:data", "contagem")],
)
cadastro(
    slug="epi_entrega_itens", titulo="Itens entregues", item="item", modulo="epis", filho=True,
    lista=["entrega_id", "epi_id", "quantidade", "ca"],
    campos=[
        Campo("entrega_id", "Entrega", "ref", ref="epi_entregas", obrigatorio=True),
        Campo("epi_id", "EPI", "ref", ref="epis", obrigatorio=True),
        Campo("quantidade", "Quantidade", "inteiro", obrigatorio=True, padrao=1),
        Campo("ca", "CA"),
    ],
    graficos=[("Quantidade por EPI", "epi_id", "soma:quantidade")],
)


def do_modulo(slug):
    return [c for c in CADASTROS.values() if c.modulo == slug]


def modulo(slug):
    for m in MODULOS:
        if m["slug"] == slug:
            return m
    return None
