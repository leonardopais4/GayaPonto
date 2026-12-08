"""Classificacao das linhas de um CSV (Etapa 2, pontos 3 a 5).

Cada linha passa por estas verificacoes, por esta ordem:
  1. campos e referencias, pela ordem do cabecalho  -> INVALIDO (primeira falha)
  2. chave ja vista numa linha valida do ficheiro    -> DUPLICADO_FICHEIRO
  3. chave ja existente na base                      -> DUPLICADO_BD
  4. conflitos de horario (so em horarios)           -> INVALIDO
  5. tudo certo                                      -> CANDIDATO
"""
import campos as c
from campos import CampoInvalido

CABECALHOS = {
    'docentes': ['numero_mecanografico', 'nome', 'email', 'ativo'],
    'disciplinas': ['codigo_disciplina', 'nome', 'ano', 'semestre'],
    'turmas': ['codigo_turma', 'curso', 'ano'],
    'salas': ['codigo_sala', 'edificio', 'capacidade'],
    'atribuicoes': ['numero_mecanografico', 'codigo_disciplina', 'codigo_turma'],
    'horarios': ['codigo_horario', 'numero_mecanografico', 'codigo_disciplina', 'codigo_turma',
                 'codigo_sala', 'dia_semana', 'hora_inicio', 'hora_fim', 'data_inicio', 'data_fim'],
    'aulas': ['codigo_aula', 'codigo_horario', 'data_aula', 'estado'],
}
ORDEM = ['docentes', 'disciplinas', 'turmas', 'salas', 'atribuicoes', 'horarios', 'aulas']


class Estado:
    #Dados ja existentes na base, guardados em memoria para as verificacoes.
    def __init__(self):
        self.docentes = set()       # numeros mecanograficos
        self.emails = set()
        self.disciplinas = {}       # codigo -> ano
        self.turmas = {}            # codigo -> ano
        self.salas = set()
        self.atribuicoes = {}       # (disciplina, turma) -> numero do docente
        self.horarios = {}          # codigo -> registo do horario (dicionario)
        self.aulas = set()          # codigos
        self.aulas_horario_data = set()  # (codigo_horario, data)

    def acrescentar(self, tipo, r):
        if tipo == 'docentes':
            self.docentes.add(r['numero_mecanografico'])
            self.emails.add(r['email'])
        elif tipo == 'disciplinas':
            self.disciplinas[r['codigo_disciplina']] = r['ano']
        elif tipo == 'turmas':
            self.turmas[r['codigo_turma']] = r['ano']
        elif tipo == 'salas':
            self.salas.add(r['codigo_sala'])
        elif tipo == 'atribuicoes':
            self.atribuicoes[(r['codigo_disciplina'], r['codigo_turma'])] = r['numero_mecanografico']
        elif tipo == 'horarios':
            self.horarios[r['codigo_horario']] = r
        elif tipo == 'aulas':
            self.aulas.add(r['codigo_aula'])
            self.aulas_horario_data.add((r['codigo_horario'], r['data_aula']))


class Ocorrencia:
    def __init__(self, linha, identificador, dados, estado, codigo, motivo='', registo=None):
        self.linha = linha
        self.identificador = identificador
        self.dados = dados          # valores da linha, como aparecem no ficheiro
        self.estado = estado        # CANDIDATO, INSERIDO, INVALIDO, DUPLICADO_FICHEIRO, DUPLICADO_BD
        self.codigo = codigo
        self.motivo = motivo
        self.registo = registo      # valores normalizados (so nos candidatos)


def classificar(tipo, linhas, estado):
    #Classifica as linhas sem alterar a base. Devolve a lista de ocorrencias.
    vistas = set()                  # chaves reservadas neste ficheiro
    aceites = []                    # candidatos anteriores (para os conflitos de horario)
    resultado = []
    for numero, valores in linhas:
        b = dict(zip(CABECALHOS[tipo], [v.strip() for v in valores]))
        ident = b[CABECALHOS[tipo][0]] if tipo != 'atribuicoes' else f"{b['codigo_disciplina']}/{b['codigo_turma']}"
        dados = ';'.join(valores)
        try:
            r = VALIDAR[tipo](b, estado)
        except CampoInvalido as e:
            resultado.append(Ocorrencia(numero, ident, dados, 'INVALIDO', e.codigo, e.motivo))
            continue

        chaves = chaves_do_registo(tipo, r)
        if vistas & chaves:
            resultado.append(Ocorrencia(numero, ident, dados, 'DUPLICADO_FICHEIRO', 'CHAVE_REPETIDA',
                                        'Chave repetida numa linha anterior do ficheiro.'))
            continue
        vistas |= chaves            # a primeira chave valida fica reservada
        if existe_na_base(tipo, r, estado):
            resultado.append(Ocorrencia(numero, ident, dados, 'DUPLICADO_BD', 'CHAVE_EXISTENTE', 'A chave ja existe na base.'))
            continue
        if tipo == 'horarios':
            conflito = conflito_horario(r, list(estado.horarios.values()) + aceites, estado)
            if conflito:
                resultado.append(Ocorrencia(numero, ident, dados, 'INVALIDO', conflito[0], conflito[1]))
                continue
            aceites.append(r)
        resultado.append(Ocorrencia(numero, ident, dados, 'CANDIDATO', 'OK', 'Pode ser inserida.', r))
    return resultado


