import string

# Caracteres aceitos no nome de usuário: letras sem acento, números, ponto, hífen e sublinhado.
CARACTERES_NOME = set(string.ascii_letters + string.digits + '._-')
MENSAGEM_NOME = ('O nome de usuário deve ter de 3 a 30 caracteres: '
                 'letras sem acento, números, ponto, hífen ou sublinhado.')


class DadosInvalidos(Exception):
    """Erro de validação. O app.py transforma esse erro em resposta 400."""


class Conflito(Exception):
    """Dado que já existe no banco, como um nome de usuário repetido. O app.py responde 409."""


def texto(valor, maximo, mensagem):
    if not isinstance(valor, str) or not 1 <= len(valor.strip()) <= maximo:
        raise DadosInvalidos(mensagem)
    if any(ord(c) < 32 and c not in '\n\r\t' for c in valor):
        raise DadosInvalidos('O texto tem caracteres de controle inválidos.')
    return valor.strip()


def nome_usuario(nome):
    """Regra do nome de usuário no cadastro."""
    if not isinstance(nome, str):
        raise DadosInvalidos(MENSAGEM_NOME)
    nome = nome.strip()
    if not 3 <= len(nome) <= 30 or not set(nome) <= CARACTERES_NOME:
        raise DadosInvalidos(MENSAGEM_NOME)
    return nome


def nome_login(nome):
    """No login só confere se o nome foi informado. Nome errado vira 401 em Usuario.autenticar."""
    if not isinstance(nome, str) or not 1 <= len(nome.strip()) <= 30:
        raise DadosInvalidos('Informe o nome de usuário.')
    return nome.strip()


def nova_senha(senha):
    if not isinstance(senha, str) or len(senha) < 8 or len(senha.encode()) > 72:
        raise DadosInvalidos('A senha deve ter pelo menos 8 caracteres e no máximo 72 bytes.')
    return senha


def senha_login(senha):
    if not isinstance(senha, str) or not 1 <= len(senha.encode()) <= 72:
        raise DadosInvalidos('Informe a senha (até 72 bytes).')
    return senha


def busca(termo, pagina):
    termo = str(termo).strip()
    pagina = str(pagina)
    if len(termo) > 150:
        raise DadosInvalidos('Use até 150 caracteres na busca.')
    if not pagina.isascii() or not pagina.isdecimal() or len(pagina) > 9 or int(pagina) < 1:
        raise DadosInvalidos('Informe uma página inteira positiva de até 9 dígitos.')
    return termo, int(pagina)
