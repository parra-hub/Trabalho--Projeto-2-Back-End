POR_PAGINA = 5  # Quantos itens cada página das listas mostra.


def montar(nome, itens, pagina, total):
    """Monta a resposta de uma lista paginada com os dados da paginação."""
    return {
        'pagina': pagina,
        'por_pagina': POR_PAGINA,
        'total': total,
        'total_paginas': (total + POR_PAGINA - 1) // POR_PAGINA,
        nome: itens,
    }
