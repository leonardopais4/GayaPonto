/* =====================================================================
   GayaPonto - 03_criar_utilizador_app.sql
   Cria o login usado pelas aplicacoes (Java, PHP, Python), so com
   permissao para ler e escrever dados na base GayaPonto.

   A palavra-passe NAO esta no ficheiro: e passada ao sqlcmd pela variavel
   APP_PASSWORD. Exemplo:
     sqlcmd -S localhost\SQLEXPRESS -E -C -b -i 03_criar_utilizador_app.sql -v APP_PASSWORD="Gaya#Ponto2027"

   Requisito: SQL Server em autenticacao mista (INSTRUCOES.txt, secao 2.1).
   ===================================================================== */
USE master;
GO

CREATE LOGIN gayaponto_app
    WITH PASSWORD = N'$(APP_PASSWORD)',
         DEFAULT_DATABASE = GayaPonto,
         CHECK_EXPIRATION = OFF;
GO

USE GayaPonto;
GO

CREATE USER gayaponto_app FOR LOGIN gayaponto_app;
GO

-- Ler (SELECT) e escrever (INSERT, UPDATE, DELETE). Nao pode alterar tabelas.
ALTER ROLE db_datareader ADD MEMBER gayaponto_app;
ALTER ROLE db_datawriter ADD MEMBER gayaponto_app;
GO
