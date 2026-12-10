-- Gerado automaticamente a partir de spsvc/catalogo.py. Não edite à mão.

-- Regiões
CREATE TABLE IF NOT EXISTS regioes (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    nome text
);

-- Terminais
CREATE TABLE IF NOT EXISTS terminais (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    sigla text,
    nome text,
    regiao_id bigint REFERENCES regioes(id),
    ativo text
);

-- Colaboradores
CREATE TABLE IF NOT EXISTS colaboradores (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    nome text,
    re text,
    equipe text,
    funcao text,
    regiao_id bigint REFERENCES regioes(id),
    terminal_id bigint REFERENCES terminais(id),
    terminal_fds_id bigint REFERENCES terminais(id),
    turno text,
    letra_escala text,
    status text,
    email text,
    telefone text,
    rg text,
    cpf text,
    data_nascimento date,
    data_admissao date,
    data_demissao date,
    venc_nr10 date,
    venc_nr18 date,
    venc_nr33 date,
    venc_nr35 date,
    venc_sep date,
    venc_brigadista date,
    ult_curso_dea date,
    tam_uniforme text,
    tam_bota integer,
    foto text
);

-- Hidrômetros (pontos de leitura)
CREATE TABLE IF NOT EXISTS hidrometros (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    nome text
);

-- Hidrômetro
CREATE TABLE IF NOT EXISTS leituras_hidrometro (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    hidrometro_id bigint REFERENCES hidrometros(id),
    data date,
    horario text,
    leitura numeric,
    leitura_anterior numeric,
    consumo numeric,
    observacao text
);

-- Comércios / quiosques
CREATE TABLE IF NOT EXISTS comercios (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    nome text,
    codigo text,
    area text,
    plataforma text,
    foto text
);

-- Leitura elétrica dos quiosques
CREATE TABLE IF NOT EXISTS leituras_energia (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    comercio_id bigint REFERENCES comercios(id),
    data_hora timestamp,
    leitura numeric,
    leitura_anterior numeric,
    consumo numeric,
    foto text
);

-- Atendimento mal súbito
CREATE TABLE IF NOT EXISTS atendimentos_mal_subito (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    data date,
    hora_inicio time,
    terminal_id bigint REFERENCES terminais(id),
    turno text,
    nome text,
    idade integer,
    sexo text,
    documento text,
    endereco text,
    ocorrencias text[],
    descricao_1 text,
    transporte text,
    descricao_2 text,
    hora_final time,
    tempo text,
    recusa text,
    foto_dra text
);

CREATE TABLE IF NOT EXISTS atendimentos_mal_subito__funcionarios (
    registro_id bigint NOT NULL REFERENCES atendimentos_mal_subito(id) ON DELETE CASCADE,
    ref_id bigint NOT NULL REFERENCES colaboradores(id),
    PRIMARY KEY (registro_id, ref_id)
);

-- Atendimento PcD
CREATE TABLE IF NOT EXISTS atendimentos_pcd (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    data date,
    inicio time,
    turno text,
    terminal_id bigint REFERENCES terminais(id),
    codigo text,
    nome text,
    local text,
    destino text,
    hora_fim time,
    tempo text,
    funcionario_id bigint REFERENCES colaboradores(id)
);

-- Sanitários (WCs)
CREATE TABLE IF NOT EXISTS sanitarios (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    nome text
);

-- Lavação de WCs
CREATE TABLE IF NOT EXISTS lavacoes_wc (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    sanitario_id bigint REFERENCES sanitarios(id),
    inicio timestamp,
    termino timestamp,
    enceradeira text,
    hidrojateadora text,
    observacao text
);

-- Locais (orientação fumantes)
CREATE TABLE IF NOT EXISTS locais_fumo (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    nome text
);

-- Orientação a fumantes
CREATE TABLE IF NOT EXISTS orientacoes_fumantes (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    data_hora timestamp,
    terminal_id bigint REFERENCES terminais(id),
    local_id bigint REFERENCES locais_fumo(id),
    tipo text,
    empresa text,
    quem_orientou_id bigint REFERENCES colaboradores(id),
    acatou text,
    resistencia text,
    foto text,
    observacoes text
);

