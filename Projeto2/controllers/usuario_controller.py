from flask import Blueprint, request

from controllers.limitador import limitar
from controllers.requisicao import ler_json
from models.usuario import Usuario
from models.video import Video

usuarios = Blueprint('usuarios', __name__, url_prefix='/api/usuarios')


@usuarios.get('')
def listar_usuarios():
    """Lista usuários. Filtros opcionais: ?busca=Ana&pagina=1"""
    return Usuario.buscar(request.args.get('busca', ''), request.args.get('pagina', '1'))


@usuarios.post('')
@limitar(5, 600)  # Até 5 contas novas a cada 10 minutos por IP.
def criar_usuario():
    dados = ler_json()
    usuario = Usuario.cadastrar(dados.get('nome'), dados.get('senha'))
    return usuario, 201, {'Location': f'/api/usuarios/{usuario["id"]}'}


@usuarios.get('/<int:usuario_id>')
def obter_usuario(usuario_id):
    usuario = Usuario.obter(usuario_id)
    if usuario is None:
        return {'erro': 'Usuário não encontrado.'}, 404
    return usuario


@usuarios.get('/<int:usuario_id>/videos')
def listar_videos_do_usuario(usuario_id):
    if Usuario.obter(usuario_id) is None:
        return {'erro': 'Usuário não encontrado.'}, 404
    return Video.por_usuario(usuario_id)
