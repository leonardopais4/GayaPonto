"""Testes da validacao (Etapa 2), sem base de dados: a base e substituida por um
Estado em memoria preenchido com os Dados_Base.

Uso, nesta pasta (testes_e_resultados/etapa2):   py test_importacao.py -v
"""
import csv
import os
import sys
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(AQUI, '..', '..')
sys.path.insert(0, os.path.join(RAIZ, 'codigo_fonte', 'python'))

from leitor_csv import ErroEstrutural, ler_csv  # noqa: E402
from validador import CABECALHOS, ORDEM, Estado, classificar, totais  # noqa: E402

DADOS = os.path.join(RAIZ, 'dados', 'fornecidos')


def analisar(tipo, pasta, ficheiro, estado):
    return classificar(tipo, ler_csv(os.path.join(DADOS, pasta, ficheiro), CABECALHOS[tipo]), estado)


def estado_com_dados_base():
    """Simula a importacao dos 7 ficheiros base numa base vazia."""
    e = Estado()
    for tipo in ORDEM:
        for o in analisar(tipo, 'Dados_Base', f'{tipo}.csv', e):
            if o.estado == 'CANDIDATO':
                e.acrescentar(tipo, o.registo)
    return e


def esperadas(ficheiro):
    with open(os.path.join(DADOS, 'Dados_Algoritmos', ficheiro), encoding='utf-8-sig') as f:
        return [(int(r['linha_origem']), r['identificador'], r['estado'], r['codigo'])
                for r in csv.DictReader(f, delimiter=';')]


class TestImportacao(unittest.TestCase):

    def test_dados_base_em_base_vazia(self):
        e = Estado()
        esperado = [12, 6, 4, 4, 12, 24, 388]
        for tipo, n in zip(ORDEM, esperado):
            ocorrencias = analisar(tipo, 'Dados_Base', f'{tipo}.csv', e)
            self.assertEqual(totais(ocorrencias)['CANDIDATO'], n, tipo)
            for o in ocorrencias:
                e.acrescentar(tipo, o.registo)

    def test_reimportar_da_so_duplicados(self):
        e = estado_com_dados_base()
        for tipo in ORDEM:
            ocorrencias = analisar(tipo, 'Dados_Base', f'{tipo}.csv', e)
            self.assertEqual(totais(ocorrencias)['DUPLICADO_BD'], len(ocorrencias), tipo)

    def test_docentes_135_igual_ao_esperado(self):
        oc = analisar('docentes', 'Dados_Algoritmos', 'docentes_135_com_erros.csv', estado_com_dados_base())
        self.assertEqual([(o.linha, o.identificador, o.estado, o.codigo) for o in oc],
                         esperadas('ocorrencias_esperadas_docentes_135.csv'))

    def test_horarios_6_igual_ao_esperado(self):
        oc = analisar('horarios', 'Dados_Algoritmos', 'horarios_6_com_erros.csv', estado_com_dados_base())
        self.assertEqual([(o.linha, o.identificador, o.estado, o.codigo) for o in oc],
                         esperadas('ocorrencias_esperadas_horarios_6.csv'))

    def test_templates_validos_sem_linhas(self):
        for tipo in ORDEM:
            self.assertEqual(ler_csv(os.path.join(DADOS, 'Modelos_Importacao', f'{tipo}_template.csv'),
                                     CABECALHOS[tipo]), [])

    def test_ficheiros_com_erro_estrutural(self):
        for ficheiro, codigo in (('docentes_zero_bytes.csv', 'FICHEIRO_VAZIO'),
                                 ('docentes_cabecalho_incorreto.csv', 'CABECALHO_INCORRETO'),
                                 ('docentes_separador_incorreto.csv', 'SEPARADOR_INCORRETO')):
            with self.assertRaises(ErroEstrutural) as ctx:
                ler_csv(os.path.join(DADOS, 'Modelos_Importacao', ficheiro), CABECALHOS['docentes'])
            self.assertEqual(ctx.exception.codigo, codigo, ficheiro)

    def test_intervalos_consecutivos_nao_colidem(self):
        # H0001 e do docente 100001 a segunda das 09:00 as 10:30; este comeca as 10:30.
        linha = ['H9101', '100001', 'PROG', 'EI1A', 'S01', '1', '10:30', '12:00', '2026-11-09', '2027-03-01']
        oc = classificar('horarios', [(2, linha)], estado_com_dados_base())
        self.assertEqual(oc[0].estado, 'CANDIDATO')


if __name__ == '__main__':
    unittest.main()
