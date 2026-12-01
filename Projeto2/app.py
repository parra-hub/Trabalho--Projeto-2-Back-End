import os

from flask import Flask
from mysql.connector import Error

from controllers.api import api
from database import close_connection

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.getenv('SECRET_KEY') or os.urandom(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Strict',
    MAX_CONTENT_LENGTH=32 * 1024,
)
app.register_blueprint(api)
app.teardown_appcontext(close_connection)


@app.errorhandler(Error)
def erro_banco(erro):
    app.logger.exception('Falha no MySQL')
    return {'erro': 'Não foi possível acessar o banco de dados.'}, 503


@app.errorhandler(413)
def corpo_grande(erro):
    return {'erro': 'Requisição muito grande.'}, 413


if __name__ == '__main__':
    app.run()
