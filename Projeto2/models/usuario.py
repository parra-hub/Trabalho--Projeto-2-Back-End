class Usuario:
    def __init__(self, cursor):
        self.cursor = cursor

    def buscar(self, termo, pagina=1):
        inicio = (pagina - 1) * 5
        self.cursor.execute(
            'SELECT id, nome FROM usuarios WHERE nome LIKE %s ORDER BY id LIMIT 5 OFFSET %s',
            ('%' + termo + '%', inicio)
        )
        return self.cursor.fetchall()

    def obter(self, usuario_id):
        self.cursor.execute(
            'SELECT id, nome FROM usuarios WHERE id = %s',
            (usuario_id,)
        )
        return self.cursor.fetchone()

    def obter_para_login(self, usuario_id):
        self.cursor.execute("""
            SELECT usuarios.id, usuarios.nome, credenciais.senha_hash
            FROM usuarios JOIN credenciais ON usuarios.id = credenciais.usuario_id
            WHERE usuarios.id = %s
        """, (usuario_id,))
        return self.cursor.fetchone()

    def definir_senha(self, usuario_id, senha_hash):
        self.cursor.execute('''
            INSERT INTO credenciais (usuario_id, senha_hash) VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE senha_hash = %s
        ''', (usuario_id, senha_hash, senha_hash))
