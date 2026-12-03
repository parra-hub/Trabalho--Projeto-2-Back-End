from contextlib import contextmanager

import mysql.connector

import config

# Erro do banco, exposto pelo model para o app.py não depender do driver MySQL.
ErroBanco = mysql.connector.Error
# Erro de chave repetida, como um INSERT com um valor que já existe numa coluna UNIQUE.
ErroIntegridade = mysql.connector.IntegrityError
CHAVE_DUPLICADA = 1062  # Código do MySQL para "Duplicate entry".


@contextmanager
def conexao():
    """Abre uma conexão com o MySQL e garante que ela seja fechada no final."""
    db = mysql.connector.connect(**config.MYSQL)
    try:
        yield db
    finally:
        db.close()  # Sem commit, o que não foi confirmado é desfeito.


def padrao_like(termo):
    """Monta o padrão do LIKE tratando % e _ como texto comum, e não como curingas.

    A consulta usa ESCAPE '!', então o ! marca o caractere seguinte como literal.
    """
    for caractere in ('!', '%', '_'):
        termo = termo.replace(caractere, '!' + caractere)
    return '%' + termo + '%'
