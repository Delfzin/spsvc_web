# SPSVC Web

Versão web do app do AppSheet "SPSVC – App Planilhas" (terminais de ônibus).
Feita para ser **simples de usar** (parecida com o AppSheet: escolhe o módulo, registra, consulta)
e **simples de mexer** (quase tudo se muda num arquivo só: `spsvc/catalogo.py`).

> Primeira versão, montada de uma vez a partir da documentação. Funciona de ponta a ponta,
> mas precisa ser conferida pela equipe. As suposições que eu fiz estão no fim deste arquivo.

---

## 0. Testar rápido no Windows (sem Docker, sem instalar nada)

Use o pacote **`spsvc_web_teste_windows.zip`**: ele já vem com o Python e todas as bibliotecas dentro.
Não baixa nada na hora.

1. Descompacte o .zip em qualquer pasta (pode ter espaço, acento ou parênteses no nome).
2. Dê **dois cliques em `INICIAR.bat`**. Na 1ª vez ele prepara o banco (uns 30 segundos).
3. O navegador abre sozinho em **http://localhost:8000**. Usuários de teste (senha de todos: **teste1234**):

| E-mail | Perfil | O que vê |
|---|---|---|
| `admin@exemplo.com` | administrador | tudo, inclusive usuários, histórico e apagar |
| `gestor@exemplo.com` | gestor | todos os terminais e dados sensíveis |
| `operador@exemplo.com` | operador | só o terminal TAP, dados sensíveis mascarados |

Os dados são **inventados**. Para desligar, feche a janela preta.

- O banco e as fotos de teste ficam em `%LOCALAPPDATA%\spsvc_teste` (cole isso na barra do Explorer para abrir).
  Ficam fora do projeto porque o PostgreSQL no Windows não aceita caminhos com acento/espaço.
- Para zerar os dados de teste: feche o sistema e rode `ZERAR_DADOS.bat`.
- Se o Windows perguntar sobre o firewall, pode negar: o sistema só é acessado pelo próprio computador.

Usando o código do GitHub (sem o Python embutido), o `INICIAR.bat` baixa o Python e as bibliotecas na 1ª vez (~120 MB).

Como funciona: o `INICIAR.bat` chama o `rodar_local.py`, que liga um PostgreSQL "de bolso"
(pacote `pgserver`) e o sistema. É o mesmo código da versão de produção.

---

## 1. Como ligar com Docker (servidor / produção)

1. Abra o Docker Desktop e espere ele ficar verde.
2. No terminal (cmd), entre na pasta do projeto:
   ```
   cd caminho\para\spsvc_web
   ```
3. Crie o arquivo de configuração a partir do exemplo e **troque as senhas** dentro dele:
   ```
   copy .env.exemplo .env
   notepad .env
   ```
4. Ligue tudo (banco + sistema):
   ```
   docker compose up --build
   ```
5. Em outro terminal, crie o primeiro administrador (ele pergunta nome, e-mail e senha):
   ```
   docker compose exec sistema flask --app spsvc criar-usuario
   ```
6. Abra **http://localhost:8000** e entre.

Quer dados de teste (nomes inventados) para ver as telas cheias?
```
docker compose exec sistema flask --app spsvc dados-demo
```
Isso cria `admin@exemplo.com`, `gestor@exemplo.com` e `operador@exemplo.com` (operador preso ao TAP),
todos com a senha que você digitar. **Não rode isso no servidor de verdade.**

Para desligar: `Ctrl+C`, ou `docker compose down` (os dados continuam guardados).

