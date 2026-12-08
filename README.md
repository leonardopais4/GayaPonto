# GayaPonto — Sistema de gestão de presenças de docentes

Trabalho prático de Linguagens e Teoria da Computação, 2026/2027.

O docente regista a chegada à aula num posto Java; a administração gere planeamento, contas e registos num portal PHP; os dados entram e saem por CSV com Python; o SQL Server guarda tudo.

## Estrutura

A estrutura é a mesma do ZIP de entrega (Etapa 10 do enunciado).

| Pasta | Conteúdo |
| --- | --- |
| `base_dados/` | Scripts SQL de criação da estrutura e testes das restrições |
| `codigo_fonte/java/` | Posto de presenças e modo de trabalho com dados |
| `codigo_fonte/php/` | Portal de gestão, instalação, ativação e correio simulado |
| `codigo_fonte/python/` | Validação, importação e exportação de CSV |
| `aplicacao_java/` | JAR executável, `iniciar.bat` e runtime (gerados no fim) |
| `dados/fornecidos/` | CSV fornecidos pelo docente, sem alterações |
| `testes_e_resultados/` | Resultados de testes, ocorrências e medições, por etapa |
| `documentacao/` | Relatório (Word, template ISPGAYA), registo de decisões, registo de uso de IA, notas para o relatório |
| `INSTRUCOES.txt` | Instalação, configuração e execução (entregue na raiz do ZIP) |

## Estado

| Etapa | Descrição | Estado |
| --- | --- | --- |
| 1 | Base de dados SQL Server | Scripts feitos, por executar no Windows |
| 2 | Importação CSV (Python) | Feita e testada sem base; por executar no Windows |
| 3 | Ativação de contas (PHP) | Por fazer |
| 4 | Registo de presença (Java) | Por fazer |
| 5 | Algoritmos e estruturas (Java) | Por fazer |
| 6 | Gestão administrativa (PHP) | Por fazer |
| 7 | Exportação (Python) | Por fazer |
| 8 | Testes e medições | Por fazer |
| 9 | Relatório | Em curso |
| 10 | Entrega executável | Por fazer |

## Regras do grupo

- Nunca fazer commit de palavras-passe: usar sempre os ficheiros `*.exemplo.*`.
- Não usar `ORDER BY`, `GROUP BY`, `DISTINCT`, agregações, `sort()`, `sorted()`, `Collections.sort` e equivalentes nas funcionalidades avaliadas.
- Cada decisão importante fica em `documentacao/DECISOES.md`; cada uso de IA em `documentacao/REGISTO_IA.md`.
