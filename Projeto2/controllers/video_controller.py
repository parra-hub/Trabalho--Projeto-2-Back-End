from flask import Blueprint, request

from controllers.limitador import limitar
from controllers.requisicao import ler_json, nao_autorizado, usuario_logado
from models.video import Video

videos = Blueprint('videos', __name__, url_prefix='/api/videos')


@videos.get('')
def listar_videos():
    """Lista vídeos. Filtros opcionais: ?busca=Python&pagina=1"""
    return Video.buscar(request.args.get('busca', ''), request.args.get('pagina', '1'))


@videos.post('')
@limitar(10, 60)  # Até 10 vídeos por minuto por IP.
def criar_video():
    autor = usuario_logado()
    if not autor:
        return nao_autorizado('Faça login para cadastrar um vídeo.')
    dados = ler_json()
    video = Video.cadastrar(
        dados.get('titulo'),
        dados.get('descricao'),
        dados.get('arquivo'),
        autor['id'],  # O autor vem da sessão, não do formulário.
    )
    return video, 201, {'Location': f'/api/videos/{video["id"]}'}


@videos.get('/<int:video_id>')
def obter_video(video_id):
    video = Video.obter(video_id)
    if video is None:
        return {'erro': 'Vídeo não encontrado.'}, 404
    return video
