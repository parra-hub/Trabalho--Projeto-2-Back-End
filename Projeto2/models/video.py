import os

import config
from models import paginacao, validacao
from models.database import conexao, padrao_like

POR_PAGINA = paginacao.POR_PAGINA

CAMPOS = '''
    SELECT videos.id, videos.titulo, videos.descricao,
           videos.arquivo, videos.usuario_id, usuarios.nome AS autor
    FROM videos LEFT JOIN usuarios ON videos.usuario_id = usuarios.id
'''


class Video:
    @staticmethod
    def arquivos_disponiveis():
        arquivos = []
        for nome in os.listdir(config.PASTA_VIDEOS):
            if nome.endswith('.mp4') and os.path.isfile(os.path.join(config.PASTA_VIDEOS, nome)):
                arquivos.append(nome)
        return sorted(arquivos)

    @staticmethod
    def buscar(termo, pagina):
        termo, pagina = validacao.busca(termo, pagina)
        pesquisa = padrao_like(termo)
        filtro = " WHERE videos.titulo LIKE %s ESCAPE '!' OR videos.descricao LIKE %s ESCAPE '!'"
        with conexao() as db, db.cursor(dictionary=True) as cursor:
            cursor.execute('SELECT COUNT(*) AS total FROM videos' + filtro, (pesquisa, pesquisa))
            total = cursor.fetchone()['total']
            cursor.execute(
                CAMPOS + filtro + ' ORDER BY videos.id LIMIT %s OFFSET %s',
                (pesquisa, pesquisa, POR_PAGINA, (pagina - 1) * POR_PAGINA)
            )
            return paginacao.montar('videos', cursor.fetchall(), pagina, total)

    @staticmethod
    def obter(video_id):
        with conexao() as db, db.cursor(dictionary=True) as cursor:
            cursor.execute(CAMPOS + ' WHERE videos.id = %s', (video_id,))
            return cursor.fetchone()

    @staticmethod
    def por_usuario(usuario_id):
        with conexao() as db, db.cursor(dictionary=True) as cursor:
            cursor.execute(
                CAMPOS + ' WHERE videos.usuario_id = %s ORDER BY videos.id',
                (usuario_id,)
            )
            videos = cursor.fetchall()
        return {'total': len(videos), 'videos': videos}

    @staticmethod
    def cadastrar(titulo, descricao, arquivo, usuario_id):
        titulo = validacao.texto(titulo, 150, 'O título deve ter de 1 a 150 caracteres.')
        descricao = validacao.texto(descricao, 1000, 'A descrição deve ter de 1 a 1000 caracteres.')
        if arquivo not in Video.arquivos_disponiveis():
            raise validacao.DadosInvalidos('Selecione um dos arquivos MP4 disponíveis.')
        with conexao() as db:
            with db.cursor() as cursor:
                cursor.execute('''
                    INSERT INTO videos (titulo, descricao, arquivo, usuario_id)
                    VALUES (%s, %s, %s, %s)
                ''', (titulo, descricao, arquivo, usuario_id))
                novo_id = cursor.lastrowid
            db.commit()
        return Video.obter(novo_id)
