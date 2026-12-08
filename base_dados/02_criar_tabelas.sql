/* GayaPonto - 02_criar_tabelas.sql
   Cria as 13 tabelas numa unica transacao (ou tudo, ou nada).

   A base garante apenas o que a Etapa 1 pede: chaves primarias, chaves
   estrangeiras e unicidade. As regras dos campos (formatos, intervalos,
   estados) sao verificadas nas aplicacoes, como diz o enunciado.
   Instantes em UTC (DATETIME2); numero mecanografico como texto de 6 caracteres. */
SET XACT_ABORT ON;
USE GayaPonto;
GO

BEGIN TRANSACTION;

/* ---------- Catalogos (Dados_Base) ---------- */

CREATE TABLE docente (
    id_docente            INT IDENTITY PRIMARY KEY,
    numero_mecanografico  CHAR(6)        NOT NULL UNIQUE,
    nome                  NVARCHAR(120)  NOT NULL,
    email                 VARCHAR(254)   NOT NULL UNIQUE,
    ativo                 BIT            NOT NULL,
    criado_utc            DATETIME2      NOT NULL
);

CREATE TABLE disciplina (
    id_disciplina      INT IDENTITY PRIMARY KEY,
    codigo_disciplina  VARCHAR(20)    NOT NULL UNIQUE,
    nome               NVARCHAR(120)  NOT NULL,
    ano                TINYINT        NOT NULL,
    semestre           TINYINT        NOT NULL
);

CREATE TABLE turma (
    id_turma      INT IDENTITY PRIMARY KEY,
    codigo_turma  VARCHAR(20)    NOT NULL UNIQUE,
    curso         NVARCHAR(120)  NOT NULL,
    ano           TINYINT        NOT NULL
);

CREATE TABLE sala (
    id_sala      INT IDENTITY PRIMARY KEY,
    codigo_sala  VARCHAR(20)    NOT NULL UNIQUE,
    edificio     NVARCHAR(120)  NOT NULL,
    capacidade   INT            NOT NULL
);

/* ---------- Planeamento ---------- */

-- Um docente por par disciplina-turma.
CREATE TABLE atribuicao (
    id_atribuicao  INT IDENTITY PRIMARY KEY,
    id_docente     INT NOT NULL REFERENCES docente (id_docente),
    id_disciplina  INT NOT NULL REFERENCES disciplina (id_disciplina),
    id_turma       INT NOT NULL REFERENCES turma (id_turma),
    UNIQUE (id_disciplina, id_turma)
);

-- Repeticao semanal de uma atribuicao numa sala (dia_semana: 1 segunda ... 7 domingo).
CREATE TABLE horario (
    id_horario      INT IDENTITY PRIMARY KEY,
    codigo_horario  VARCHAR(20) NOT NULL UNIQUE,
    id_atribuicao   INT         NOT NULL REFERENCES atribuicao (id_atribuicao),
    id_sala         INT         NOT NULL REFERENCES sala (id_sala),
    dia_semana      TINYINT     NOT NULL,
    hora_inicio     TIME        NOT NULL,
    hora_fim        TIME        NOT NULL,
    data_inicio     DATE        NOT NULL,
    data_fim        DATE        NOT NULL
);

-- Sessao concreta de um horario numa data. Uma aula por horario-data.
-- estado: PREVISTA, REALIZADA ou CANCELADA.
CREATE TABLE aula (
    id_aula              INT IDENTITY PRIMARY KEY,
    codigo_aula          VARCHAR(20)    NOT NULL UNIQUE,
    id_horario           INT            NOT NULL REFERENCES horario (id_horario),
    data_aula            DATE           NOT NULL,
    estado               VARCHAR(10)    NOT NULL,
    motivo_cancelamento  NVARCHAR(500)  NULL,
    UNIQUE (id_horario, data_aula)
);

/* ---------- Contas e ativacao (Etapa 3) ---------- */

CREATE TABLE administrador (
    id_administrador   INT IDENTITY PRIMARY KEY,
    utilizador         VARCHAR(60)    NOT NULL UNIQUE,
    nome               NVARCHAR(120)  NOT NULL,
    hash_palavra_passe VARCHAR(255)   NOT NULL,
    ativo              BIT            NOT NULL,
    criado_utc         DATETIME2      NOT NULL
);

-- So existe depois de o docente ativar a conta.
CREATE TABLE conta_docente (
    id_docente          INT           PRIMARY KEY REFERENCES docente (id_docente),
    hash_palavra_passe  VARCHAR(255)  NOT NULL,
    definida_utc        DATETIME2     NOT NULL
);

-- Ligacao de ativacao ou reposicao (tipo: ATIVACAO ou REPOSICAO). Guarda-se o hash do codigo.
CREATE TABLE ativacao_conta (
    id_ativacao       INT IDENTITY PRIMARY KEY,
    id_docente        INT           NOT NULL REFERENCES docente (id_docente),
    tipo              VARCHAR(10)   NOT NULL,
    hash_codigo       CHAR(64)      NOT NULL UNIQUE,
    criado_utc        DATETIME2     NOT NULL,
    expira_utc        DATETIME2     NOT NULL,
    usado_utc         DATETIME2     NULL,
    invalidado_utc    DATETIME2     NULL,
    id_administrador  INT           NOT NULL REFERENCES administrador (id_administrador)
);

-- Caixa de correio simulada: uma mensagem por ativacao.
CREATE TABLE correio_simulado (
    id_mensagem    INT IDENTITY PRIMARY KEY,
    id_ativacao    INT            NOT NULL UNIQUE REFERENCES ativacao_conta (id_ativacao),
    destinatario   VARCHAR(254)   NOT NULL,
    assunto        NVARCHAR(200)  NOT NULL,
    corpo          NVARCHAR(MAX)  NOT NULL,
    ligacao        VARCHAR(500)   NOT NULL,
    criado_utc     DATETIME2      NOT NULL
);

/* ---------- Presencas e historico (Etapas 4 e 6) ---------- */

-- Uma presenca por aula. O docente e o da aula (aula -> horario -> atribuicao -> docente),
-- por isso a presenca corresponde sempre ao docente responsavel.
-- estado: REGISTADA ou ANULADA; origem: JAVA ou ADMINISTRACAO.
CREATE TABLE presenca (
    id_presenca            INT IDENTITY PRIMARY KEY,
    id_aula                INT            NOT NULL UNIQUE REFERENCES aula (id_aula),
    estado                 VARCHAR(10)    NOT NULL,
    origem                 VARCHAR(15)    NOT NULL,
    instante_presenca_utc  DATETIME2      NOT NULL,
    instante_gravacao_utc  DATETIME2      NOT NULL,
    id_administrador       INT            NULL REFERENCES administrador (id_administrador),
    motivo                 NVARCHAR(500)  NULL
);

CREATE TABLE historico_alteracao (
    id_historico      INT IDENTITY PRIMARY KEY,
    entidade          VARCHAR(30)    NOT NULL,
    id_registo        INT            NOT NULL,
    operacao          VARCHAR(20)    NOT NULL,
    campo             VARCHAR(60)    NULL,
    valor_anterior    NVARCHAR(MAX)  NULL,
    valor_novo        NVARCHAR(MAX)  NULL,
    motivo            NVARCHAR(500)  NOT NULL,
    id_administrador  INT            NOT NULL REFERENCES administrador (id_administrador),
    instante_utc      DATETIME2      NOT NULL
);

COMMIT TRANSACTION;
GO