# ---------- 1. campos e referencias ----------

def ref_docente(texto, e):
    n = c.numero_mecanografico(texto)
    if n not in e.docentes:
        raise CampoInvalido('DOCENTE_INEXISTENTE', f'Docente {n} nao existe.')
    return n


def ref(texto, existentes, erro_codigo, erro_inexistente):
    v = c.codigo(texto, erro_codigo)
    if v not in existentes:
        raise CampoInvalido(erro_inexistente, f'{v} nao existe.')
    return v


def validar_docente(b, e):
    return {'numero_mecanografico': c.numero_mecanografico(b['numero_mecanografico']),
            'nome': c.texto_2_120(b['nome'], 'NOME_INVALIDO'),
            'email': c.email(b['email']),
            'ativo': c.inteiro(b['ativo'], 0, 1, 'ATIVO_INVALIDO')}


def validar_disciplina(b, e):
    return {'codigo_disciplina': c.codigo(b['codigo_disciplina'], 'CODIGO_INVALIDO'),
            'nome': c.texto_2_120(b['nome'], 'NOME_INVALIDO'),
            'ano': c.inteiro(b['ano'], 1, 3, 'ANO_INVALIDO'),
            'semestre': c.inteiro(b['semestre'], 1, 2, 'SEMESTRE_INVALIDO')}


def validar_turma(b, e):
    return {'codigo_turma': c.codigo(b['codigo_turma'], 'CODIGO_INVALIDO'),
            'curso': c.texto_2_120(b['curso'], 'CURSO_INVALIDO'),
            'ano': c.inteiro(b['ano'], 1, 3, 'ANO_INVALIDO')}


def validar_sala(b, e):
    return {'codigo_sala': c.codigo(b['codigo_sala'], 'CODIGO_INVALIDO'),
            'edificio': c.texto_2_120(b['edificio'], 'EDIFICIO_INVALIDO'),
            'capacidade': c.inteiro(b['capacidade'], 1, None, 'CAPACIDADE_INVALIDA')}


def validar_atribuicao(b, e):
    r = {'numero_mecanografico': ref_docente(b['numero_mecanografico'], e),
         'codigo_disciplina': ref(b['codigo_disciplina'], e.disciplinas, 'DISCIPLINA_INVALIDA', 'DISCIPLINA_INEXISTENTE'),
         'codigo_turma': ref(b['codigo_turma'], e.turmas, 'TURMA_INVALIDA', 'TURMA_INEXISTENTE')}
    if e.disciplinas[r['codigo_disciplina']] != e.turmas[r['codigo_turma']]:
        raise CampoInvalido('ANO_INCOMPATIVEL', 'Os anos da turma e da disciplina nao coincidem.')
    return r


def validar_horario(b, e):
    r = {'codigo_horario': c.codigo(b['codigo_horario'], 'CODIGO_INVALIDO'),
         'numero_mecanografico': ref_docente(b['numero_mecanografico'], e),
         'codigo_disciplina': ref(b['codigo_disciplina'], e.disciplinas, 'DISCIPLINA_INVALIDA', 'DISCIPLINA_INEXISTENTE'),
         'codigo_turma': ref(b['codigo_turma'], e.turmas, 'TURMA_INVALIDA', 'TURMA_INEXISTENTE'),
         'codigo_sala': ref(b['codigo_sala'], e.salas, 'SALA_INVALIDA', 'SALA_INEXISTENTE'),
         'dia_semana': c.inteiro(b['dia_semana'], 1, 7, 'DIA_INVALIDO'),
         'hora_inicio': c.hora(b['hora_inicio']),
         'hora_fim': c.hora(b['hora_fim']),
         'data_inicio': c.data(b['data_inicio']),
         'data_fim': c.data(b['data_fim'])}
    if r['hora_inicio'] >= r['hora_fim']:
        raise CampoInvalido('INTERVALO_INVALIDO', 'A hora de inicio tem de ser anterior a de fim.')
    if not c.periodo_contem_dia(r['data_inicio'], r['data_fim'], r['dia_semana']):
        raise CampoInvalido('PERIODO_INVALIDO', 'O periodo nao contem nenhum dia do dia semanal indicado.')
    if e.atribuicoes.get((r['codigo_disciplina'], r['codigo_turma'])) != r['numero_mecanografico']:
        raise CampoInvalido('ATRIBUICAO_INEXISTENTE', 'O docente nao tem esta disciplina nesta turma.')
    return r


