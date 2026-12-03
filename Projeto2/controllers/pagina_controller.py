from flask import Blueprint, render_template

from controllers.requisicao import usuario_logado
from models.usuario import Usuario
from models.video import Video

paginas = Blueprint('paginas', __name__)


@paginas.get('/')
def inicio():
    return render_template(
        'index.html',
        usuario_logado=usuario_logado(),
        arquivos=Video.arquivos_disponiveis(),
    )


@paginas.get('/usuarios/<int:usuario_id>')
def perfil(usuario_id):
    usuario = Usuario.obter(usuario_id)
    if not usuario:
        return render_template('erro.html', mensagem='Usuário não encontrado.'), 404
    return render_template('perfil.html', usuario=usuario)
