# Etapa 1 — testes da base de dados

| Ficheiro a gerar | Comando | Esperado |
| --- | --- | --- |
| `resultado_verificar_estrutura.txt` | Na pasta `base_dados`: `sqlcmd -S localhost\SQLEXPRESS -E -C -i 04_verificar_estrutura.sql -o ..\testes_e_resultados\etapa1\resultado_verificar_estrutura.txt` | 13 tabelas; 39 restrições |
| `resultado_teste_restricoes.txt` | Nesta pasta: `sqlcmd -S localhost\SQLEXPRESS -E -C -i teste_restricoes.sql -o resultado_teste_restricoes.txt` | 11 testes com a resposta esperada |