def validar_aula(b, e):
    r = {'codigo_aula': c.codigo(b['codigo_aula'], 'CODIGO_INVALIDO'),
         'codigo_horario': ref(b['codigo_horario'], e.horarios, 'HORARIO_INVALIDO', 'HORARIO_INEXISTENTE'),
         'data_aula': c.data(b['data_aula']),
         'estado': b['estado'].upper()}
    h = e.horarios[r['codigo_horario']]
    if r['data_aula'].isoweekday() != h['dia_semana'] or not h['data_inicio'] <= r['data_aula'] <= h['data_fim']:
        raise CampoInvalido('DATA_FORA_HORARIO', 'A data nao e do dia semanal ou do periodo do horario.')
    if r['estado'] not in ('PREVISTA', 'CANCELADA'):
        raise CampoInvalido('ESTADO_INVALIDO', 'O estado tem de ser PREVISTA ou CANCELADA.')
    return r


VALIDAR = {'docentes': validar_docente, 'disciplinas': validar_disciplina, 'turmas': validar_turma,
           'salas': validar_sala, 'atribuicoes': validar_atribuicao, 'horarios': validar_horario,
           'aulas': validar_aula}


# ---------- 2 e 3. chaves ----------

def chaves_do_registo(tipo, r):
    if tipo == 'docentes':
        return {('numero', r['numero_mecanografico']), ('email', r['email'])}
    if tipo == 'atribuicoes':
        return {(r['codigo_disciplina'], r['codigo_turma'])}
    if tipo == 'aulas':
        return {('codigo', r['codigo_aula']), ('horario_data', r['codigo_horario'], r['data_aula'])}
    return {r[CABECALHOS[tipo][0]]}


def existe_na_base(tipo, r, e):
    if tipo == 'docentes':
        return r['numero_mecanografico'] in e.docentes or r['email'] in e.emails
    if tipo == 'disciplinas':
        return r['codigo_disciplina'] in e.disciplinas
    if tipo == 'turmas':
        return r['codigo_turma'] in e.turmas
    if tipo == 'salas':
        return r['codigo_sala'] in e.salas
    if tipo == 'atribuicoes':
        return (r['codigo_disciplina'], r['codigo_turma']) in e.atribuicoes
    if tipo == 'horarios':
        return r['codigo_horario'] in e.horarios
    return r['codigo_aula'] in e.aulas or (r['codigo_horario'], r['data_aula']) in e.aulas_horario_data


# ---------- 4. conflitos de horario ----------

def conflito_horario(novo, existentes, e):
    #Mesmo dia, horas sobrepostas e uma data comum nao podem ocupar o mesmo docente, turma ou sala. Prioridade: docente, turma, sala.
    #Intervalos consecutivos (um acaba quando o outro comeca) nao colidem.
    melhor = None
    for h in existentes:
        if not colidem(novo, h):
            continue
        for prioridade, campo, codigo in ((1, 'numero_mecanografico', 'CONFLITO_DOCENTE'),
                                          (2, 'codigo_turma', 'CONFLITO_TURMA'),
                                          (3, 'codigo_sala', 'CONFLITO_SALA')):
            if novo[campo] == h[campo]:
                if melhor is None or prioridade < melhor[0]:
                    melhor = (prioridade, codigo, f"Sobrepoe-se ao horario {h['codigo_horario']}.")
                break
    return melhor[1:] if melhor else None


def colidem(a, b):
    if a['dia_semana'] != b['dia_semana']:
        return False
    if not (a['hora_inicio'] < b['hora_fim'] and b['hora_inicio'] < a['hora_fim']):
        return False
    inicio = max(a['data_inicio'], b['data_inicio'])
    fim = min(a['data_fim'], b['data_fim'])
    return c.periodo_contem_dia(inicio, fim, a['dia_semana'])


def totais(ocorrencias):
    t = {'CANDIDATO': 0, 'INSERIDO': 0, 'INVALIDO': 0, 'DUPLICADO_FICHEIRO': 0, 'DUPLICADO_BD': 0}
    for o in ocorrencias:
        t[o.estado] += 1
    return t
