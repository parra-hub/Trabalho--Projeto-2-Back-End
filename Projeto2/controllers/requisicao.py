"""Funções que os controllers usam para lidar com a requisição e a sessão."""
from flask import abort, request, session

from models.validacao import DadosInvalidos


def ler_json():
    """Lê o corpo da requisição e confere se é um objeto JSON."""
    if not request.is_json:
        abort(415)  # O corpo precisa ter Content-Type: application/json.
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        raise DadosInvalidos('Envie um objeto JSON.')
    return dados


def nao_autorizado(mensagem):
    """Resposta 401. O HTTP exige o cabeçalho WWW-Authenticate nesse status."""
    return {'erro': mensagem}, 401, {'WWW-Authenticate': 'Session realm="catalogo"'}


def usuario_logado():
    """Devolve o usuário da sessão ou None se ninguém entrou."""
    if 'usuario_id' not in session:
        return None
    return {'id': session['usuario_id'], 'nome': session['nome']}


def iniciar_sessao(usuario):
    session.clear()
    session['usuario_id'] = usuario['id']
    session['nome'] = usuario['nome']


def encerrar_sessao():
    session.clear()
