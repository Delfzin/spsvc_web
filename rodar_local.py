r"""Roda o SPSVC no seu computador, SEM Docker e SEM instalar PostgreSQL.

Quem chama este arquivo é o INICIAR.bat. Ele:
  1. liga um PostgreSQL "de bolso" (pacote pgserver), sem instalar nada no Windows;
  2. cria/atualiza as tabelas;
  3. na primeira vez, cria usuários e dados FALSOS para teste;
  4. abre o navegador em http://localhost:8000

O banco e as fotos de teste ficam FORA do projeto, numa pasta só com letras
simples (sem espaço, acento ou parênteses), porque o PostgreSQL no Windows
se perde com esses caracteres:  %LOCALAPPDATA%\spsvc_teste  (ou C:\spsvc_teste).
Para apagar tudo e começar do zero: rode o ZERAR_DADOS.bat.
Isto é só para TESTE. Em produção use o docker-compose (veja o README).
"""
import os
import secrets
import shutil
import sys
import threading
import webbrowser
from pathlib import Path

PASTA = Path(__file__).resolve().parent


def caminho_simples(p):
    texto = str(p)
    return texto.isascii() and not any(ch in texto for ch in " ()&^%!'")


def pasta_dados():
    candidatos = [os.environ.get("LOCALAPPDATA"), "C:\\", str(Path.home())]
    for base in candidatos:
        if base and caminho_simples(base) and os.path.isdir(base):
            return Path(base) / "spsvc_teste"
    return Path(candidatos[-1]) / "spsvc_teste"


DADOS = pasta_dados()
SENHA_TESTE = "teste1234"
PORTA = 8000


def main():
    DADOS.mkdir(parents=True, exist_ok=True)
    print("Pasta dos dados de teste:", DADOS)
    print("Ligando o banco de dados (na 1a vez demora um pouco)...")
    import pgserver
    import pgserver._commands as comandos
    import pgserver.postgres_server as servidor_pg
    import psycopg

    # No Windows, roda o PostgreSQL a partir de uma cópia na pasta de caminho simples
    # (copia só na 1a vez). No Windows o pacote é completo; no Linux não precisa.
    if os.name == "nt":
        origem = Path(pgserver.__file__).parent / "pginstall"
        destino = DADOS / "postgresql"
        if not (destino / "copiado.ok").exists():
            shutil.copytree(origem, destino, dirs_exist_ok=True)
            (destino / "copiado.ok").write_text("ok")
        comandos.POSTGRES_BIN_PATH = destino / "bin"
        servidor_pg.POSTGRES_BIN_PATH = destino / "bin"

    servidor = pgserver.get_server(DADOS / "banco", cleanup_mode="stop")
    with psycopg.connect(servidor.get_uri("postgres"), autocommit=True) as con:
        if not con.execute("SELECT 1 FROM pg_database WHERE datname = 'spsvc'").fetchone():
            con.execute("CREATE DATABASE spsvc")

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
