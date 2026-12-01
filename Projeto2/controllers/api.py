import os

import bcrypt

from flask import Blueprint, current_app, render_template, request, session

from database import get_connection
from models.usuario import Usuario
from models.video import Video

api = Blueprint('api', __name__)


def arquivos_disponiveis():
    pasta = os.path.join(current_app.static_folder, 'videos')
    arquivos = []
    for nome in os.listdir(pasta):
        if nome.endswith('.mp4') and os.path.isfile(os.path.join(pasta, nome)):
            arquivos.append(nome)
    return sorted(arquivos)


@api.get('/')
def inicio():
    return render_template('index.html', arquivos=arquivos_disponiveis())


@api.get('/usuarios/<int:usuario_id>')
def perfil(usuario_id):
    with get_connection().cursor(dictionary=True) as cursor:
        usuario = Usuario(cursor).obter(usuario_id)
    if not usuario:
        return 'Usuário não encontrado.', 404
    return render_template('perfil.html', usuario=usuario)


@api.post('/api/sessao')
def entrar():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return {'erro': 'Envie um objeto JSON.'}, 400
    identificador = dados.get('usuario_id')
    senha = dados.get('senha')
    if type(identificador) is not int or not 1 <= identificador <= 2147483647:
        return {'erro': 'Informe um ID de usuário válido.'}, 400
    if not isinstance(senha, str) or not 1 <= len(senha.encode()) <= 72:
        return {'erro': 'Informe a senha (até 72 bytes).'}, 400
    with get_connection().cursor(dictionary=True) as cursor:
        usuario = Usuario(cursor).obter_para_login(identificador)
    if not usuario:
        return {'erro': 'ID ou senha incorretos.'}, 401
    try:
        correta = bcrypt.checkpw(senha.encode(), usuario['senha_hash'].encode())
    except ValueError:
        correta = False  # Senha cadastrada em um formato anterior.
    if not correta:
        return {'erro': 'ID ou senha incorretos.'}, 401

    session.clear()
    session['usuario_id'] = usuario['id']
    session['nome'] = usuario['nome']
    return {'usuario': {'id': usuario['id'], 'nome': usuario['nome']}}, 201


@api.delete('/api/sessao')
def sair():
    session.clear()
    return '', 204


@api.post('/api/videos')
def inserir_video():
    if 'usuario_id' not in session:
        return {'erro': 'Faça login para cadastrar um vídeo.'}, 401
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return {'erro': 'Envie um objeto JSON.'}, 400
    titulo = dados.get('titulo')
    descricao = dados.get('descricao')
    arquivo = dados.get('arquivo')
    if not isinstance(titulo, str) or not 1 <= len(titulo.strip()) <= 150:
        return {'erro': 'O título deve ter de 1 a 150 caracteres.'}, 400
    if not isinstance(descricao, str) or not 1 <= len(descricao.strip()) <= 1000:
        return {'erro': 'A descrição deve ter de 1 a 1000 caracteres.'}, 400
    if arquivo not in arquivos_disponiveis():
        return {'erro': 'Selecione um dos arquivos MP4 disponíveis.'}, 400
    db = get_connection()
    with db.cursor() as cursor:
        novo_id = Video(cursor).inserir(titulo.strip(), descricao.strip(), arquivo, session['usuario_id'])
        db.commit()
    return {'id': novo_id, 'mensagem': 'Vídeo cadastrado.'}, 201


def consultar_lista(modelo, chave, termo, pagina):
    termo = request.args.get('busca', termo).strip()
    pagina = request.args.get('pagina', str(pagina))
    if not pagina.isascii() or not pagina.isdecimal() or len(pagina) > 9 or int(pagina) < 1:
        return {'erro': 'Informe uma página inteira positiva de até 9 dígitos.'}, 400
    if len(termo) > 150:
        return {'erro': 'Use até 150 caracteres na busca.'}, 400
    with get_connection().cursor(dictionary=True) as cursor:
        resultados = modelo(cursor).buscar(termo, int(pagina))
    return {'pagina': int(pagina), chave: resultados}


@api.get('/api/videos')
@api.get('/api/videos/pagina/<int:pagina>')
@api.get('/api/videos/busca/<string:termo>')
@api.get('/api/videos/busca/<string:termo>/pagina/<int:pagina>')
def buscar_videos(termo='', pagina=1):
    return consultar_lista(Video, 'videos', termo, pagina)


@api.get('/api/usuarios')
@api.get('/api/usuarios/pagina/<int:pagina>')
@api.get('/api/usuarios/busca/<string:termo>')
@api.get('/api/usuarios/busca/<string:termo>/pagina/<int:pagina>')
def buscar_usuarios(termo='', pagina=1):
    return consultar_lista(Usuario, 'usuarios', termo, pagina)


@api.get('/api/usuarios/<int:usuario_id>/videos')
def videos_usuario(usuario_id):
    with get_connection().cursor(dictionary=True) as cursor:
        usuario = Usuario(cursor).obter(usuario_id)
        if usuario is None:
            return {'erro': 'Usuário não encontrado.'}, 404
        videos = Video(cursor).por_usuario(usuario_id)
    return {'usuario': usuario, 'videos': videos}