-- Sugestão / reclamação / elogio
CREATE TABLE IF NOT EXISTS sugestoes (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    data date,
    terminal_id bigint REFERENCES terminais(id),
    tipo text,
    turno text,
    nome text,
    rg text,
    endereco text,
    bairro text,
    cep text,
    cidade text,
    estado text,
    email text,
    celular text,
    assunto text,
    historico text,
    atendente_id bigint REFERENCES colaboradores(id),
    supervisor_id bigint REFERENCES colaboradores(id)
);

-- Acionamento Zoonoses
CREATE TABLE IF NOT EXISTS zoonoses (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    data date,
    hora_acionamento time,
    chegada time,
    hora_saida time,
    cadastro_operacional text,
    observacao text,
    cftv text,
    camera text,
    cftv_inicio time,
    cftv_termino time
);

-- Comércio informal
CREATE TABLE IF NOT EXISTS comercio_informal (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    data date,
    hora_constatado time,
    hora_orientacao time,
    hora_acionamento time,
    chegada time,
    hora_saida time,
    cadastro_operacional text,
    observacao text,
    cftv text,
    camera text,
    cftv_inicio time,
    cftv_termino time
);

-- Claviculário (chaves)
CREATE TABLE IF NOT EXISTS claviculario (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    data date,
    hora_retirada time,
    nome text,
    empresa text,
    sala text,
    entregou_id bigint REFERENCES colaboradores(id),
    data_devolucao date,
    hora_devolucao time,
    recebeu_id bigint REFERENCES colaboradores(id),
    observacoes text,
    status text
);

-- Controle de interrupção (água/energia)
CREATE TABLE IF NOT EXISTS interrupcoes (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    tipo text,
    inicio timestamp,
    retorno timestamp,
    obs text
);

-- RDO (relatório diário)
CREATE TABLE IF NOT EXISTS rdos (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    turno text,
    data date,
    emitente_id bigint REFERENCES colaboradores(id),
    encarregado text,
    supervisor_id bigint REFERENCES colaboradores(id),
    gerente_id bigint REFERENCES colaboradores(id),
    registro_sim text,
    vig_encarregado text,
    vig_supervisor text,
    limp_encarregado text,
    limp_supervisor text,
    man_encarregado text,
    man_supervisor text,
    bil_encarregado text,
    bil_supervisor text,
    cam_rdc text,
    rdc text,
    ocorrencias text
);

-- Controle de resíduos
CREATE TABLE IF NOT EXISTS residuos (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    data_retirada date,
    hora_retirada time,
    sacos_nao_reciclavel integer,
    sacos_reciclavel integer,
    mtr text,
    acompanhado_por_id bigint REFERENCES colaboradores(id),
    responsavel_coleta text,
    placa text
);

-- Ocorrências ambientais
CREATE TABLE IF NOT EXISTS ocorrencias_ambientais (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    data_hora timestamp,
    terminal_id bigint REFERENCES terminais(id),
    tipo text,
    localizacao text,
    criticidade text,
    foto_1 text,
    foto_2 text,
    observacoes text
);

-- Itens achados
CREATE TABLE IF NOT EXISTS achados (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    categoria text,
    data date,
    horario time,
    descricao text,
    local_achado text,
    num_documento text,
    nome_documento text,
    foto_1 text,
    foto_2 text,
    foto_3 text,
    localizacao text,
    funcionario_id bigint REFERENCES colaboradores(id),
    status text
);

-- Devolução / doação / descarte
CREATE TABLE IF NOT EXISTS achados_saidas (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    achado_id bigint REFERENCES achados(id),
    tipo text,
    data_hora timestamp,
    nome text,
    cpf text,
    celular text,
    email text,
    foto_canhoto text,
    funcionario_id bigint REFERENCES colaboradores(id)
);

-- Vagas do bicicletário
CREATE TABLE IF NOT EXISTS bike_vagas (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    nome text,
    situacao text
);

-- Usuários do bicicletário
CREATE TABLE IF NOT EXISTS bike_usuarios (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    nome text,
    cpf text,
    genero text,
    raca text,
    email text,
    celular text,
    cep text,
    data_nascimento date,
    foto_documento text,
    foto_comprovante text,
    foto_usuario text,
    terminal_id bigint REFERENCES terminais(id),
    termo_atualizado text,
    status text,
    pendencia text,
    id_api_smt integer,
    gps text
);

