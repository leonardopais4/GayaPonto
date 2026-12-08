@echo off
REM ====================================================================
REM GayaPonto - cria a base de dados completa numa instancia vazia.
REM Uso:   criar_base_dados.bat [servidor]
REM Ex.:   criar_base_dados.bat localhost\SQLEXPRESS
REM Pede a palavra-passe do login gayaponto_app (nao fica guardada).
REM ====================================================================
setlocal
cd /d "%~dp0"

set "SERVIDOR=%~1"
if "%SERVIDOR%"=="" set "SERVIDOR=localhost\SQLEXPRESS"

where sqlcmd >nul 2>nul
if errorlevel 1 (
    echo ERRO: sqlcmd nao encontrado. Ver INSTRUCOES.txt, secao 1.
    exit /b 1
)

set /p "APP_PASSWORD=Palavra-passe para o login gayaponto_app: "

echo.
echo [1/4] A criar a base no servidor %SERVIDOR% ...
sqlcmd -S "%SERVIDOR%" -E -C -b -i 01_criar_base.sql || goto erro
echo [2/4] A criar tabelas ...
sqlcmd -S "%SERVIDOR%" -E -C -b -i 02_criar_tabelas.sql || goto erro
echo [3/4] A criar o utilizador da aplicacao ...
sqlcmd -S "%SERVIDOR%" -E -C -b -i 03_criar_utilizador_app.sql -v APP_PASSWORD="%APP_PASSWORD%" || goto erro
echo [4/4] A verificar ...
sqlcmd -S "%SERVIDOR%" -E -C -b -i 04_verificar_estrutura.sql || goto erro

echo.
echo Base de dados pronta.
exit /b 0

:erro
echo.
echo ERRO: a criacao parou. Ler a mensagem acima.
exit /b 1
