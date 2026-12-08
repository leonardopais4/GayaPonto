#Leitura do CSV e validacao da estrutura (Etapa 2, pontos 1 e 2).
#UTF-8 com ou sem BOM, separador ';', aspas tratadas pelo modulo csv.
#Qualquer erro aqui impede o processamento do ficheiro inteiro.

import csv
import io


class ErroEstrutural(Exception):
    def __init__(self, codigo, motivo):
        super().__init__(motivo)
        self.codigo = codigo
        self.motivo = motivo


def ler_csv(caminho, cabecalho):
    #Devolve a lista de (numero_da_linha, campos), sem o cabecalho.
    with open(caminho, 'rb') as f:
        dados = f.read()
    if len(dados) == 0:
        raise ErroEstrutural('FICHEIRO_VAZIO', 'O ficheiro tem zero bytes.')
    try:
        texto = dados.decode('utf-8-sig')  # 'utf-8-sig' aceita com ou sem BOM
    except UnicodeDecodeError:
        raise ErroEstrutural('CODIFICACAO_INVALIDA', 'O ficheiro nao esta em UTF-8.')

    leitor = csv.reader(io.StringIO(texto, newline=''), delimiter=';', strict=True)
    linhas = []
    cabecalho_lido = False
    fim_anterior = 0
    try:
        for campos in leitor:
            numero = fim_anterior + 1           # linha onde o registo comeca
            fim_anterior = leitor.line_num
            if leitor.line_num > numero:        # o registo ocupou mais de uma linha
                raise ErroEstrutural('QUEBRA_LINHA_CAMPO', f'Linha {numero}: quebra de linha dentro de um campo.')
            if campos == [] or campos == ['']:
                continue                        # linha vazia: ignorada, a numeracao mantem-se
            if not cabecalho_lido:
                verificar_cabecalho(campos, cabecalho)
                cabecalho_lido = True
            elif len(campos) != len(cabecalho):
                raise ErroEstrutural('NUMERO_CAMPOS',
                                     f'Linha {numero}: {len(campos)} campos, esperados {len(cabecalho)}.')
            else:
                linhas.append((numero, campos))
    except csv.Error as e:
        raise ErroEstrutural('SINTAXE_INVALIDA', f'Linha {leitor.line_num}: {e}.')

    if not cabecalho_lido:
        raise ErroEstrutural('FICHEIRO_VAZIO', 'O ficheiro nao tem cabecalho.')
    return linhas


def verificar_cabecalho(campos, cabecalho):
    if campos == cabecalho:
        return
    if len(campos) == 1 and ',' in campos[0]:
        raise ErroEstrutural('SEPARADOR_INCORRETO', 'O separador usado e a virgula; o esperado e o ponto e virgula.')
    raise ErroEstrutural('CABECALHO_INCORRETO', f'Cabecalho lido: {";".join(campos)}')