-- Entrada e retirada de bicicletas
CREATE TABLE IF NOT EXISTS bike_movimentos (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    usuario_id bigint REFERENCES bike_usuarios(id),
    data_entrada date,
    hora_entrada time,
    vaga_id bigint REFERENCES bike_vagas(id),
    foto_bicicleta text,
    etiqueta text,
    funcionario_id bigint REFERENCES colaboradores(id),
    destino text,
    data_retirada date,
    hora_retirada time,
    status text
);

-- Ocorrências e penalidades
CREATE TABLE IF NOT EXISTS bike_ocorrencias (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    data_hora timestamp,
    usuario_id bigint REFERENCES bike_usuarios(id),
    terminal_id bigint REFERENCES terminais(id),
    ocorrencia text,
    punicao text,
    penalidade integer,
    data_liberacao date,
    funcionario_id bigint REFERENCES colaboradores(id),
    observacao text,
    status text
);

-- Responsáveis / família
CREATE TABLE IF NOT EXISTS pp_responsaveis (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    nome text,
    tipo_documento text,
    numero_documento text,
    foto_documento text,
    telefone text,
    telefone_2 text,
    email text,
    contato_extra text,
    contato_extra_tel text,
    contato_extra_parentesco text
);

-- Pessoas perdidas
CREATE TABLE IF NOT EXISTS pp_pessoas (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    nome text,
    data_nascimento date,
    tipo_documento text,
    numero_documento text,
    foto_documento text,
    responsavel_id bigint REFERENCES pp_responsaveis(id),
    pcd text,
    descricao_pcd text,
    tem_endereco text,
    endereco text,
    bairro text,
    cep text
);

-- Ocorrências de pessoas perdidas
CREATE TABLE IF NOT EXISTS pp_ocorrencias (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    pessoa_id bigint REFERENCES pp_pessoas(id),
    horario timestamp,
    local text,
    foto text,
    funcionario_id bigint REFERENCES colaboradores(id),
    acionou_agente text,
    agentes text[],
    protocolo_gcm text,
    agente_gcm text,
    protocolo_samu text,
    agente_samu text,
    outro_nome text,
    outro_protocolo text,
    outro_agente text,
    desfecho text
);

-- Materiais descartáveis
CREATE TABLE IF NOT EXISTS desc_materiais (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    nome text,
    unidades_por_fardo integer,
    ordem integer
);

-- Estoque por terminal
CREATE TABLE IF NOT EXISTS desc_itens (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    material_id bigint REFERENCES desc_materiais(id),
    minimo_mes integer,
    limite_alerta integer
);

-- Recebimentos
CREATE TABLE IF NOT EXISTS desc_recebimentos (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    item_id bigint REFERENCES desc_itens(id),
    data timestamp,
    tipo text,
    quantidade integer,
    cadastrado_por_id bigint REFERENCES colaboradores(id),
    conferido_por_id bigint REFERENCES colaboradores(id)
);

-- Retiradas
CREATE TABLE IF NOT EXISTS desc_retiradas (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    item_id bigint REFERENCES desc_itens(id),
    data timestamp,
    turno text,
    tipo text,
    quantidade integer,
    cadastrado_por_id bigint REFERENCES colaboradores(id),
    entregue_para text
);

-- Planilhão (O.S., compras e locação)
CREATE TABLE IF NOT EXISTS planilhao (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    data_inclusao date,
    mes_ref text,
    servico_preventiva text,
    item_num text,
    terminal_id bigint REFERENCES terminais(id),
    regiao_id bigint REFERENCES regioes(id),
    num_os integer,
    num_ci integer,
    ci_erpflex text,
    grupo text,
    subgrupo text,
    descricao text,
    unidade text,
    qtde numeric,
    custo_unit numeric(14,2),
    custo_total numeric(14,2),
    entrega_inicio date,
    entrega_fim date,
    status_planejamento text,
    obs text,
    status_obra text,
    inicio_obra date,
    status_estoque text,
    ok text,
    status_pc text,
    data_pc date,
    fornecedor text,
    pedido_compras text,
    local_entrega text,
    nota_fiscal text,
    data_boleto date,
    valor_unit_pc numeric(14,2),
    valor_total_pc numeric(14,2),
    previsao_entrega date,
    status_entrega text,
    protocolo_saida text,
    retorno_protocolo text,
    obs_locacao text,
    contrato_inicio date,
    contrato_fim date,
    solicitacao_retirada date,
    status_locacao text,
    prazo text,
    acao_reuniao text,
    status_reuniao text,
    check_status text,
    tipo_ressalva text,
    qtd_recebida numeric,
    observacoes text,
    dia_hora_check timestamp,
    data_acao date,
    local_acao text
);

