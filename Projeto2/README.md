# Projeto 2 • Catálogo de vídeos

Qualquer visitante pode procurar vídeos e abrir perfis. Quem entra com ID e senha também pode cadastrar uma publicação com título, descrição e um dos MP4 da pasta static/videos. O MySQL guarda o nome do arquivo e o ID do autor. O navegador reproduz o MP4 pela pasta estática.

## Como rodar no Windows

1. Extraia o ZIP. No VS Code, abra a pasta Projeto2, onde está app.py.
2. No MySQL Workbench, conecte-se ao servidor. Se estiver começando do zero, abra e execute banco_projeto1.sql e depois atualizar.sql. Se já tiver o banco streaming_novo do Projeto 1, execute apenas atualizar.sql. Essa atualização acrescenta a tabela de senhas e preserva os vídeos e os usuários.
3. No terminal PowerShell do VS Code, execute os comandos abaixo. Substitua o texto entre aspas pela senha do seu usuário MySQL. Se usar uma conta diferente de root, ajuste MYSQL_USER.

~~~powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
$env:MYSQL_USER = 'root'
$env:MYSQL_PASSWORD = 'sua senha do MySQL'
.\.venv\Scripts\python definir_senha.py
.\.venv\Scripts\python app.py
~~~

Ao rodar definir_senha.py, informe o ID 1 (Ana na base de exemplo) e escolha a senha de acesso ao catálogo. O script pede a senha sem exibi-la e grava seu hash no banco. Se já usou a versão anterior do projeto, execute o script uma vez para cada perfil que deseja usar com o novo formato de hash. Use entre 8 caracteres e 72 bytes (acentos podem ocupar mais de um byte).

4. Acesse http://127.0.0.1:5000 no navegador. Para encerrar, pressione Ctrl+C. Ao abrir outro terminal, configure as variáveis MYSQL_USER e MYSQL_PASSWORD de novo.

## Onde encontrar cada critério do PDF

| Critério | Onde conferir |
| --- | --- |
| Rota de inserção | POST /api/videos chama inserir_video e grava uma linha em videos. |
| Login e permissão | entrar verifica a senha. inserir_video exige o ID na sessão antes de gravar. |
| Models e Controllers | models/video.py e models/usuario.py contêm o SQL. controllers/api.py contém as rotas. |
| Front-end simples | templates/index.html tem os formulários. static/main.js usa fetch para acessar a API. |
| REST | GET consulta recursos, POST cria um vídeo ou uma sessão, DELETE encerra a sessão. |
| Validação e mensagens | inserir_video verifica título, descrição e arquivo. A API devolve o campo erro e a página exibe o texto. |
| Segurança | Hash de senha, cookie de sessão assinado, consultas com parâmetros e autor definido pelo servidor. |
| MySQL | database.py abre a conexão. Os scripts SQL definem tabelas, chaves primárias e estrangeiras. O cadastro usa commit. |

O tema e a base de usuários e vídeos vêm do Projeto 1. Há duas camadas em execução, o servidor HTTP em Flask e o banco MySQL. MVC organiza o código dentro da aplicação.

## O que mostrar ao professor

1. Abra a página como visitante. Busque “Python”, veja os resultados e clique no nome do autor para abrir o perfil.
2. Mostre que o servidor também exige login. Com o site aberto e a sessão encerrada, execute no console do navegador:

~~~javascript
fetch('/api/videos', {method: 'POST'}).then(r => r.json()).then(console.log)
~~~

A resposta tem a mensagem “Faça login para cadastrar um vídeo.”. A aba Rede do navegador mostra o status 401.

3. Entre com o ID e a senha, cadastre um título fácil de buscar e selecione um MP4. Na aba Rede, abra a requisição POST para ver o JSON enviado, o ID criado e o status 201.
4. Saia e busque o novo título. Ele continua no catálogo. No Workbench, confira a linha gravada:

~~~sql
SELECT v.id, v.titulo, u.nome AS autor
FROM videos AS v
JOIN usuarios AS u ON u.id = v.usuario_id
ORDER BY v.id DESC;
~~~

## Como explicar o código

Siga um cadastro da tela até o banco. Em static/main.js, enviarJson usa fetch para enviar o formulário. Em controllers/api.py, inserir_video confere a sessão, valida os campos e pega o ID do autor na sessão. Em models/video.py, inserir executa o INSERT. O controller confirma a gravação com commit e devolve o novo ID em JSON.

| Parte | Responsabilidade |
| --- | --- |
| templates/ e static/ (View) | Mostram o formulário, os vídeos, os perfis e as mensagens vindas da API. |
| controllers/api.py (Controller) | Recebe as requisições, verifica permissões e dados, chama os models e monta a resposta. |
| models/usuario.py e models/video.py (Model) | Fazem as consultas e a inserção usando SQL e parâmetros. |
| database.py | Abre uma conexão MySQL por requisição e a fecha ao final. |
| app.py | Inicia o Flask e registra as rotas. |

### Rotas principais

| Método | Rota | Para que serve |
| --- | --- | --- |
| GET | /api/videos?busca=Python&pagina=1 | Busca vídeos pelo título ou descrição, cinco por página. |
| GET | /api/usuarios?busca=Ana&pagina=1 | Busca usuários pelo nome. |
| GET | /api/usuarios/1/videos | Consulta os vídeos do perfil 1. |
| POST | /api/sessao | Recebe usuario_id (número) e senha (texto) em JSON e inicia a sessão. |
| DELETE | /api/sessao | Encerra a sessão e retorna 204, sem corpo. |
| POST | /api/videos | Recebe titulo, descricao e arquivo em JSON e cadastra o vídeo do usuário logado. |

### Três perguntas para treinar

**Como o sistema sabe quem cadastrou?** O Flask guarda o ID na sessão após verificar a senha. O navegador envia o cookie assinado nas próximas requisições. O servidor usa esse ID como chave estrangeira em videos.usuario_id.

**Como a senha e as consultas são protegidas?** O script definir_senha.py salva um hash de senha na tabela credenciais. No login, bcrypt verifica a senha digitada. Nos models, os valores seguem separados do SQL, nos parâmetros de execute. O JavaScript mostra os textos com textContent. O cookie de sessão usa HttpOnly e SameSite=Strict. Por padrão a chave de assinatura é gerada ao iniciar o processo e reiniciar o servidor encerra os logins. Para manter sessões entre reinícios, configure uma SECRET_KEY privada e persistente no ambiente.

**E se alguém enviar dados errados direto para a API?** O controller valida mesmo sem o formulário. Por exemplo, um título composto apenas por espaços recebe 400, um cadastro sem sessão recebe 401 e consultar os vídeos de um usuário inexistente recebe 404.

## Entrega da disciplina

O projeto usa Flask, mysql-connector-python e bcrypt. A aula 8 apresenta bcrypt nos slides 19 a 22. O enunciado exige MySQL. A aprovação das bibliotecas e as estratégias específicas vistas em aula devem ser conferidas com o professor. Cada integrante deve implementar e registrar suas próprias alterações de código da Web API no Git.

O PDF permite equipes de até duas pessoas e exige trabalho autoral. A entrega dos requisitos vale 50% da nota, e a apresentação individual vale os outros 50%. As melhorias de recuperação serão definidas pelo professor após a avaliação.
