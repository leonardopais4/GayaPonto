#Acesso ao SQL Server: so SELECT/WHERE/JOIN para ler e INSERT para gravar, sempre com parametros (?). A ligacao e lida de config.ini (fora do Git).
import configparser
import os

import pyodbc

from validador import Estado


def ligar():
    cfg = configparser.ConfigParser()
    cfg.read(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config.ini'), encoding='utf-8')
    s = cfg['sqlserver']
    return pyodbc.connect(
        f"DRIVER={{{s['driver']}}};SERVER={s['servidor']};DATABASE={s['base_dados']};"
        f"UID={s['utilizador']};PWD={s['palavra_passe']};Encrypt=yes;TrustServerCertificate=yes;",
        autocommit=False)


def minutos(t):
    #TIME do SQL Server -> minutos desde a meia-noite (como em campos.hora).
    return t.hour * 60 + t.minute


def carregar_estado(cur):
    #Le da base os dados de que a validacao precisa.
    e = Estado()
    for numero, email in cur.execute('SELECT numero_mecanografico, email FROM dbo.docente'):
        e.docentes.add(numero)
        e.emails.add(email)
    for codigo, ano in cur.execute('SELECT codigo_disciplina, ano FROM dbo.disciplina'):
        e.disciplinas[codigo] = ano
    for codigo, ano in cur.execute('SELECT codigo_turma, ano FROM dbo.turma'):
        e.turmas[codigo] = ano
    for (codigo,) in cur.execute('SELECT codigo_sala FROM dbo.sala'):
        e.salas.add(codigo)
    for numero, disciplina, turma in cur.execute(
            'SELECT d.numero_mecanografico, x.codigo_disciplina, t.codigo_turma FROM dbo.atribuicao a '
            'JOIN dbo.docente d ON d.id_docente = a.id_docente '
            'JOIN dbo.disciplina x ON x.id_disciplina = a.id_disciplina '
            'JOIN dbo.turma t ON t.id_turma = a.id_turma'):
        e.atribuicoes[(disciplina, turma)] = numero
    for h in cur.execute(
            'SELECT h.codigo_horario, d.numero_mecanografico, t.codigo_turma, s.codigo_sala, h.dia_semana, '
            'h.hora_inicio, h.hora_fim, h.data_inicio, h.data_fim FROM dbo.horario h '
            'JOIN dbo.atribuicao a ON a.id_atribuicao = h.id_atribuicao '
            'JOIN dbo.docente d ON d.id_docente = a.id_docente '
            'JOIN dbo.turma t ON t.id_turma = a.id_turma '
            'JOIN dbo.sala s ON s.id_sala = h.id_sala').fetchall():
        e.horarios[h[0]] = {'codigo_horario': h[0], 'numero_mecanografico': h[1], 'codigo_turma': h[2],
                            'codigo_sala': h[3], 'dia_semana': h[4], 'hora_inicio': minutos(h[5]),
                            'hora_fim': minutos(h[6]), 'data_inicio': h[7], 'data_fim': h[8]}
    for codigo, horario, data in cur.execute(
            'SELECT a.codigo_aula, h.codigo_horario, a.data_aula FROM dbo.aula a '
            'JOIN dbo.horario h ON h.id_horario = a.id_horario'):
        e.aulas.add(codigo)
        e.aulas_horario_data.add((horario, data))
    return e


def hhmm(m):
    return f'{m // 60:02d}:{m % 60:02d}'


def inserir(cur, tipo, r):
    #Insere um registo. Os ids internos obtem-se com SELECT/WHERE/JOIN no proprio INSERT.
    if tipo == 'docentes':
        cur.execute('INSERT INTO dbo.docente (numero_mecanografico, nome, email, ativo, criado_utc) '
                    'VALUES (?, ?, ?, ?, SYSUTCDATETIME())',
                    r['numero_mecanografico'], r['nome'], r['email'], r['ativo'])
    elif tipo == 'disciplinas':
        cur.execute('INSERT INTO dbo.disciplina (codigo_disciplina, nome, ano, semestre) VALUES (?, ?, ?, ?)',
                    r['codigo_disciplina'], r['nome'], r['ano'], r['semestre'])
    elif tipo == 'turmas':
        cur.execute('INSERT INTO dbo.turma (codigo_turma, curso, ano) VALUES (?, ?, ?)',
                    r['codigo_turma'], r['curso'], r['ano'])
    elif tipo == 'salas':
        cur.execute('INSERT INTO dbo.sala (codigo_sala, edificio, capacidade) VALUES (?, ?, ?)',
                    r['codigo_sala'], r['edificio'], r['capacidade'])
    elif tipo == 'atribuicoes':
        cur.execute('INSERT INTO dbo.atribuicao (id_docente, id_disciplina, id_turma) '
                    'SELECT d.id_docente, x.id_disciplina, t.id_turma '
                    'FROM dbo.docente d, dbo.disciplina x, dbo.turma t '
                    'WHERE d.numero_mecanografico = ? AND x.codigo_disciplina = ? AND t.codigo_turma = ?',
                    r['numero_mecanografico'], r['codigo_disciplina'], r['codigo_turma'])
    elif tipo == 'horarios':
        cur.execute('INSERT INTO dbo.horario (codigo_horario, id_atribuicao, id_sala, dia_semana, '
                    'hora_inicio, hora_fim, data_inicio, data_fim) '
                    'SELECT ?, a.id_atribuicao, s.id_sala, ?, ?, ?, ?, ? '
                    'FROM dbo.atribuicao a '
                    'JOIN dbo.disciplina x ON x.id_disciplina = a.id_disciplina '
                    'JOIN dbo.turma t ON t.id_turma = a.id_turma, dbo.sala s '
                    'WHERE x.codigo_disciplina = ? AND t.codigo_turma = ? AND s.codigo_sala = ?',
                    r['codigo_horario'], r['dia_semana'], hhmm(r['hora_inicio']), hhmm(r['hora_fim']),
                    r['data_inicio'], r['data_fim'], r['codigo_disciplina'], r['codigo_turma'], r['codigo_sala'])
    elif tipo == 'aulas':
        cur.execute('INSERT INTO dbo.aula (codigo_aula, id_horario, data_aula, estado) '
                    'SELECT ?, h.id_horario, ?, ? FROM dbo.horario h WHERE h.codigo_horario = ?',
                    r['codigo_aula'], r['data_aula'], r['estado'], r['codigo_horario'])