-- Recebimento de material/equipamento
CREATE TABLE IF NOT EXISTS recebimentos_material (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    tipo text,
    funcionario_id bigint REFERENCES colaboradores(id),
    terminal_id bigint REFERENCES terminais(id),
    corretiva_preventiva text,
    rm text,
    os text,
    data timestamp,
    codigo_barras text,
    nota_fiscal text,
    fornecedor_mat text,
    material_completo text,
    foto_material_1 text,
    foto_material_2 text,
    foto_material_3 text,
    foto_comprovante text,
    contrato text,
    fornecedor_loc text,
    equipamento_completo text,
    equipamento_bom_estado text,
    foto_equip_1 text,
    foto_equip_2 text,
    foto_equip_3 text,
    foto_checklist text,
    observacoes text,
    tratativa text
);

-- Estoque (por RM / sala)
CREATE TABLE IF NOT EXISTS estoque (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    regiao_id bigint REFERENCES regioes(id),
    rm text,
    terminal_id bigint REFERENCES terminais(id),
    num_ci text,
    quantidade numeric,
    qt_atual numeric,
    unidade text,
    descricao_ci text,
    data_abertura_sm date,
    nivel text,
    prazo_interno date,
    status_sm text,
    conferencia text,
    endereco text
);

-- Base CI (endereços)
CREATE TABLE IF NOT EXISTS base_ci (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    produto text,
    ci integer,
    quantidade_atual numeric,
    quantidade_prev numeric,
    custo_std numeric(14,2),
    peso_bruto numeric,
    localizacao text,
    ponto_pedido text,
    local text,
    alteracao timestamp,
    check_revisao text
);

-- Catálogo de produtos
CREATE TABLE IF NOT EXISTS catalogo (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    produto text,
    ci text,
    localizacao text,
    imagem text,
    categoria text,
    grupo text,
    descricao text,
    medidas text,
    peso text
);

-- Protocolos de entrega
CREATE TABLE IF NOT EXISTS protocolos (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    numero text,
    data_envio date,
    regiao_resp text,
    regiao text,
    kg_total numeric,
    corr_prev text,
    assinatura_transp text,
    resp_receb_id bigint REFERENCES colaboradores(id),
    assinatura_term text,
    conf_estoque text
);

-- Itens de protocolo
CREATE TABLE IF NOT EXISTS protocolo_itens (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    protocolo_id bigint REFERENCES protocolos(id),
    regiao text,
    terminal_id bigint REFERENCES terminais(id),
    rm text,
    descricao_ci text,
    fornecedor text,
    local_entrega text,
    nivel text,
    data date,
    unidade text,
    qtde numeric,
    kg numeric,
    data_protocolo date,
    status text,
    data_hora_terminal timestamp,
    corr_prev text
);

-- Inspeção de segurança
CREATE TABLE IF NOT EXISTS inspecoes (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    data timestamp,
    prev_corr text,
    terminal_id bigint REFERENCES terminais(id),
    os text,
    tecnico_id bigint REFERENCES colaboradores(id),
    engenheiro_id bigint REFERENCES colaboradores(id),
    assinatura text,
    gps text
);

CREATE TABLE IF NOT EXISTS inspecoes__equipe (
    registro_id bigint NOT NULL REFERENCES inspecoes(id) ON DELETE CASCADE,
    ref_id bigint NOT NULL REFERENCES colaboradores(id),
    PRIMARY KEY (registro_id, ref_id)
);

-- Perguntas do checklist de inspeção
CREATE TABLE IF NOT EXISTS checklist_perguntas (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    secao_ordem integer,
    secao text,
    ordem integer,
    pergunta text,
    respostas text[],
    ativa text
);

