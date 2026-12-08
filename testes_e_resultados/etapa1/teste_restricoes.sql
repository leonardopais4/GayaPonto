/* GayaPonto - teste_restricoes.sql (Etapa 1)
   Testa as chaves e as unicidades. Tudo corre numa transacao desfeita no fim.
   Uso, nesta pasta (sem -b):
     sqlcmd -S localhost\SQLEXPRESS -E -C -i teste_restricoes.sql -o resultado_teste_restricoes.txt
   Cada teste escreve o que se espera; por baixo, o SQL Server responde.
   "ERRO UNIQUE"  -> mensagem "Msg 2627 ... Violation of UNIQUE KEY constraint"
   "ERRO FK"      -> mensagem "Msg 547 ... conflicted with the FOREIGN KEY constraint"
   "ACEITE"       -> "(1 rows affected)" */
SET XACT_ABORT OFF;
USE GayaPonto;
GO
BEGIN TRANSACTION;
GO

PRINT '--- Preparacao: dados validos';
INSERT docente (numero_mecanografico, nome, email, ativo, criado_utc) VALUES ('000123', N'Docente Teste', 'teste01@ispgaya.pt', 1, SYSUTCDATETIME());
INSERT docente (numero_mecanografico, nome, email, ativo, criado_utc) VALUES ('000126', N'Segundo Teste', 'teste05@ispgaya.pt', 1, SYSUTCDATETIME());
INSERT disciplina (codigo_disciplina, nome, ano, semestre) VALUES ('TST', N'Disciplina Teste', 2, 1);
INSERT turma (codigo_turma, curso, ano) VALUES ('TT2A', N'Curso Teste', 2);
INSERT sala (codigo_sala, edificio, capacidade) VALUES ('ST1', N'Edificio Teste', 30);
INSERT atribuicao (id_docente, id_disciplina, id_turma)
    SELECT d.id_docente, x.id_disciplina, t.id_turma FROM docente d, disciplina x, turma t
    WHERE d.numero_mecanografico = '000123' AND x.codigo_disciplina = 'TST' AND t.codigo_turma = 'TT2A';
INSERT horario (codigo_horario, id_atribuicao, id_sala, dia_semana, hora_inicio, hora_fim, data_inicio, data_fim)
    SELECT 'HT1', a.id_atribuicao, s.id_sala, 1, '10:00', '11:30', '2026-11-09', '2027-03-01'
    FROM atribuicao a JOIN disciplina x ON x.id_disciplina = a.id_disciplina, sala s
    WHERE x.codigo_disciplina = 'TST' AND s.codigo_sala = 'ST1';
INSERT aula (codigo_aula, id_horario, data_aula, estado) SELECT 'AT1', id_horario, '2026-11-09', 'PREVISTA' FROM horario WHERE codigo_horario = 'HT1';
INSERT administrador (utilizador, nome, hash_palavra_passe, ativo, criado_utc) VALUES ('admin_teste', N'Admin Teste', 'x', 1, SYSUTCDATETIME());
INSERT ativacao_conta (id_docente, tipo, hash_codigo, criado_utc, expira_utc, id_administrador)
    SELECT d.id_docente, 'ATIVACAO', REPLICATE('a', 64), SYSUTCDATETIME(), DATEADD(MINUTE, 30, SYSUTCDATETIME()), m.id_administrador
    FROM docente d, administrador m WHERE d.numero_mecanografico = '000123' AND m.utilizador = 'admin_teste';
INSERT correio_simulado (id_ativacao, destinatario, assunto, corpo, ligacao, criado_utc)
    SELECT id_ativacao, 'teste01@ispgaya.pt', N'Ativacao', N'Texto', 'http://localhost/ativar.php?c=x', SYSUTCDATETIME()
    FROM ativacao_conta WHERE hash_codigo = REPLICATE('a', 64);
GO

