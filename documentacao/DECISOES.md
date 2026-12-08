# Registo de decisões

Decisões técnicas em vigor, com o motivo. Serve de base ao relatório e de preparação para a defesa. Quando uma decisão muda, substitui-se a linha: o ficheiro descreve só o estado atual.

## Geral

| Decisão | Motivo |
| --- | --- |
| O PC da defesa só tem Windows 64 bits e SQL Server | Sem resposta do professor sobre o software instalado; reduz o risco na defesa |
| Repositório com as pastas do ZIP de entrega | A entrega final é só gerar o JAR e comprimir a pasta |
| Fazer só o que o enunciado pede | Projeto académico: menos código para explicar na defesa |
| `.gitattributes` com `*.csv -text` | O Git não altera os fins de linha dos CSV fornecidos, incluindo os ficheiros com erros propositados |
| Configuração da ligação num ficheiro externo; no Git só o `*.exemplo.*` | Sem credenciais no repositório (Etapa 1) |

## Base de dados (Etapa 1)

| Decisão | Motivo |
| --- | --- |
| Só PRIMARY KEY, FOREIGN KEY e UNIQUE (13 + 13 + 13), sem CHECK, DEFAULT, índices extra, procedimentos ou triggers | A Etapa 1.2 pede chaves e unicidade; as regras dos campos são aplicadas nas aplicações, como manda o enunciado |
| 13 tabelas: docente, disciplina, turma, sala, atribuicao, horario, aula, administrador, conta_docente, ativacao_conta, correio_simulado, presenca, historico_alteracao | Cobre todas as entidades pedidas na Etapa 1 |
| Chaves internas `INT IDENTITY`; códigos dos CSV com `UNIQUE` | O enunciado permite chaves internas próprias mas exige preservar os códigos externos |
| `numero_mecanografico CHAR(6)` | Preserva os zeros iniciais (Etapa 1.4); os algarismos são validados no Python |
| Atribuição única por `(id_disciplina, id_turma)` | Um docente por par disciplina–turma; o CSV não tem código de atribuição |
| O horário referencia a atribuição; o importador resolve o trio docente, disciplina e turma do CSV | O docente não fica guardado duas vezes e o horário corresponde sempre a uma atribuição real |
| `UNIQUE (id_horario, data_aula)` na aula | Uma única aula por horário e data |
| A presença liga-se só à aula, com `UNIQUE (id_aula)` | Uma presença por aula; o docente obtém-se pela aula (aula → horário → atribuição → docente), por isso a presença é sempre do docente responsável, sem triggers (Etapa 1.3) |
| Instantes em `DATETIME2`, em UTC, com o valor de `SYSUTCDATETIME()` enviado pelas aplicações | O enunciado exige UTC e o instante do SQL Server como referência |
| Conta do docente em tabela separada, criada só na ativação | Um docente importado não tem conta, logo não consegue autenticar-se |
| Códigos de ativação guardados só como hash (`CHAR(64)`) | Se a base for lida, as ligações por usar não podem ser reconstruídas |
| `UNIQUE (id_ativacao)` em `correio_simulado` | Cada ativação gera exatamente uma mensagem simulada |
| Login `gayaponto_app` só com `db_datareader` e `db_datawriter`; a palavra-passe é escolhida na instalação e nunca fica num ficheiro | Menor privilégio e nenhuma credencial no Git |
| Scripts e testes só com CREATE, INSERT, SELECT/WHERE/JOIN e transações | Regra «Como usar SQL sem substituir a matéria da UC» |

## Importação de CSV (Etapa 2)

| Decisão | Motivo |
| --- | --- |
| Cinco ficheiros: `leitor_csv.py` (estrutura), `campos.py` (regras dos campos), `validador.py` (classificação), `base_dados.py` (SQL Server), `importar.py` (comandos) | Cada parte tem uma responsabilidade; a validação não depende da base e testa-se sem ela |
| Ordem de verificação: campos e referências pela ordem do cabeçalho → duplicado no ficheiro → duplicado na base → conflitos de horário | Reproduz exatamente os ficheiros de ocorrências esperadas (135 e 6 linhas) |
| Ano da turma igual ao da disciplina, aula no dia e período do horário e atribuição do horário tratados como regras de campos e referências | Estão na lista «Regras dos campos» do enunciado; os conflitos de horário são a regra de negócio |
| Pré-visualização mostra linha, estado, código, dados e motivo em todas as linhas | Etapa 2.6: «linha de origem, dados, estado e motivo» |
| A importação lê de novo a base e revalida dentro da transação das inserções | Etapa 2.7: «revalidar a situação atual» |
| Ocorrências gravadas em CSV, com as colunas dos ficheiros esperados mais o motivo | Permite comparar diretamente com `ocorrencias_esperadas_*.csv` |
| Driver ODBC indicado no `config.ini` | O nome do driver varia entre PCs (17 ou 18) |
| 7 testes automáticos, um por verificação do enunciado, sem base de dados | Totais dos dados base, reimportação, 135 e horarios_6 linha a linha, modelos, 3 ficheiros inválidos, intervalos consecutivos |
| Testes, ocorrências e capturas em `testes_e_resultados/etapaN`; `base_dados` só com os scripts de criação | Etapa 10: a pasta `testes_e_resultados` leva os testes e as evidências |