-- Vistoria
CREATE TABLE IF NOT EXISTS vistorias (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    data timestamp,
    prev_corr text,
    terminal_id bigint REFERENCES terminais(id),
    os text,
    tecnico_id bigint REFERENCES colaboradores(id),
    engenheiro_id bigint REFERENCES colaboradores(id),
    observacoes text,
    foto_1 text,
    foto_2 text,
    foto_3 text,
    foto_4 text,
    foto_5 text,
    foto_6 text,
    assinatura text,
    gps text
);

CREATE TABLE IF NOT EXISTS vistorias__equipe (
    registro_id bigint NOT NULL REFERENCES vistorias(id) ON DELETE CASCADE,
    ref_id bigint NOT NULL REFERENCES colaboradores(id),
    PRIMARY KEY (registro_id, ref_id)
);

-- Orientação de segurança
CREATE TABLE IF NOT EXISTS orientacoes_seg (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    data timestamp,
    prev_corr text,
    terminal_id bigint REFERENCES terminais(id),
    os text,
    tecnico_id bigint REFERENCES colaboradores(id),
    engenheiro_id bigint REFERENCES colaboradores(id),
    observacoes text,
    foto_1 text,
    foto_2 text,
    foto_3 text,
    foto_4 text,
    foto_5 text,
    foto_6 text,
    assinatura text,
    gps text
);

CREATE TABLE IF NOT EXISTS orientacoes_seg__equipe (
    registro_id bigint NOT NULL REFERENCES orientacoes_seg(id) ON DELETE CASCADE,
    ref_id bigint NOT NULL REFERENCES colaboradores(id),
    PRIMARY KEY (registro_id, ref_id)
);

-- e-SIT: itens de inspeção predial
CREATE TABLE IF NOT EXISTS esit_itens (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    grupo_local text,
    local text,
    categoria text,
    item text,
    descricao text,
    status text,
    responsavel_id bigint REFERENCES colaboradores(id),
    resposta text,
    foto text,
    motivo_falha text,
    com_sm text,
    obs text,
    data_inspecao timestamp
);

-- e-SIT: avaliação de locais
CREATE TABLE IF NOT EXISTS avaliacoes (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    grupo_local text,
    local text,
    categoria text,
    item text,
    cargo text,
    status text,
    data_avaliacao timestamp,
    nota text,
    foto text,
    obs text,
    vira_preventiva text
);

-- Equipamentos elétricos
CREATE TABLE IF NOT EXISTS equipamentos_eletricos (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    nome text,
    tipo text,
    marca text,
    serie text,
    modelo text,
    potencia text,
    tensao text,
    frequencia text,
    corrente text,
    data_fabricacao text,
    fabricante text,
    local text,
    proxima_prev date,
    data_laudo timestamp
);

-- Inspeções de equipamentos
CREATE TABLE IF NOT EXISTS inspecoes_eletricas (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    equipamento_id bigint REFERENCES equipamentos_eletricos(id),
    tipo text,
    tipo_inspecao text,
    inspecao text,
    resposta_conf text,
    resposta text,
    data date,
    responsavel_id bigint REFERENCES colaboradores(id),
    observacao text
);

-- Ocorrências de equipamentos
CREATE TABLE IF NOT EXISTS ocorrencias_equipamento (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    data timestamp,
    equipamento_id bigint REFERENCES equipamentos_eletricos(id),
    ocorrencia text,
    responsavel_id bigint REFERENCES colaboradores(id)
);

-- Inventário SPTrans
CREATE TABLE IF NOT EXISTS inventario_sptrans (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    terminal_id bigint REFERENCES terminais(id),
    equipamento text,
    tag text,
    tipo text,
    estado text,
    foto text,
    situacao text
);

-- Lista de EPIs
CREATE TABLE IF NOT EXISTS epis (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    ci integer,
    nome text,
    ca text
);

-- Entregas de EPI
CREATE TABLE IF NOT EXISTS epi_entregas (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    data date,
    colaborador_id bigint REFERENCES colaboradores(id),
    motivo text,
    foto_entrega text,
    assinatura text,
    responsavel_id bigint REFERENCES colaboradores(id)
);

-- Itens entregues
CREATE TABLE IF NOT EXISTS epi_entrega_itens (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    criado_em timestamp NOT NULL DEFAULT localtimestamp,
    criado_por bigint,
    atualizado_em timestamp,
    entrega_id bigint REFERENCES epi_entregas(id),
    epi_id bigint REFERENCES epis(id),
    quantidade integer,
    ca text
);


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
