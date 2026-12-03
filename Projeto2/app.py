import os

from flask import Flask, render_template, request
from werkzeug.exceptions import HTTPException

from controllers import limitador
from controllers.pagina_controller import paginas
from controllers.sessao_controller import sessao
from controllers.usuario_controller import usuarios
from controllers.video_controller import videos
from models.database import ErroBanco
from models.validacao import Conflito, DadosInvalidos

# As views (HTML, CSS e JavaScript) ficam na pasta views.
app = Flask(__name__, template_folder='views/templates', static_folder='views/static')
app.config.update(
    SECRET_KEY=os.getenv('SECRET_KEY') or os.urandom(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Strict',
    # Com HTTPS, defina COOKIE_SEGURO=1 para o cookie só trafegar criptografado.
    SESSION_COOKIE_SECURE=os.getenv('COOKIE_SEGURO') == '1',
    MAX_CONTENT_LENGTH=32 * 1024,
)
app.url_map.strict_slashes = False  # /api/videos e /api/videos/ são a mesma rota.

# Cada controller cuida das rotas de um recurso.
app.register_blueprint(paginas)
app.register_blueprint(usuarios)
app.register_blueprint(sessao)
app.register_blueprint(videos)

MENSAGENS = {
    404: 'Recurso não encontrado.',
    405: 'Método não permitido nesta rota.',
    413: 'Requisição muito grande.',
    415: 'Envie os dados em JSON (Content-Type: application/json).',
    429: 'Muitas requisições. Aguarde alguns segundos e tente de novo.',
    500: 'Erro interno no servidor.',
}


# Cabeçalhos de segurança enviados em todas as respostas.
CABECALHOS_SEGURANCA = {
    # Só carrega scripts, estilos, vídeos e conexões do próprio site (bloqueia XSS).
    'Content-Security-Policy': (
        "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; "
        "media-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; "
        "form-action 'self'; frame-ancestors 'none'"
    ),
    'X-Content-Type-Options': 'nosniff',  # O navegador não "adivinha" o tipo do arquivo.
    'X-Frame-Options': 'DENY',  # O site não pode ser aberto dentro de outro (clickjacking).
    'Referrer-Policy': 'same-origin',
}


@app.before_request
def limite_geral():
    # Toda a API: até 60 requisições por minuto por IP.
    if request.path.startswith('/api/'):
        limitador.verificar(f'api:{request.remote_addr}', 60, 60)


@app.after_request
def cabecalhos_seguranca(resposta):
    resposta.headers.update(CABECALHOS_SEGURANCA)
    return resposta


def responder_erro(mensagem, status, cabecalhos=None):
    """Na API o erro vai em JSON. Nas páginas, vai na view erro.html."""
    if request.path.startswith('/api/'):
        return {'erro': mensagem}, status, cabecalhos or {}
    return render_template('erro.html', mensagem=mensagem), status, cabecalhos or {}


@app.errorhandler(DadosInvalidos)
def dados_invalidos(erro):
    return responder_erro(str(erro), 400)


@app.errorhandler(Conflito)
def conflito(erro):
    return responder_erro(str(erro), 409)


@app.errorhandler(ErroBanco)
def erro_banco(erro):
    app.logger.exception('Falha no MySQL')
    return responder_erro('Não foi possível acessar o banco de dados.', 503)


@app.errorhandler(HTTPException)
def erro_http(erro):
    # Mantém o Allow do 405 (métodos aceitos) e o Retry-After do 429 (segundos de espera).
    cabecalhos = {nome: valor for nome, valor in erro.get_headers() if nome in ('Allow', 'Retry-After')}
    mensagem = MENSAGENS.get(erro.code, erro.description)
    return responder_erro(mensagem, erro.code, cabecalhos)


if __name__ == '__main__':
    app.run()
