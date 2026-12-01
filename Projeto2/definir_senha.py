from getpass import getpass

import bcrypt

from app import app
from database import get_connection
from models.usuario import Usuario


def definir_senha():
    texto = input('ID do usuário: ').strip()
    if not texto.isascii() or not texto.isdecimal() or len(texto) > 10:
        print('Informe um ID numérico válido.')
        return
    usuario_id = int(texto)
    db = get_connection()
    with db.cursor(dictionary=True) as cursor:
        usuario = Usuario(cursor)
        if not usuario.obter(usuario_id):
            print('Usuário não encontrado.')
            return
        senha = getpass('Senha para o site: ')
        if len(senha) < 8 or len(senha.encode()) > 72:
            print('Use pelo menos 8 caracteres e no máximo 72 bytes.')
            return
        senha_hash = bcrypt.hashpw(senha.encode(), bcrypt.gensalt())
        usuario.definir_senha(usuario_id, senha_hash.decode())
        db.commit()
    print('Senha salva. Você já pode entrar no catálogo.')


if __name__ == '__main__':
    with app.app_context():
        definir_senha()
