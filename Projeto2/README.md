# Projeto 2 • Catálogo de vídeos

Qualquer visitante pode procurar vídeos e abrir perfis. O banco começa sem nenhum usuário: todo usuário é criado pelo próprio site, no formulário “Criar conta”. Os seis vídeos de exemplo já vêm no catálogo, sem autor. Quem entra com nome de usuário e senha também pode cadastrar uma publicação com título, descrição e um dos MP4 da pasta views/static/videos. O MySQL guarda o nome do arquivo e o ID do autor. O navegador reproduz o MP4 pela pasta estática.

## Como rodar no Windows

1. Extraia o ZIP. No VS Code, abra a pasta Projeto2, onde está app.py.
2. No MySQL Workbench, conecte-se ao servidor, abra e execute banco_projeto1.sql. Ele cria o banco streaming_novo com as tabelas usuarios, credenciais e videos. Nenhum usuário vem pronto, só os seis vídeos de exemplo (sem autor). Se você já tiver um banco streaming_novo de uma versão anterior, apague-o antes com `DROP DATABASE streaming_novo;` (isso remove os dados antigos).
3. No terminal PowerShell do VS Code, execute os comandos abaixo. Substitua o texto entre aspas pela senha do seu usuário MySQL. Se usar uma conta diferente de root, ajuste MYSQL_USER.

~~~powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
$env:MYSQL_USER = 'root'
$env:MYSQL_PASSWORD = 'sua senha do MySQL'
.\.venv\Scripts\python app.py
~~~

Todo cadastro é feito pelo site: use o formulário “Criar conta” da página. O nome de usuário é o que serve para entrar: ele não pode se repetir e deve ter de 3 a 30 caracteres (letras sem acento, números, ponto, hífen ou sublinhado). A senha deve ter entre 8 caracteres e 72 bytes (acentos podem ocupar mais de um byte).

4. Acesse http://127.0.0.1:5000 no navegador. Para encerrar, pressione Ctrl+C. Ao abrir outro terminal, configure as variáveis MYSQL_USER e MYSQL_PASSWORD de novo.

## Onde encontrar cada critério do PDF

| Critério | Onde conferir |
| --- | --- |
| Rota de inserção | POST /api/videos chama criar_video (video_controller.py), que chama Video.cadastrar e grava uma linha em videos. |
| Cadastro de usuário | POST /api/usuarios chama criar_usuario (usuario_controller.py), que chama Usuario.cadastrar. O model grava o nome de usuário em usuarios e o hash da senha em credenciais. Nome repetido recebe 409. |
| Login e permissão | criar_sessao (sessao_controller.py) chama Usuario.autenticar, que busca o usuário pelo nome e confere a senha. criar_video exige o login na sessão antes de gravar. |
| MVC | models/ tem os dados e as regras, views/ tem as telas e controllers/ tem as rotas. A tabela “Arquitetura MVC” mostra cada arquivo. |
| Front-end simples | views/templates/index.html tem os formulários. views/static/main.js usa fetch para acessar a API. |
| REST | Rotas com substantivos no plural (/api/usuarios, /api/videos), método HTTP indicando a ação, filtros na query string, status HTTP corretos e erros sempre em JSON. Veja a seção “API REST”. |
| Validação e mensagens | Os models validam os dados com as funções de models/validacao.py. Um dado inválido gera DadosInvalidos, e o app.py responde 400 com o campo erro, que a página exibe. Um nome de usuário que já existe gera Conflito, e a resposta é 409. |
| Segurança | Proteção contra SQL Injection, XSS e excesso de requisições (rate limiter), além de hash de senha e cookie de sessão protegido. Veja a seção “Segurança”. |
| MySQL | models/database.py abre a conexão. O banco_projeto1.sql define as tabelas, chaves primárias e estrangeiras. O cadastro usa commit. |

O tema, a estrutura das tabelas e os vídeos de exemplo vêm do Projeto 1. Os vídeos de exemplo têm usuario_id NULL e aparecem na página como “Vídeo de exemplo”, sem link de perfil. Por isso as consultas de vídeos usam LEFT JOIN com usuarios.

## O que mostrar ao professor

