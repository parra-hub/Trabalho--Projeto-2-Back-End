from flask import Blueprint

from controllers.limitador import limitar
from controllers.requisicao import (
    encerrar_sessao, iniciar_sessao, ler_json, nao_autorizado, usuario_logado,
)
from models.usuario import Usuario

sessao = Blueprint('sessao', __name__, url_prefix='/api/sessao')


@sessao.after_request
def sem_cache(resposta):
    # Dados de login não podem ficar guardados em cache.
    resposta.headers['Cache-Control'] = 'no-store'
    return resposta


@sessao.get('')
def obter_sessao():
    usuario = usuario_logado()
    if not usuario:
        return nao_autorizado('Nenhum usuário conectado.')
    return {'usuario': usuario}


@sessao.post('')
@limitar(5, 60)  # Até 5 tentativas de login por minuto por IP (contra força bruta).
def criar_sessao():
    dados = ler_json()
    usuario = Usuario.autenticar(dados.get('nome'), dados.get('senha'))
    if not usuario:
        return nao_autorizado('Nome de usuário ou senha incorretos.')
    iniciar_sessao(usuario)
    return {'usuario': usuario}, 201, {'Location': '/api/sessao'}


@sessao.delete('')
def encerrar():
    encerrar_sessao()
    return '', 204
