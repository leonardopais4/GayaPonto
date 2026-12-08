"""Validacao e importacao de CSV para a base GayaPonto (Etapa 2).

  py importar.py pre-visualizar <tipo> <ficheiro.csv>
  py importar.py importar <tipo> <ficheiro.csv> [--confirmar]

<tipo>: docentes, disciplinas, turmas, salas, atribuicoes, horarios, aulas (importar por esta ordem).
pre-visualizar nunca altera a base. importar pede confirmacao (ou --confirmar), revalida contra
a base atual e insere os candidatos numa so transacao; uma falha tecnica reverte tudo.
As ocorrencias ficam em testes_e_resultados/etapa2/ocorrencias.
"""
import argparse
import csv
import os
from datetime import datetime

import base_dados
from leitor_csv import ErroEstrutural, ler_csv
from validador import CABECALHOS, ORDEM, classificar, totais

PASTA_OCORRENCIAS = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 '..', '..', 'testes_e_resultados', 'etapa2', 'ocorrencias')


def guardar_ocorrencias(ficheiro, modo, ocorrencias):
    os.makedirs(PASTA_OCORRENCIAS, exist_ok=True)
    nome = os.path.splitext(os.path.basename(ficheiro))[0]
    destino = os.path.join(PASTA_OCORRENCIAS, f"{nome}_{modo}_{datetime.now():%Y%m%d-%H%M%S}.csv")
    with open(destino, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['linha_origem', 'identificador', 'estado', 'codigo', 'motivo', 'dados'])
        for o in ocorrencias:
            w.writerow([o.linha, o.identificador, o.estado, o.codigo, o.motivo, o.dados])
    print('Ocorrencias guardadas em', os.path.normpath(destino))


def mostrar(ocorrencias, aceites):
    """aceites: 'CANDIDATO' na pre-visualizacao, 'INSERIDO' depois de importar."""
    print('Linha  Estado              Codigo                 Dados | Motivo')
    for o in ocorrencias:
        print(f'{o.linha:>5}  {o.estado:<19} {o.codigo:<22} {o.dados} | {o.motivo}')
    t = totais(ocorrencias)
    nome = 'Candidatos' if aceites == 'CANDIDATO' else 'Inseridos'
    print(f'\nTotal: {len(ocorrencias)} | {nome}: {t[aceites]} | '
          f'Invalidos: {t["INVALIDO"]} | Duplicados no ficheiro: {t["DUPLICADO_FICHEIRO"]} | '
          f'Duplicados na base: {t["DUPLICADO_BD"]}')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('modo', choices=['pre-visualizar', 'importar'])
    p.add_argument('tipo', choices=ORDEM)
    p.add_argument('ficheiro')
    p.add_argument('--confirmar', action='store_true')
    a = p.parse_args()

    try:
        linhas = ler_csv(a.ficheiro, CABECALHOS[a.tipo])
    except ErroEstrutural as e:
        print(f'ERRO ESTRUTURAL ({e.codigo}): {e.motivo}\nNada foi processado nem gravado.')
        return

    ligacao = base_dados.ligar()
    cur = ligacao.cursor()
    ocorrencias = classificar(a.tipo, linhas, base_dados.carregar_estado(cur))
    mostrar(ocorrencias, 'CANDIDATO')

    candidatos = totais(ocorrencias)['CANDIDATO']
    if a.modo == 'pre-visualizar' or candidatos == 0:
        print('A base de dados nao foi alterada.')
        guardar_ocorrencias(a.ficheiro, a.modo, ocorrencias)
        ligacao.close()
        return
    if not a.confirmar and input(f'\nInserir {candidatos} registo(s)? [s/N] ').strip().lower() != 's':
        print('Importacao cancelada. A base de dados nao foi alterada.')
        ligacao.close()
        return

    try:
        # Revalidar contra a situacao atual e inserir, tudo na mesma transacao.
        ocorrencias = classificar(a.tipo, linhas, base_dados.carregar_estado(cur))
        for o in ocorrencias:
            if o.estado == 'CANDIDATO':
                base_dados.inserir(cur, a.tipo, o.registo)
                o.estado = 'INSERIDO'
        ligacao.commit()
    except Exception as e:
        ligacao.rollback()
        print(f'ERRO TECNICO: {e}\nTodas as insercoes desta execucao foram revertidas.')
        ligacao.close()
        return

    print('\nResultado da importacao:')
    mostrar(ocorrencias, 'INSERIDO')
    guardar_ocorrencias(a.ficheiro, a.modo, ocorrencias)
    ligacao.close()


if __name__ == '__main__':
    main()
