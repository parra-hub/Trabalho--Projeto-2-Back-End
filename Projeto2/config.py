"""Configurações do projeto, usadas pelo app.py e pelos models."""
import os

PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))
PASTA_VIDEOS = os.path.join(PASTA_PROJETO, 'views', 'static', 'videos')

MYSQL = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', ''),
    'database': 'streaming_novo',
}
