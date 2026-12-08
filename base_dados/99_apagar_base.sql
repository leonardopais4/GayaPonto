/* =====================================================================
   GayaPonto - 99_apagar_base.sql
   APAGA a base GayaPonto, todos os dados e o login gayaponto_app,
   para recomecar do zero (entre ensaios e antes da demonstracao).
   Uso (sem -b): sqlcmd -S localhost\SQLEXPRESS -E -C -i 99_apagar_base.sql
   Se a base ou o login ja nao existirem, aparece uma mensagem de erro
   que pode ser ignorada.
   ===================================================================== */
USE master;
GO

-- Desliga outras ligacoes abertas (SSMS, Java, PHP) para a base poder ser apagada.
ALTER DATABASE GayaPonto SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
GO

DROP DATABASE IF EXISTS GayaPonto;
GO

DROP LOGIN gayaponto_app;
GO