1. Abra a página como visitante. Em “Criar conta”, informe um nome de usuário e uma senha. A aba Rede mostra o POST /api/usuarios com status 201. Tente criar a mesma conta de novo: a resposta é 409 com a mensagem “Esse nome de usuário já está em uso.”.
2. Busque “Python” para ver os vídeos de exemplo, que aparecem sem autor.
3. Mostre que o servidor também exige login. Com o site aberto e a sessão encerrada, execute no console do navegador:

~~~javascript
fetch('/api/videos', {method: 'POST'}).then(r => r.json()).then(console.log)
~~~

A resposta tem a mensagem “Faça login para cadastrar um vídeo.”. A aba Rede do navegador mostra o status 401.

4. Entre com o nome de usuário e a senha, cadastre um título fácil de buscar e selecione um MP4. Na aba Rede, abra a requisição POST para ver o JSON enviado, o ID criado e o status 201.
5. Saia e busque o novo título. Ele continua no catálogo. Clique no nome do autor para abrir o perfil.
6. No Workbench, confira a linha gravada:

~~~sql
SELECT v.id, v.titulo, u.nome AS autor
FROM videos AS v
JOIN usuarios AS u ON u.id = v.usuario_id
ORDER BY v.id DESC;
~~~

## Arquitetura MVC

~~~text
Projeto2/
├── app.py                      inicia o Flask e liga as três camadas
├── config.py                   dados do MySQL e pasta dos vídeos
├── models/                     MODEL: dados e regras
│   ├── database.py             abre e fecha a conexão com o MySQL
│   ├── paginacao.py            monta a resposta das listas paginadas
│   ├── validacao.py            regras dos campos e erro DadosInvalidos
│   ├── usuario.py              classe Usuario (busca, cadastro, senha, login)
│   └── video.py                classe Video (busca, cadastro, arquivos MP4)
├── views/                      VIEW: o que o usuário vê
│   ├── templates/              index.html, perfil.html e erro.html
│   └── static/                 main.js, style.css e vídeos MP4
└── controllers/                CONTROLLER: rotas
    ├── pagina_controller.py    páginas HTML (/ e /usuarios/<id>)
    ├── usuario_controller.py   /api/usuarios
    ├── sessao_controller.py    /api/sessao (login e logout)
    ├── video_controller.py     /api/videos
    ├── limitador.py            rate limiter (limite de requisições por IP)
    └── requisicao.py           lê o JSON e cuida da sessão de login
~~~

| Camada | Pode fazer | Não faz |
| --- | --- | --- |
| Model | SQL, commit, validação dos campos, hash e conferência de senha. | Não importa o Flask: não lê a requisição, não usa a sessão e não monta respostas HTTP. |
| View | Mostra formulários, vídeos, perfis e mensagens. Chama a API com fetch. | Não acessa o banco, não lê a sessão e não tem regra de negócio. O HTML não tem JavaScript embutido. |
| Controller | Recebe a requisição, confere o login na sessão, chama o model e escolhe o status HTTP e a view. | Não tem SQL, não abre conexão com o banco e não valida campos. |

O app.py só cria o Flask, aponta para a pasta views, registra os controllers e transforma erros em respostas: DadosInvalidos vira 400, Conflito (nome de usuário repetido) vira 409 e ErroBanco (falha do MySQL) vira 503.

### Boas práticas aplicadas

| Prática | Como o projeto segue |
| --- | --- |
| View sem acesso ao banco nem regra de negócio | Os templates só mostram o que o controller manda. A página inicial recebe usuario_logado do controller em vez de ler a sessão. O main.js só envia formulários e mostra a resposta. Os limites nos campos do HTML (maxlength, minlength) só ajudam quem digita: a regra que vale está no model. |
| Controller enxuto (sem “fat controller”) | Cada rota tem poucas linhas: lê a entrada, chama um método do model e devolve a resposta. A validação, o SQL, o hash da senha e o cálculo da página ficam nos models. A sessão fica concentrada em controllers/requisicao.py. |
| Baixo acoplamento | Os models não importam o Flask, então funcionariam fora do site (num script ou num teste) sem mudar nada. Configurações ficam em config.py. O app.py não depende do driver MySQL, só de ErroBanco, que vem do model. O HTML não tem JavaScript embutido: o main.js liga os formulários e lê o ID do perfil por um atributo data-. |

