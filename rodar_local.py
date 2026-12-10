"""Roda o SPSVC no seu computador, SEM Docker e SEM instalar PostgreSQL.

Quem chama este arquivo é o INICIAR.bat. Ele:
  1. liga um PostgreSQL "de bolso" (pacote pgserver) guardado na pasta dados_local/;
  2. cria/atualiza as tabelas;
  3. na primeira vez, cria usuários e dados FALSOS para teste;
  4. abre o navegador em http://localhost:8000

Para apagar tudo e começar do zero: feche o sistema e apague a pasta dados_local.
Isto é só para TESTE. Em produção use o docker-compose (veja o README).
"""
import os
import secrets
import sys
import threading
import webbrowser
from pathlib import Path

PASTA = Path(__file__).resolve().parent
DADOS = PASTA / "dados_local"
SENHA_TESTE = "teste1234"
PORTA = 8000


def main():
    DADOS.mkdir(exist_ok=True)
    print("Ligando o banco de dados (na 1a vez demora um pouco)...")
    import pgserver
    servidor = pgserver.get_server(DADOS / "banco", cleanup_mode="stop")
    if "spsvc" not in servidor.psql("SELECT datname FROM pg_database;"):
        servidor.psql("CREATE DATABASE spsvc;")

    arquivo_chave = DADOS / "chave_secreta.txt"
    if not arquivo_chave.exists():
        arquivo_chave.write_text(secrets.token_hex(32))
    os.environ["DATABASE_URL"] = servidor.get_uri("spsvc")
    os.environ["SECRET_KEY"] = arquivo_chave.read_text().strip()
    # O PostgreSQL embutido do Windows não traz a lista de fusos com nome.
    # "BRT3" = 3 horas a menos que o horário universal (horário de Brasília).
    os.environ["DB_FUSO"] = "BRT3"
    os.environ["PASTA_ARQUIVOS"] = str(DADOS / "arquivos")

    sys.path.insert(0, str(PASTA))
    from spsvc import banco, create_app
    from spsvc.demo import criar as criar_demo
    from spsvc.esquema import atualizar

    app = create_app()
    with app.app_context():
        atualizar()
        criar_demo(SENHA_TESTE)  # não faz nada se os usuários de teste já existem
        banco.salvar()

    print()
    print("=" * 60)
    print(f"  SPSVC rodando em  http://localhost:{PORTA}")
    print()
    print("  Usuarios de teste (senha de todos: " + SENHA_TESTE + ")")
    print("    admin@exemplo.com     -> administrador (ve tudo)")
    print("    gestor@exemplo.com    -> gestor (todos os terminais)")
    print("    operador@exemplo.com  -> operador preso ao terminal TAP")
    print()
    print("  Para desligar: feche esta janela (ou Ctrl+C).")
    print("=" * 60)
    threading.Timer(1.5, lambda: webbrowser.open(f"http://localhost:{PORTA}")).start()
    app.run(host="127.0.0.1", port=PORTA, threaded=True)


if __name__ == "__main__":
    main()