### Sem Docker (opcional)
Precisa de Python 3.12+ e um PostgreSQL rodando.
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set DATABASE_URL=postgresql://usuario:senha@localhost:5432/spsvc
set SECRET_KEY=qualquer-coisa-longa
flask --app spsvc atualizar-banco
flask --app spsvc criar-usuario
flask --app spsvc run --debug
```

---

## 2. Como o sistema está organizado

| Arquivo | O que tem |
|---|---|
| `spsvc/catalogo.py` | **Todas as telas**: módulos, tabelas, campos, botões e gráficos. É aqui que se mexe 90% das vezes. |
| `spsvc/regras.py` | Cálculos automáticos (turno pelo horário, consumo do hidrômetro, status da chave...). |
| `spsvc/pendencias.py` | Os avisos da tela inicial ("Chaves não devolvidas", "Descartáveis acabando"...). |
| `spsvc/campos.py` | As peças `Campo`, `Acao` e `Cadastro` (o que cada uma aceita). |
| `spsvc/dados.py` | O "motor": monta as consultas, lê formulários, salva fotos, formata valores. |
| `spsvc/telas.py` | As páginas (endereços) do sistema. |
| `spsvc/login.py` | Login, perfis e permissões. |
| `spsvc/esquema.py` | Cria/atualiza as tabelas do banco e os dados iniciais (terminais, perguntas do checklist...). |
| `spsvc/templates/` e `spsvc/static/` | O visual (HTML, CSS e um pouco de JavaScript puro). |
| `docs/banco.sql` | O desenho completo do banco, para ler. Gerado com `flask --app spsvc gerar-sql`. |

**Tecnologia:** Python + Flask (o mesmo do CS50) + PostgreSQL. As páginas são montadas no servidor,
por isso abrem rápido até em celular fraco. Sem framework de JavaScript.

### Exemplo: acrescentar um campo
Em `catalogo.py`, dentro do cadastro desejado, acrescente por exemplo:
```python
Campo("placa", "Placa do veículo"),
```
Depois rode `flask --app spsvc atualizar-banco` (no Docker, basta reiniciar). A coluna aparece no banco,
no formulário, no detalhe e na busca.

Tipos de campo: `texto`, `texto_longo`, `numero`, `inteiro`, `dinheiro`, `data`, `hora`, `data_hora`,
`opcao` (uma escolha), `opcoes` (várias), `email`, `telefone`, `cpf`, `foto`, `assinatura`, `gps`,
`terminal`, `ref` (liga com outra tabela), `refs` (liga com várias linhas) e `calc` (calculado com SQL).

---

## 3. O que já funciona

- **Login de verdade** com 3 perfis:
  - *operador*: registra e consulta. Se tiver terminal definido, **só vê o próprio terminal** e o campo terminal já vem preenchido.
  - *gestor*: vê todos os terminais, vê dados sensíveis, exporta planilha, altera os cadastros básicos.
  - *admin*: tudo isso + usuários, histórico de alterações e apagar registros.
  - Dá para limitar quais módulos cada usuário vê.
- **10 módulos, 50 tabelas**, cobrindo a documentação: Operação dos terminais (hidrômetro, mal súbito, PcD,
  lavação de WCs, fumantes, sugestão/reclamação/elogio, zoonoses, comércio informal, claviculário,
  interrupções, RDO, resíduos, ocorrências ambientais, leitura elétrica dos quiosques), Achados e perdidos,
  Bicicletário, Pessoas perdidas, Materiais descartáveis, Almoxarifado de manutenção (Planilhão, recebimento,
  estoque, Base CI, catálogo, protocolos), Segurança do trabalho (inspeção com checklist de 8 seções,
  vistoria, orientação), e-SIT (itens, avaliações, equipamentos elétricos, inventário SPTrans), EPIs e Cadastros gerais.
- Para cada tabela: lista com busca e filtros (terminal, período, opções), formulário, detalhe,
  impressão, exportação em CSV (abre no Excel) e gráficos.
- **Telas de celular**: a lista vira cartões, botões grandes, foto pela câmera, assinatura com o dedo, GPS.
- **Botões de ação** como no AppSheet: "Registrar devolução da chave", "Registrar retirada" da bicicleta,
  "Transferir para a Central", OK/NOK/N.A. no e-SIT, conferência de protocolo etc.
- **Cálculos automáticos**: turno pelo horário, tempo de atendimento, consumo de água/energia
  (recalcula sozinho se corrigir uma leitura antiga), estoque de descartáveis (recebido − retirado),
  pedido do mês em fardos, número da NF a partir da chave de acesso.
- **Avisos na tela inicial**: chaves não devolvidas, bicicletas há mais de 24h, descartáveis acabando,
  achados há mais de 30 dias, interrupções sem retorno, e-SIT pendente, NRs vencendo, protocolos pendentes.
- **Histórico**: toda criação, alteração, ação, exportação e exclusão fica registrada (quem e quando).
- **LGPD**: campos sensíveis (CPF, RG, raça, gênero, endereço, fotos de documento, dados de PcD e de menores)
  ficam mascarados para operadores e marcados com o selo "LGPD" no formulário; o histórico não guarda esses valores.

## 4. O que mudou em relação ao AppSheet (de propósito)

| No AppSheet | Aqui |
|---|---|
| Senhas por terminal em planilha + senha-mestra nas fórmulas | Login individual com perfil e terminal |
| Terminal escrito de 5 jeitos diferentes | Tabela única `terminais`, sempre pela sigla |
| Chaves por data/hora, COUNT+1, MAX+3 | Número gerado pelo banco (nunca repete) |
| 3 bases de pessoas (Funcionários, Colaboradores SPSUL, Ativos) | Uma tabela `colaboradores` com o campo "Equipe" |
| Pessoa guardada como texto "RE - NOME" | Ligação real com o colaborador |
| Inspeção com 112 colunas | Perguntas numa tabela editável + respostas separadas |
| Registros de EPI com Item 1..15 | Entrega + itens (quantos quiser) |
| Hidrômetro "leitura anterior" por MAXROW | Calculada pelo ponto de leitura, em ordem de data e horário |
| Achados 2/3 e Relatório Recolhimento 1/2 | Um item achado + "saídas" (devolvido/doado/descartado) |
| Telas de QR code que só redirecionavam | Cada registro tem um endereço próprio: imprima o QR code com o link da página |
| Fardos fixos na fórmula (`id = 1 → /8`) | Campo "Unidades por fardo" no cadastro do material |
| Gerente e supervisores fixos no código | Escolhidos da lista de colaboradores |

## 5. Suposições que eu fiz (conferir com a equipe)

1. **Datas de NR** (`Vencimento NR-10`, etc.) guardam a data de **vencimento**, não a do curso. Se for a do curso, o aviso de vencimento precisa somar a validade.
2. **Turno**: usei a regra do Mal Súbito/PcD para tudo (06:00–13:59 = 1º/Manhã, 14:00–21:59 = 2º/Tarde, resto = 3º/Noite). As retiradas de descartáveis no AppSheet usavam 06:20; confirmar.
3. **Operador sem terminal** definido (ex.: equipe de manutenção) vê todos os terminais. Operador com terminal só vê o dele.
4. **Regiões** dos terminais ficaram em branco (não sei qual terminal é de qual região).
5. **Unidades por fardo** dos descartáveis ficaram em branco: a fórmula antiga usava números de ID que não dá para ligar aos nomes com certeza.
6. **Planilhão**: mantive quase todas as colunas, mas o "alimentado de fora" (quem preenche e como) ainda não está ligado. Hoje as linhas são digitadas ou editadas no próprio sistema; a importação automática fica para depois.
7. **Recrutamento** (colunas da base SPSUL como data do teste, ASO, presença, indicação, tamanhos de jaqueta/prot. auricular) **não** entrou em Colaboradores. Se a equipe usar, vira um módulo próprio.
8. O operador só escolhe usuários do bicicletário do próprio terminal.
9. Perguntas do checklist de inspeção foram copiadas do PDF; alguns textos vieram com palavras grudadas ("segurançaou"). Dá para corrigir em *Segurança do trabalho › Perguntas do checklist*.
10. Apagar registro: só administrador, e o sistema não deixa apagar se outros registros apontam para ele.

## 6. O que ainda falta (próximos passos sugeridos)

- **Importar os dados reais** das planilhas (.xlsx) para o banco. Precisa de um script por planilha, com a "tradução" de terminal/pessoa para os novos cadastros.
- **Automações (bots)**: o AppSheet tinha ~40, mas a documentação não mostra o conteúdo. Falta saber destinatários e modelos de e-mail/laudo. Os avisos da tela inicial já cobrem parte disso.
- **E-mail (SMTP)** e **laudos em PDF** do e-SIT (hoje o detalhe tem botão "Imprimir", que já sai em formato de folha).
- **API SMT do bicicletário** (tabela `api_smt_uso_bicicletarios_sul`): não entrou.
- **Hospedagem**: decidir onde vai rodar (servidor próprio, nuvem) e ligar `https` (depois disso, `COOKIE_SEGURO=1`).
- **Backup** do banco e da pasta de fotos.
- Limite de tentativas de login (hoje não tem).

## 7. Segurança: nunca faça

- Nunca envie o arquivo `.env` nem senhas para o GitHub (o `.gitignore` já bloqueia o `.env`).
- Nunca coloque dados reais (planilhas, fotos) dentro da pasta do projeto que vai para o GitHub.
- Este repositório é **público**: trate tudo que estiver nele como visível para qualquer pessoa.