## Como explicar o código

Siga um cadastro da tela até o banco:

1. **View**: em views/static/main.js, enviarJson usa fetch para mandar o formulário em JSON para POST /api/videos.
2. **Controller**: em controllers/video_controller.py, criar_video confere se há login na sessão e chama Video.cadastrar com os campos e o ID do autor, que vem da sessão.
3. **Model**: em models/video.py, Video.cadastrar valida título, descrição e arquivo, executa o INSERT e faz o commit.
4. **Controller**: recebe o vídeo criado e responde 201 com ele em JSON e o endereço /api/videos/<id> no cabeçalho Location.
5. **View**: main.js mostra a mensagem e atualiza a lista de vídeos.

O cadastro de usuário segue o mesmo caminho: formulário “Criar conta”, usuario_controller.py e Usuario.cadastrar.

## API REST

Todas as rotas da API começam com /api, recebem e devolvem JSON e seguem as mesmas regras:

- **O caminho nomeia o recurso, o método diz a ação.** Não há verbos na URL: listar e criar usam o mesmo endereço, /api/videos, com GET e POST.
- **Cada recurso tem o próprio endereço:** /api/videos/3 é o vídeo 3, e /api/usuarios/1/videos são os vídeos do usuário 1.
- **Filtros e paginação vão na query string:** /api/videos?busca=Python&pagina=2.
- **POST que cria devolve 201**, o recurso criado no corpo e o endereço dele no cabeçalho Location.
- **GET não altera nada no servidor.** Só POST e DELETE mudam dados.
- **Erros têm sempre o mesmo formato:** {"erro": "mensagem"}, com o status HTTP certo.
- **A sessão de login é tratada como um recurso:** POST /api/sessao entra, GET /api/sessao mostra quem está conectado e DELETE /api/sessao sai.
- **Listas paginadas informam o total:** a resposta traz pagina, por_pagina, total e total_paginas junto com os itens.
- **Toda resposta 401 traz o cabeçalho WWW-Authenticate**, como o HTTP exige.
- **As respostas de /api/sessao usam Cache-Control: no-store**, para dados de login nunca ficarem em cache.
- **O servidor não guarda estado entre requisições (stateless):** o login fica num cookie assinado que o navegador envia em cada requisição.
- **Com ou sem barra no final, o endereço é o mesmo:** /api/videos e /api/videos/ funcionam igual.

Exemplo de lista paginada (GET /api/videos?busca=Python&pagina=1):

~~~json
{
  "pagina": 1,
  "por_pagina": 5,
  "total": 2,
  "total_paginas": 1,
  "videos": [
    {"id": 1, "titulo": "Aula de Python", "descricao": "...", "arquivo": "video1.mp4", "usuario_id": 1, "autor": "Maria"}
  ]
}
~~~

### Rotas

| Método | Rota | O que faz | Sucesso | Erros |
| --- | --- | --- | --- | --- |
| GET | /api/usuarios?busca=Ana&pagina=1 | Lista usuários pelo nome, cinco por página. Os dois filtros são opcionais. | 200 | 400 |
| POST | /api/usuarios | Cria um usuário. Corpo: {"nome": "...", "senha": "..."}. | 201 + Location | 400, 409, 415 |
| GET | /api/usuarios/1 | Mostra o usuário 1. | 200 | 404 |
| GET | /api/usuarios/1/videos | Lista todos os vídeos do usuário 1, com o total. | 200 | 404 |
| GET | /api/videos?busca=Python&pagina=1 | Lista vídeos pelo título ou descrição, cinco por página. Os dois filtros são opcionais. | 200 | 400 |
| POST | /api/videos | Cria um vídeo do usuário conectado. Corpo: {"titulo": "...", "descricao": "...", "arquivo": "video1.mp4"}. | 201 + Location | 400, 401, 415 |
| GET | /api/videos/3 | Mostra o vídeo 3. | 200 | 404 |
| GET | /api/sessao | Mostra o usuário conectado. | 200 | 401 |
| POST | /api/sessao | Entra. Corpo: {"nome": "maria", "senha": "..."}. | 201 | 400, 401, 415 |
| DELETE | /api/sessao | Sai. | 204, sem corpo | |

