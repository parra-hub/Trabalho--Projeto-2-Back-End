class DadosInvalidos(Exception):
    """Erro de validação. O app.py transforma esse erro em resposta 400."""


def texto(valor, maximo, mensagem):
    if not isinstance(valor, str) or not 1 <= len(valor.strip()) <= maximo:
        raise DadosInvalidos(mensagem)
    if any(ord(c) < 32 and c not in '\n\r\t' for c in valor):
        raise DadosInvalidos('O texto tem caracteres de controle inválidos.')
    return valor.strip()


def nova_senha(senha):
    if not isinstance(senha, str) or len(senha) < 8 or len(senha.encode()) > 72:
        raise DadosInvalidos('A senha deve ter pelo menos 8 caracteres e no máximo 72 bytes.')
    return senha


def senha_login(senha):
    if not isinstance(senha, str) or not 1 <= len(senha.encode()) <= 72:
        raise DadosInvalidos('Informe a senha (até 72 bytes).')
    return senha


def identificador(valor):
    if type(valor) is not int or not 1 <= valor <= 2147483647:
        raise DadosInvalidos('Informe um ID de usuário válido.')
    return valor


def busca(termo, pagina):
    termo = str(termo).strip()
    pagina = str(pagina)
    if len(termo) > 150:
        raise DadosInvalidos('Use até 150 caracteres na busca.')
    if not pagina.isascii() or not pagina.isdecimal() or len(pagina) > 9 or int(pagina) < 1:
        raise DadosInvalidos('Informe uma página inteira positiva de até 9 dígitos.')
    return termo, int(pagina)
