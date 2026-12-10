"""Dados FALSOS para testar o sistema (nomes inventados). Não use em produção."""
import random
from datetime import date, datetime, time, timedelta

from .banco import consultar, consultar_um, executar
from .login import gerar_hash

NOMES = ["Ana Souza", "Bruno Lima", "Carla Dias", "Diego Alves", "Elisa Rocha", "Fábio Nunes",
         "Gabi Torres", "Hugo Melo", "Iara Pinto", "João Prado"]


def _ins(tabela, **valores):
    cols = list(valores)
    return executar(f"INSERT INTO {tabela} ({', '.join(cols)}) VALUES ({', '.join(['%s'] * len(cols))}) RETURNING id",
                    [valores[c] for c in cols])["id"]


def criar(senha):
    if consultar_um("SELECT 1 FROM usuarios WHERE email = 'admin@exemplo.com'"):
        return
    random.seed(7)
    term = {r["sigla"]: r["id"] for r in consultar("SELECT id, sigla FROM terminais")}
    tap, tsa = term["TAP"], term["TSA"]
    colab = []
    for i, nome in enumerate(NOMES):
        colab.append(_ins("colaboradores", nome=nome, re=str(1000 + i),
                          equipe="Operação SPSUL" if i < 6 else "Manutenção",
                          funcao=["Agente", "Agente", "Encarregado", "Técnico", "Engenheiro"][i % 5],
                          terminal_id=tap if i % 2 == 0 else tsa, status="Ativo",
                          venc_nr35=date.today() + timedelta(days=10 * i - 15)))
    hoje = date.today()
    admin = _ins("usuarios", nome="Admin Teste", email="admin@exemplo.com", senha_hash=gerar_hash(senha), perfil="admin")
    _ins("usuarios", nome="Gestor Teste", email="gestor@exemplo.com", senha_hash=gerar_hash(senha), perfil="gestor",
         colaborador_id=colab[2])
    _ins("usuarios", nome="Operador TAP", email="operador@exemplo.com", senha_hash=gerar_hash(senha),
         perfil="operador", terminal_id=tap, colaborador_id=colab[0])

    for t in (tap, tsa):
        for n in ("WC Masculino", "WC Feminino", "WC PcD"):
            _ins("sanitarios", terminal_id=t, nome=n, criado_por=admin)
        for n in ("Plataforma A", "Plataforma B", "Entrada principal"):
            _ins("locais_fumo", terminal_id=t, nome=n, criado_por=admin)
        for n in range(1, 6):
            _ins("bike_vagas", terminal_id=t, nome=f"Vaga {n:02d}", criado_por=admin)
        for n in ("Lanchonete 1", "Banca de jornal"):
            _ins("comercios", terminal_id=t, nome=n, criado_por=admin)

    # Hidrômetro: 7 dias de leituras para o ponto do TAP
    hid = consultar_um("SELECT id FROM hidrometros WHERE terminal_id = %s", [tap])["id"]
    leitura = 15000
    for d in range(7, 0, -1):
        for h in ("06:00", "10:00", "14:00", "18:00", "22:00"):
            leitura += random.randint(2, 9)
            _ins("leituras_hidrometro", terminal_id=tap, hidrometro_id=hid, data=hoje - timedelta(days=d),
                 horario=h, leitura=leitura, criado_por=admin)
    executar("""UPDATE leituras_hidrometro l SET leitura_anterior = x.a, consumo = l.leitura - x.a
                FROM (SELECT id, lag(leitura) OVER (ORDER BY data, horario, id) a FROM leituras_hidrometro
                WHERE hidrometro_id = %s) x WHERE x.id = l.id""", [hid])

    tipos = ["Desmaio", "Convulsão", "Ansiedade / Pânico", "Náusea", "Queda em mesmo nível"]
    for i in range(12):
        t = tap if i % 3 else tsa
        hi = time(random.randint(5, 23), random.choice([0, 15, 30, 45]))
        turno = "1º TURNO" if time(6) <= hi < time(14) else "2º TURNO" if hi < time(22) else "3º TURNO"
        _ins("atendimentos_mal_subito", data=hoje - timedelta(days=i * 3), hora_inicio=hi, terminal_id=t,
             turno=turno, idade=random.randint(18, 80), ocorrencias=[random.choice(tipos)], transporte="Samu",
             criado_por=admin)
    for i in range(10):
        _ins("atendimentos_pcd", data=hoje - timedelta(days=i * 2), inicio=time(8 + i, 0), turno="1º TURNO",
             terminal_id=tap, codigo=random.choice(["A - Deficiente Visual", "B - Deficiente Físico C/ Cadeira de Rodas"]),
             destino="Plataforma B", criado_por=admin)
    for i, desc in enumerate(["Guarda-chuva preto", "Carteira marrom", "Celular", "Mochila azul"]):
        _ins("achados", terminal_id=tap, categoria="Eletrônico" if desc == "Celular" else "Objeto",
             data=hoje - timedelta(days=i * 15), descricao=desc, localizacao="Terminal", status="Perdido",
             funcionario_id=colab[0], criado_por=admin)
    _ins("claviculario", terminal_id=tap, data=hoje, hora_retirada=time(9, 10), nome="Fulano de Teste",
         empresa="Empresa X", sala="Sala 12", status="PENDENTE", criado_por=admin)
    u = _ins("bike_usuarios", nome="Usuário Bike Teste", cpf="000.000.000-00", terminal_id=tap, status="ATIVO",
             termo_atualizado="SIM", criado_por=admin)
    _ins("bike_movimentos", terminal_id=tap, usuario_id=u, data_entrada=hoje - timedelta(days=2),
         hora_entrada=time(7, 30), status="Pendente", criado_por=admin)
    for m in consultar("SELECT id FROM desc_materiais ORDER BY ordem LIMIT 4"):
        item = _ins("desc_itens", terminal_id=tap, material_id=m["id"], minimo_mes=40, limite_alerta=10, criado_por=admin)
        _ins("desc_recebimentos", item_id=item, data=datetime.now(), tipo="Estoque Inicial",
             quantidade=random.randint(5, 40), criado_por=admin)
    for nome in ("Luva de vaqueta", "Capacete", "Botina", "Óculos de proteção"):
        _ins("epis", nome=nome, criado_por=admin)
    for i in range(6):
        _ins("orientacoes_fumantes", data_hora=datetime.now() - timedelta(days=i), terminal_id=tap,
             tipo=random.choice(["USUARIO", "OPERADOR", "AMBULANTE"]), acatou=random.choice(["SIM", "SIM", "NÃO"]),
             criado_por=admin)
    _ins("equipamentos_eletricos", terminal_id=tsa, nome="QGBT-01", tipo="Quadro elétrico", local="Sala técnica",
         proxima_prev=hoje + timedelta(days=20), criado_por=admin)
    _ins("esit_itens", terminal_id=tap, local="Sanitário masculino", item="Torneiras funcionando", status="Pendente",
         criado_por=admin)