As páginas HTML ficam fora da API: / é a página inicial e /usuarios/1 é o perfil do usuário 1.

### Códigos de status usados

| Código | Quando aparece |
| --- | --- |
| 200 OK | Consulta feita com sucesso. |
| 201 Created | Usuário, vídeo ou sessão criados. |
| 204 No Content | Sessão encerrada. |
| 400 Bad Request | Dado inválido, como título vazio, senha curta ou página que não é número. |
| 401 Unauthorized | Cadastro de vídeo sem login, nome de usuário ou senha errados, ou nenhuma sessão ativa. Sempre com o cabeçalho WWW-Authenticate. |
| 404 Not Found | Usuário, vídeo ou rota que não existe. |
| 405 Method Not Allowed | Método que a rota não aceita, como PUT /api/videos. O cabeçalho Allow lista os métodos aceitos. |
| 409 Conflict | Cadastro com um nome de usuário que já existe. |
| 413 Payload Too Large | Corpo da requisição maior que 32 KB. |
| 415 Unsupported Media Type | Corpo enviado sem Content-Type: application/json. |
| 429 Too Many Requests | Passou do limite de requisições. O cabeçalho Retry-After diz quantos segundos esperar. |
| 500 Internal Server Error | Erro inesperado no servidor. |
| 503 Service Unavailable | O MySQL não respondeu. |

## Segurança

### SQL Injection

- **Toda consulta usa parâmetros.** O valor digitado vai separado do SQL, no segundo argumento de execute, e o MySQL nunca o executa como comando. Em nenhum lugar o SQL é montado juntando texto digitado pelo usuário.
- **Os curingas do LIKE são tratados como texto.** A função padrao_like (models/database.py) e o ESCAPE '!' das consultas fazem buscar “100%” encontrar o texto “100%”, e não todos os registros.
- **Os dados são validados antes de chegar ao banco.** Os IDs das rotas precisam ser números inteiros, o nome de usuário só aceita letras sem acento, números, ponto, hífen e sublinhado, a página precisa ser um número positivo e os textos têm tamanho máximo e não aceitam caracteres de controle.

Teste: buscar `' OR '1'='1` ou `'; DROP TABLE videos; --` retorna zero resultados, e as tabelas continuam lá.

### XSS (Cross-Site Scripting)

- **O texto é sempre mostrado como texto.** O Jinja escapa tudo nos templates, e o main.js usa textContent, nunca innerHTML. Um título `<script>alert(1)</script>` aparece escrito na tela e não roda.
- **O Content-Security-Policy só deixa rodar scripts do próprio site.** Script embutido no HTML é bloqueado pelo navegador. Por isso o projeto não tem nenhum `<script>` inline nem `onclick` no HTML.
- **Outros cabeçalhos de proteção:** X-Content-Type-Options: nosniff (o navegador não trata JSON como HTML), X-Frame-Options: DENY (o site não abre dentro de outro site) e Referrer-Policy.
- **O cookie de sessão é HttpOnly**, então nem um script injetado conseguiria lê-lo. Com SameSite=Strict, outros sites não conseguem enviar requisições usando o login do usuário (CSRF).

### Rate limiter

O controllers/limitador.py conta as requisições de cada IP numa janela de tempo. Quem passa do limite recebe 429 com o cabeçalho Retry-After.

| Onde | Limite por IP | Por quê |
| --- | --- | --- |
| Toda a API (/api/...) | 60 por minuto | Evita sobrecarga. |
| POST /api/sessao (login) | 5 por minuto | Impede testar muitas senhas (força bruta). |
| POST /api/usuarios | 5 a cada 10 minutos | Impede criar contas em massa. |
| POST /api/videos | 10 por minuto | Impede encher o catálogo de spam. |

O limitador foi feito no próprio projeto, sem biblioteca extra. Ele guarda os acessos na memória do servidor, o que basta para um servidor só. Com vários servidores, o normal é usar Flask-Limiter com Redis. Atrás de um proxy reverso, o Flask precisa do ProxyFix para enxergar o IP real.

### Senhas e login

