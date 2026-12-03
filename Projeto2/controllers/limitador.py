"""Rate limiter: limita quantas requisições cada IP pode fazer em um intervalo.

Guarda na memória o horário dos acessos recentes de cada IP (janela deslizante).
Quem passa do limite recebe 429 Too Many Requests com o cabeçalho Retry-After,
que diz quantos segundos esperar.
"""
import time
from collections import defaultdict, deque
from functools import wraps
from threading import Lock

from flask import request
from werkzeug.exceptions import TooManyRequests

_acessos = defaultdict(deque)
_trava = Lock()  # O Flask pode atender requisições em paralelo.
MAIOR_JANELA = 3600


def verificar(chave, limite, janela):
    """Registra um acesso da chave. Gera erro 429 se ela passou de `limite` em `janela` segundos."""
    agora = time.monotonic()
    with _trava:
        if len(_acessos) > 10000:
            _remover_antigos(agora)
        fila = _acessos[chave]
        while fila and agora - fila[0] >= janela:
            fila.popleft()
        if len(fila) >= limite:
            espera = int(janela - (agora - fila[0])) + 1
            raise TooManyRequests(retry_after=espera)
        fila.append(agora)


def limitar(limite, janela):
    """Decorator que limita uma rota a `limite` requisições por IP a cada `janela` segundos."""
    def decorador(rota):
        @wraps(rota)
        def rota_limitada(*args, **kwargs):
            verificar(f'{rota.__name__}:{request.remote_addr}', limite, janela)
            return rota(*args, **kwargs)
        return rota_limitada
    return decorador


def limpar():
    """Apaga todos os registros (útil em testes)."""
    with _trava:
        _acessos.clear()


def _remover_antigos(agora):
    """Evita que a memória cresça sem fim apagando IPs que não acessam há muito tempo."""
    for chave in list(_acessos):
        fila = _acessos[chave]
        if not fila or agora - fila[-1] >= MAIOR_JANELA:
            del _acessos[chave]
