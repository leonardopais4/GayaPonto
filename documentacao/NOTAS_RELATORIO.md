# Notas para o relatório — material das etapas futuras

Material preparado para as secções do relatório ainda por escrever; sai daqui quando entra no relatório. Os exemplos usam os dados reais de `dados/fornecidos/Dados_Base`. Nada aqui é resultado experimental.

## Etapas 3, 4 e 6 — pontos a explicar

- Ativação: código aleatório, só o hash SHA-256 guardado, 30 min, uso único; mensagem simulada sem palavra-passe; página de ativação é a única sem sessão de administrador; mínimo 8 caracteres + confirmação; reposição invalida ligações anteriores e a antiga palavra-passe vale até à confirmação da nova.
- Posto: janela [início − 15 min, fim) com instante do SQL Server; aula das 10:00–11:30 → aceita 09:45 a 11:29:59, recusa 09:44 e 11:30. Revalidar na gravação. Presença existente → mostrar sem alterar; ANULADA → não recriar. Sessão termina após 30 s.
- Indicadores: aulas REALIZADAS, presenças REGISTADAS nessas aulas, faltas = diferença, % = 100 × presenças / realizadas; «Sem dados»; 2 aulas + 1 presença = 50,00%.

## Etapa 5 — exemplos (obrigatórios no relatório: pesquisa binária, colisão, heap)

**Pesquisa binária** — 12 docentes ordenados, 100001..100012 nas posições 0..11, meio = ⌊(início+fim)/2⌋.
- 100009: meio 5 (100006, menor → início 6); meio 8 (100009) encontrado. 2 comparações (sequencial: 9).
- 100013: posições 5, 8, 10, 11; termina com início 12 > fim 11. 4 comparações (sequencial: 12). Limite ⌊log₂ 12⌋ + 1 = 4.

**Colisão** — h(k) = k mod 11, inserção de 100001, 100012, 100002:
- h(100001) = 0, h(100012) = 0 (diferem em 11), h(100002) = 1.
- Encadeamento: bucket 0 = 100001 → 100012; bucket 1 = 100002.
- Sondagem linear: 0 = 100001, 1 = 100012, 2 = 100002 (agrupamento primário). Remover 100012 → marcador de eliminado na posição 1, senão a pesquisa de 100002 parava aí.

**Heap** — 6 primeiros de docentes.csv: 100006, 100011, 100004, 100002, 100007, 100008. Construção bottom-up: posição 2 troca com 100008; posição 1 fica; posição 0 troca com 100011 e depois com 100007. Resultado [100011, 100007, 100008, 100002, 100006, 100004]. Filhos 2i+1 e 2i+2, pai ⌊(i−1)/2⌋.

## Complexidade (secção a escrever com a etapa 5)

| Algoritmo | Melhor | Esperado | Pior | Memória | Estável |
| --- | --- | --- | --- | --- | --- |
| Bubble (paragem antecipada) | O(n) | O(n²) | O(n²) | O(1) | Sim |
| Selection | O(n²) | O(n²) | O(n²) | O(1) | Não |
| Insertion | O(n) | O(n²) | O(n²) | O(1) | Sim |
| HeapSort | O(n log n) | O(n log n) | O(n log n) | O(1) | Não |

- n = 10 000: n(n−1)/2 = 49 995 000 comparações vs 2n log₂ n ≈ 265 754.
- HeapSort não é estável → na exportação por nome, o desempate por número tem de estar na chave.
- Pesquisa: sequencial O(n); binária O(log n) após ordenar; encadeamento O(1+α); sondagem ≈ ½(1+1/(1−α)) com sucesso e ½(1+1/(1−α)²) sem; ABP O(h) com h entre ⌊log₂ n⌋ e n−1 (ordenados/inversos → h = 999 com 1 000 registos).
- Índice vs consulta: k consultas sequenciais O(kn) vs ordenar + binária O(n log n + k log n).
- Crescimento: tudo polinomial; gerar horários automaticamente seria coloração de grafos (NP-completo); o sistema só verifica conflitos de horários propostos.

## Etapa 8 — metodologia dos ensaios

- n = 100, 1 000, 10 000; desordenados, ordenados, inversos (as três de 1 000 têm as mesmas pessoas).
- Cópia equivalente antes de cada execução; ≥ 5 aquecimentos Java; 10 repetições medidas; só o algoritmo cronometrado (`System.nanoTime()`, `time.perf_counter_ns()`); pesquisas em lotes ≥ 1 000.
- Registar tempo bruto, comparações, trocas; verificar resultado ordenado e mesmos elementos.
- Mediana e IQR, indicando o método dos quartis.
- Previsões a confirmar: ordenados → Insertion/Bubble ≈ n comparações; Selection igual nas três ordens; 1 000 → 10 000: quadráticos ×100, HeapSort ×13; Java vs Python compara-se a forma de crescimento, não o valor absoluto.

## Etapa 8 — lista de testes (resultado esperado)

T01–T07 (importação, Etapa 2): feitos, ver relatório 7.2 · T08 falha técnica → reversão · T10 docente não ativado → recusado · T11 correio simulado sem palavra-passe · T12 PHP define, Java aceita · T13 ligação usada/expirada → recusada · T14 reposição: antiga até confirmar, depois só a nova · T15 gestão sem sessão → recusado · T16 docente inativo → recusado · T17 09:44 / 09:45 / 11:29 / 11:30 → R/A/A/R · T18 repetir presença → sem duplicação · T19 aula alheia/cancelada/realizada → recusado · T20 30 s → sessão limpa · T21 conflito / consecutivo / horário-data repetido → R/A/R · T22 anular com motivo → histórico · T23 sem realizadas → «Sem dados» · T24 2 aulas + 1 presença → 50,00% · T25 cancelar uma → sai do denominador · T30–T37 pesquisas (vazio, 1 elemento, extremos), binária desativada sem ordenação, 4 ordenações, dispersão (colisões, remoção, cheia), desfazer exclusão, exportar 100 candidatos Java → importar Python = 100, exportações Python iguais com os dois algoritmos, presença Java visível no PHP.