- A senha é salva só como hash bcrypt. O bcrypt usa 72 bytes no máximo, por isso esse é o limite.
- O login responde a mesma mensagem para nome inexistente e para senha errada, então a resposta não diz qual dos dois estava errado. Quando o nome não existe, o servidor confere a senha contra um hash falso para as duas respostas levarem o mesmo tempo.
- O nome de usuário é UNIQUE no banco. Quem decide se ele já existe é o próprio MySQL, então nem dois cadastros ao mesmo tempo conseguem criar nomes iguais. Como o banco usa utf8mb4 sem diferenciar maiúsculas, “Maria” e “maria” são o mesmo usuário.
- O login limpa a sessão antiga antes de criar a nova.
- O cookie é assinado com a SECRET_KEY. Ele não pode ser alterado, mas não é criptografado, por isso guarda só o ID e o nome. Com HTTPS, defina `COOKIE_SEGURO=1` para o cookie só trafegar criptografado.

## Perguntas para treinar

**Como o sistema sabe quem cadastrou?** No login o usuário informa o nome e a senha. Depois de verificar a senha, o Flask guarda o ID desse usuário na sessão. O navegador envia o cookie assinado nas próximas requisições. O servidor usa esse ID como chave estrangeira em videos.usuario_id.

**Como a senha e as consultas são protegidas?** (Detalhes na seção “Segurança”.) O model Usuario gera um hash com bcrypt e salva na tabela credenciais quando a conta é criada pela página. No login, Usuario.autenticar verifica a senha digitada com bcrypt. Nos models, os valores seguem separados do SQL, nos parâmetros de execute. O JavaScript mostra os textos com textContent. O cookie de sessão usa HttpOnly e SameSite=Strict. Por padrão a chave de assinatura é gerada ao iniciar o processo e reiniciar o servidor encerra os logins. Para manter sessões entre reinícios, configure uma SECRET_KEY privada e persistente no ambiente.

**E se alguém enviar dados errados direto para a API?** O model valida mesmo sem o formulário. Por exemplo, um título composto apenas por espaços recebe 400, um cadastro sem sessão recebe 401 e consultar os vídeos de um usuário inexistente recebe 404.

**Como dá para mostrar que as camadas são independentes?** Os models não importam o Flask: recebem valores comuns e devolvem dicionários. Dá para trocar a página inteira sem mexer nos models, porque eles só devolvem dados, e os controllers não têm nenhum SQL.

**Por que a API é REST?** Porque cada endereço representa um recurso (usuários, vídeos, sessão) e o método HTTP diz o que fazer com ele. Por exemplo, GET /api/videos lista e POST /api/videos cria, no mesmo endereço. As respostas usam os códigos HTTP padrão, então quem consome a API sabe o resultado só pelo status.

**O que acontece se alguém tentar adivinhar a senha?** Na sexta tentativa no mesmo minuto, o servidor responde 429 e manda esperar. Para testar, erre a senha 6 vezes seguidas na página.

**Por que o nome com `<script>` não roda?** Porque o JavaScript coloca o nome na tela com textContent, que trata tudo como texto. E mesmo que algum script fosse parar na página, o Content-Security-Policy bloquearia.

**Usar sessão não quebra a regra stateless do REST?** Não. O servidor não guarda nada na memória entre requisições. Os dados do login ficam num cookie assinado pelo Flask, e o navegador envia esse cookie em toda requisição. Assim, cada requisição traz tudo o que o servidor precisa saber. Por isso reiniciar o servidor com a mesma SECRET_KEY não derruba ninguém.

**Por que a validação fica no model e não no controller?** Porque as regras dos dados valem em qualquer lugar que use o model. Mesmo quem chama a API direto, sem o formulário, passa pela mesma regra de senha. O controller fica só com o que é da requisição: ler o JSON, conferir a sessão e escolher o status HTTP.

## Entrega da disciplina

O projeto usa Flask, mysql-connector-python e bcrypt. A aula 8 apresenta bcrypt nos slides 19 a 22. O enunciado exige MySQL. A aprovação das bibliotecas e as estratégias específicas vistas em aula devem ser conferidas com o professor. Cada integrante deve implementar e registrar suas próprias alterações de código da Web API no Git.

O PDF permite equipes de até duas pessoas e exige trabalho autoral. A entrega dos requisitos vale 50% da nota, e a apresentação individual vale os outros 50%. As melhorias de recuperação serão definidas pelo professor após a avaliação.
