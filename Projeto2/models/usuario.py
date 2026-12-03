import bcrypt

from models import paginacao, validacao
from models.database import CHAVE_DUPLICADA, ErroIntegridade, conexao, padrao_like

# Hash usado quando o nome não existe, para o login levar o mesmo tempo nos dois casos.
HASH_FALSO = bcrypt.hashpw(b'senha-que-nao-existe', bcrypt.gensalt())


class Usuario:
    @staticmethod
    def buscar(termo, pagina):
        termo, pagina = validacao.busca(termo, pagina)
        pesquisa = padrao_like(termo)
        with conexao() as db, db.cursor(dictionary=True) as cursor:
            cursor.execute("SELECT COUNT(*) AS total FROM usuarios WHERE nome LIKE %s ESCAPE '!'", (pesquisa,))
            total = cursor.fetchone()['total']
            cursor.execute(
                "SELECT id, nome FROM usuarios WHERE nome LIKE %s ESCAPE '!' ORDER BY id LIMIT %s OFFSET %s",
                (pesquisa, paginacao.POR_PAGINA, (pagina - 1) * paginacao.POR_PAGINA)
            )
            return paginacao.montar('usuarios', cursor.fetchall(), pagina, total)

    @staticmethod
    def obter(usuario_id):
        with conexao() as db, db.cursor(dictionary=True) as cursor:
            cursor.execute('SELECT id, nome FROM usuarios WHERE id = %s', (usuario_id,))
            return cursor.fetchone()

    @staticmethod
    def cadastrar(nome, senha):
        nome = validacao.nome_usuario(nome)
        senha = validacao.nova_senha(senha)
        senha_hash = bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()
        with conexao() as db:
            try:
                with db.cursor() as cursor:
                    cursor.execute('INSERT INTO usuarios (nome) VALUES (%s)', (nome,))
                    novo_id = cursor.lastrowid
                    cursor.execute(
                        'INSERT INTO credenciais (usuario_id, senha_hash) VALUES (%s, %s)',
                        (novo_id, senha_hash)
                    )
            except ErroIntegridade as erro:
                # A coluna nome é UNIQUE: o próprio MySQL recusa um nome repetido.
                if erro.errno == CHAVE_DUPLICADA:
                    raise validacao.Conflito('Esse nome de usuário já está em uso.')
                raise
            db.commit()  # Grava o usuário e a senha juntos.
        return {'id': novo_id, 'nome': nome}

    @staticmethod
    def autenticar(nome, senha):
        """Devolve o usuário se o nome e a senha estiverem corretos, senão None."""
        nome = validacao.nome_login(nome)
        senha = validacao.senha_login(senha)
        with conexao() as db, db.cursor(dictionary=True) as cursor:
            cursor.execute('''
                SELECT usuarios.id, usuarios.nome, credenciais.senha_hash
                FROM usuarios JOIN credenciais ON usuarios.id = credenciais.usuario_id
                WHERE usuarios.nome = %s
            ''', (nome,))
            usuario = cursor.fetchone()
        if not usuario:
            bcrypt.checkpw(senha.encode(), HASH_FALSO)  # Gasta o mesmo tempo de uma conferência real.
            return None
        if not bcrypt.checkpw(senha.encode(), usuario['senha_hash'].encode()):
            return None
        return {'id': usuario['id'], 'nome': usuario['nome']}
