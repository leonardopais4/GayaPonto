/* GayaPonto - 04_verificar_estrutura.sql
   Lista o que foi criado (nao altera nada). Esperado numa base acabada de criar:
     tabelas ...... (13 rows affected)
     restricoes ... (39 rows affected): 13 PRIMARY_KEY, 13 FOREIGN_KEY, 13 UNIQUE */
USE GayaPonto;
GO
SELECT name AS tabela FROM sys.tables;
SELECT OBJECT_NAME(parent_object_id) AS tabela, type_desc AS tipo, name AS restricao
FROM sys.objects WHERE type IN ('PK', 'F', 'UQ');
SELECT SYSUTCDATETIME() AS instante_servidor_utc;
GO
