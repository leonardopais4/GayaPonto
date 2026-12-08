# Etapa 2 — testes da importação

Os comandos correm na pasta `codigo_fonte\python`. O `importar.py` grava um CSV de resultados em `ocorrencias\` por cada execução; depois de cada teste, esses ficheiros são arrumados na subpasta correspondente. As capturas de ecrã ficam em `capturas\`.

| Teste | O que o enunciado pede | Ficheiros testados | Resultado esperado | Resultados em `ocorrencias\` |
| --- | --- | --- | --- | --- |
| Testes automáticos | — | `test_importacao.py` (nesta pasta: `py test_importacao.py -v`) | 7 testes OK | — |
| Importação dos dados base | «Os sete ficheiros devem produzir os totais» | `dados\fornecidos\Dados_Base`, pela ordem obrigatória, com `importar` | 12, 6, 4, 4, 12, 24, 388 INSERIDO | `Importação_Dados_Base` |
| Reimportação | «Reimportar os mesmos ficheiros deve produzir duplicados» | os mesmos 7 | só DUPLICADO_BD, 0 inseridos | `Reimportação` |
| Ficheiros com erros | «docentes_135 … 100/20/10/5; horarios_6 … 1/3/1/1; comparar cada linha com ocorrencias_esperadas» | `dados\fornecidos\Dados_Algoritmos\docentes_135_com_erros.csv` e `horarios_6_com_erros.csv`, só com `pre-visualizar` | totais indicados; `Compare-Object` sem diferenças | `Ficheiros com Erros` |
| Modelos de importação | «Três ficheiros intencionalmente inválidos»; «um template só com cabeçalho é válido e processa zero linhas» | `dados\fornecidos\Modelos_Importacao\docentes_zero_bytes.csv`, `docentes_cabecalho_incorreto.csv`, `docentes_separador_incorreto.csv` e `docentes_template.csv` | FICHEIRO_VAZIO, CABECALHO_INCORRETO, SEPARADOR_INCORRETO; template com 0 linhas | `Modelo de Importação` (só o do template) |
| CSV de teste do grupo | «Criar novos CSV de teste» | `CSV de Teste\*.csv`, só com `pre-visualizar` | tabela seguinte | `CSV de Teste` |
| Cancelamento | «Só importar após confirmação explícita» | `dados\fornecidos\Dados_Algoritmos\docentes_100_desordenados.csv` com `importar`, responder `n` | «Importacao cancelada» | `cancelamento_importação.txt` (saída do ecrã) |

Os erros estruturais não gravam resultados em `ocorrencias\`: a evidência são as capturas.

| Captura (`capturas\`) | O que mostra |
| --- | --- |
| `comparação_ocorrencias_esperadas.png` | `Compare-Object` sem diferenças para `docentes_135` e `horarios_6` |
| `erros_estruturais.png` | Os 3 ficheiros inválidos dos modelos de importação |
| `template_vazio.png` | Modelo só com cabeçalho: 0 linhas |
| `csv_teste_erros_estruturais.png` | Os 4 CSV de teste com erros estruturais |

## CSV de teste criados pelo grupo (`CSV de Teste\`)

| Ficheiro | O que testa | Esperado |
| --- | --- | --- |
| `docentes_formato_valido.csv` | Sem BOM; campo entre aspas com `;`; linha vazia; espaços exteriores e email em maiúsculas | 3 CANDIDATO nas linhas 2, 4 e 5; nome `Costa; Ana`; email `ana.lopes@ispgaya.pt` |
| `docentes_sintaxe_invalida.csv` | Sintaxe inválida (aspas por fechar) | SINTAXE_INVALIDA |
| `docentes_campos_a_mais.csv` | Campos a mais | NUMERO_CAMPOS |
| `docentes_campos_a_menos.csv` | Campos a menos | NUMERO_CAMPOS |
| `docentes_quebra_linha.csv` | Quebra de linha dentro de um campo | QUEBRA_LINHA_CAMPO |
| `horarios_conflitos.csv` | Conflitos de turma e de sala (contra a base e contra uma linha anterior); intervalos consecutivos | linha 2 CONFLITO_TURMA; 3 CANDIDATO; 4 CONFLITO_SALA; 5 CANDIDATO |
| `aulas_erros.csv` | Data fora do dia ou período do horário; horário inexistente; par horário–data repetido; estado inválido | 2 DATA_FORA_HORARIO; 3 HORARIO_INEXISTENTE; 4 DUPLICADO_BD; 5 ESTADO_INVALIDO |

## Fica para a Etapa 8

«Uma falha técnica deve reverter todas as inserções dessa execução» (o código faz o ROLLBACK; a demonstração está na lista de verificação da Etapa 8) e a importação do CSV exportado pelo Java com os 100 candidatos do ficheiro de 135 linhas (depende da Etapa 5).
