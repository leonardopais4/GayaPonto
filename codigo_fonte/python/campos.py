"""Regras dos campos (enunciado, «Regras dos campos a aplicar nas aplicacoes»).

Cada funcao recebe o texto ja sem espacos exteriores e devolve o valor
normalizado, ou lanca CampoInvalido com o codigo da ocorrencia.
"""
import re
from datetime import date, timedelta


class CampoInvalido(Exception):
    def __init__(self, codigo, motivo):
        super().__init__(motivo)
        self.codigo = codigo
        self.motivo = motivo


def codigo(texto, erro):
    #1-20 letras ASCII, algarismos, hifen ou sublinhado; passa a maiusculas.
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,20}', texto):
        raise CampoInvalido(erro, f'Codigo "{texto}" invalido.')
    return texto.upper()


def numero_mecanografico(texto):
    #Texto de seis algarismos.
    if not re.fullmatch(r'[0-9]{6}', texto):
        raise CampoInvalido('NUMERO_INVALIDO', f'Numero "{texto}" nao tem seis algarismos.')
    return texto


def texto_2_120(texto, erro):
    #Nome, curso e edificio: 2 a 120 caracteres.
    if not 2 <= len(texto) <= 120:
        raise CampoInvalido(erro, 'Tem de ter entre 2 e 120 caracteres.')
    return texto


def email(texto):
    #Ate 254 caracteres, sem espacos, uma so arroba, dominio ispgaya.pt; passa a minusculas.
    t = texto.lower()
    if len(t) > 254 or ' ' in t or t.count('@') != 1 or not t.endswith('@ispgaya.pt') or t.startswith('@'):
        raise CampoInvalido('EMAIL_INVALIDO', f'Email "{texto}" invalido.')
    return t


def inteiro(texto, minimo, maximo, erro):
    #Inteiro entre minimo e maximo (maximo None = sem limite superior).
    if not texto.isdigit() or int(texto) < minimo or (maximo is not None and int(texto) > maximo):
        raise CampoInvalido(erro, f'Valor "{texto}" fora do intervalo permitido.')
    return int(texto)


def data(texto):
    #YYYY-MM-DD.
    try:
        if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', texto):
            raise ValueError
        return date.fromisoformat(texto)
    except ValueError:
        raise CampoInvalido('DATA_INVALIDA', f'Data "{texto}" invalida (YYYY-MM-DD).')


def hora(texto):
    #HH:MM. Devolve minutos desde a meia-noite.
    if not re.fullmatch(r'[0-9]{2}:[0-9]{2}', texto) or int(texto[:2]) > 23 or int(texto[3:]) > 59:
        raise CampoInvalido('HORA_INVALIDA', f'Hora "{texto}" invalida (HH:MM).')
    return int(texto[:2]) * 60 + int(texto[3:])


def periodo_contem_dia(inicio, fim, dia_semana):
    #True se o periodo [inicio, fim] tem pelo menos um dia com esse dia semanal (1 = segunda).
    d = inicio
    for _ in range(7):
        if d > fim:
            return False
        if d.isoweekday() == dia_semana:
            return True
        d += timedelta(days=1)
    return False
