"""Define a senha de um usuário pelo terminal.

Usa o mesmo model da aplicação web, sem precisar do Flask.
"""
from getpass import getpass

from models.usuario import Usuario
from models.validacao import DadosInvalidos


def definir_senha():
    texto = input('ID do usuário: ').strip()
    if not texto.isascii() or not texto.isdecimal() or len(texto) > 10:
        print('Informe um ID numérico válido.')
        return
    usuario_id = int(texto)
    if not Usuario.obter(usuario_id):
        print('Usuário não encontrado.')
        return
    try:
        Usuario.definir_senha(usuario_id, getpass('Senha para o site: '))
    except DadosInvalidos as erro:
        print(erro)
        return
    print('Senha salva. Você já pode entrar no catálogo.')


if __name__ == '__main__':
    definir_senha()