PRINT 'T01 Numero mecanografico guarda os zeros iniciais - ESPERADO: 000123';
SELECT numero_mecanografico FROM docente WHERE email = 'teste01@ispgaya.pt';
GO
PRINT 'T02 Numero mecanografico repetido - ESPERADO: ERRO UNIQUE em docente';
INSERT docente (numero_mecanografico, nome, email, ativo, criado_utc) VALUES ('000123', N'Outro', 'teste02@ispgaya.pt', 1, SYSUTCDATETIME());
GO
PRINT 'T03 Email repetido - ESPERADO: ERRO UNIQUE em docente';
INSERT docente (numero_mecanografico, nome, email, ativo, criado_utc) VALUES ('000124', N'Outro', 'teste01@ispgaya.pt', 1, SYSUTCDATETIME());
GO
PRINT 'T04 Segundo docente na mesma disciplina-turma - ESPERADO: ERRO UNIQUE em atribuicao';
INSERT atribuicao (id_docente, id_disciplina, id_turma)
    SELECT d.id_docente, x.id_disciplina, t.id_turma FROM docente d, disciplina x, turma t
    WHERE d.numero_mecanografico = '000126' AND x.codigo_disciplina = 'TST' AND t.codigo_turma = 'TT2A';
GO
PRINT 'T05 Horario com sala inexistente - ESPERADO: ERRO FK (tabela sala)';
INSERT horario (codigo_horario, id_atribuicao, id_sala, dia_semana, hora_inicio, hora_fim, data_inicio, data_fim)
    SELECT 'HT2', id_atribuicao, -1, 2, '09:00', '10:00', data_inicio, data_fim FROM horario WHERE codigo_horario = 'HT1';
GO
PRINT 'T06 Segunda aula no mesmo horario-data - ESPERADO: ERRO UNIQUE em aula';
INSERT aula (codigo_aula, id_horario, data_aula, estado) SELECT 'AT9', id_horario, '2026-11-09', 'PREVISTA' FROM horario WHERE codigo_horario = 'HT1';
GO
PRINT 'T07 Presenca valida - ESPERADO: ACEITE';
INSERT presenca (id_aula, estado, origem, instante_presenca_utc, instante_gravacao_utc)
    SELECT id_aula, 'REGISTADA', 'JAVA', SYSUTCDATETIME(), SYSUTCDATETIME() FROM aula WHERE codigo_aula = 'AT1';
GO
PRINT 'T08 Segunda presenca na mesma aula - ESPERADO: ERRO UNIQUE em presenca';
INSERT presenca (id_aula, estado, origem, instante_presenca_utc, instante_gravacao_utc)
    SELECT id_aula, 'REGISTADA', 'JAVA', SYSUTCDATETIME(), SYSUTCDATETIME() FROM aula WHERE codigo_aula = 'AT1';
GO
PRINT 'T09 Presenca numa aula inexistente - ESPERADO: ERRO FK (tabela aula)';
INSERT presenca (id_aula, estado, origem, instante_presenca_utc, instante_gravacao_utc) VALUES (-1, 'REGISTADA', 'JAVA', SYSUTCDATETIME(), SYSUTCDATETIME());
GO
PRINT 'T10 Docente da presenca obtido pela aula - ESPERADO: 000123';
SELECT d.numero_mecanografico FROM presenca p
JOIN aula a ON a.id_aula = p.id_aula
JOIN horario h ON h.id_horario = a.id_horario
JOIN atribuicao t ON t.id_atribuicao = h.id_atribuicao
JOIN docente d ON d.id_docente = t.id_docente
WHERE a.codigo_aula = 'AT1';
GO
PRINT 'T11 Segunda mensagem para a mesma ativacao - ESPERADO: ERRO UNIQUE em correio_simulado';
INSERT correio_simulado (id_ativacao, destinatario, assunto, corpo, ligacao, criado_utc)
    SELECT id_ativacao, 'teste01@ispgaya.pt', N'Repetida', N'Texto', 'http://localhost/ativar.php?c=y', SYSUTCDATETIME()
    FROM ativacao_conta WHERE hash_codigo = REPLICATE('a', 64);
GO

ROLLBACK TRANSACTION;
GO
PRINT '--- Fim: transacao desfeita - ESPERADO: 0 linhas';
SELECT numero_mecanografico FROM docente WHERE email = 'teste01@ispgaya.pt';
GO
