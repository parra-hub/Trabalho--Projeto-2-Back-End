import bcrypt

from models import paginacao, validacao
from models.database import conexao, padrao_like

# Hash usado quando o ID não existe, para o login levar o mesmo tempo nos dois casos.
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
        nome = validacao.texto(nome, 100, 'O nome deve ter de 1 a 100 caracteres.')
        senha = validacao.nova_senha(senha)
        with conexao() as db:
            with db.cursor() as cursor:
                cursor.execute('INSERT INTO usuarios (nome) VALUES (%s)', (nome,))
                novo_id = cursor.lastrowid
                Usuario._gravar_senha(cursor, novo_id, senha)
            db.commit()  # Grava o usuário e a senha juntos.
        return {'id': novo_id, 'nome': nome}

    @staticmethod
    def definir_senha(usuario_id, senha):
        senha = validacao.nova_senha(senha)
        with conexao() as db:
            with db.cursor() as cursor:
                Usuario._gravar_senha(cursor, usuario_id, senha)
            db.commit()

    @staticmethod
    def autenticar(usuario_id, senha):
        """Devolve o usuário se o ID e a senha estiverem corretos, senão None."""
        usuario_id = validacao.identificador(usuario_id)
        senha = validacao.senha_login(senha)
        with conexao() as db, db.cursor(dictionary=True) as cursor:
            cursor.execute('''
                SELECT usuarios.id, usuarios.nome, credenciais.senha_hash
                FROM usuarios JOIN credenciais ON usuarios.id = credenciais.usuario_id
                WHERE usuarios.id = %s
            ''', (usuario_id,))
            usuario = cursor.fetchone()
        if not usuario:
            bcrypt.checkpw(senha.encode(), HASH_FALSO)  # Gasta o mesmo tempo de uma conferência real.
            return None
        try:
            correta = bcrypt.checkpw(senha.encode(), usuario['senha_hash'].encode())
        except ValueError:
            correta = False  # Senha cadastrada em um formato anterior.
        if not correta:
            return None
        return {'id': usuario['id'], 'nome': usuario['nome']}

    @staticmethod
    def _gravar_senha(cursor, usuario_id, senha):
        senha_hash = bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()
        cursor.execute('''
            INSERT INTO credenciais (usuario_id, senha_hash) VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE senha_hash = %s
        ''', (usuario_id, senha_hash, senha_hash))
