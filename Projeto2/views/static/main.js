async function consultar(url, opcoes, aviso = document.querySelector('#erro')) {
    aviso.textContent = '';
    try {
        const resposta = await fetch(url, opcoes);
        if (resposta.status === 204) return {};
        const dados = await resposta.json();
        if (resposta.ok) return dados;
        aviso.textContent = dados.erro;
    } catch {
        aviso.textContent = 'Não foi possível acessar o servidor.';
    }
    return null;
}

async function buscarVideos() {
    const termo = document.querySelector('#termo-video').value.trim();
    const pagina = document.querySelector('#pagina').value;
    const filtros = new URLSearchParams({busca: termo, pagina: pagina});
    const dados = await consultar('/api/videos?' + filtros);
    if (dados !== null) {
        mostrarVideos(dados.videos);
    }
}

async function buscarUsuarios() {
    const termo = document.querySelector('#termo-usuario').value.trim();
    const pagina = document.querySelector('#pagina-usuario').value;
    const filtros = new URLSearchParams({busca: termo, pagina: pagina});
    const dados = await consultar('/api/usuarios?' + filtros);
    if (dados === null) {
        return;
    }
    const lista = document.querySelector('#usuarios');
    lista.textContent = 'Nenhum usuário encontrado.';
    if (dados.usuarios.length > 0) {
        lista.textContent = '';
    }
    for (const usuario of dados.usuarios) {
        const item = document.createElement('li');
        const link = document.createElement('a');
        link.textContent = usuario.nome + ' (ID ' + usuario.id + ')';
        link.href = '/usuarios/' + usuario.id;
        item.append(link);
        lista.append(item);
    }
}

async function carregarPerfil(id) {
    const dados = await consultar('/api/usuarios/' + id + '/videos');
    if (dados !== null) {
        mostrarVideos(dados.videos);
    }
}

function mostrarVideos(videos) {
    const lista = document.querySelector('#videos');
    lista.textContent = 'Nenhum vídeo encontrado.';
    if (videos.length > 0) {
        lista.textContent = '';
    }
    for (const video of videos) {
        const item = document.createElement('article');
        const titulo = document.createElement('h3');
        titulo.textContent = video.titulo;
        const descricao = document.createElement('p');
        descricao.textContent = video.descricao;
        // Vídeo de exemplo não tem autor, então não tem link para perfil.
        const autor = document.createElement(video.usuario_id ? 'a' : 'span');
        autor.textContent = video.autor || 'Vídeo de exemplo';
        if (video.usuario_id) {
            autor.href = '/usuarios/' + video.usuario_id;
        }
        const player = document.createElement('video');
        player.controls = true;
        player.preload = 'metadata';
        player.src = '/static/videos/' + encodeURIComponent(video.arquivo);
        item.append(titulo, descricao, autor, player);
        lista.append(item);
    }
}

const login = document.querySelector('#login');
const novoUsuario = document.querySelector('#novo-usuario');
const cadastro = document.querySelector('#cadastro');
const sair = document.querySelector('#sair');
const mensagem = document.querySelector('#mensagem');

async function enviarJson(url, dados) {
    return consultar(url, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(dados)
    }, mensagem);
}

if (login) {
    login.onsubmit = async (evento) => {
        evento.preventDefault();
        const dados = {usuario_id: Number(login.usuario_id.value), senha: login.senha.value};
        if (await enviarJson('/api/sessao', dados)) location.reload();
    };
}

if (novoUsuario) {
    novoUsuario.onsubmit = async (evento) => {
        evento.preventDefault();
        const dados = {nome: novoUsuario.nome.value, senha: novoUsuario.senha.value};
        const resposta = await enviarJson('/api/usuarios', dados);
        if (resposta) {
            mensagem.textContent = 'Conta criada com o ID ' + resposta.id + '. Use esse ID e a senha para entrar.';
            novoUsuario.reset();
            login.usuario_id.value = resposta.id;
            buscarUsuarios();
        }
    };
}

if (sair) {
    sair.onclick = async () => {
        if (await consultar('/api/sessao', {method: 'DELETE'}, mensagem)) location.reload();
    };
}

if (cadastro) {
    cadastro.onsubmit = async (evento) => {
        evento.preventDefault();
        const dados = {
            titulo: cadastro.titulo.value,
            descricao: cadastro.descricao.value,
            arquivo: cadastro.arquivo.value
        };
        const resposta = await enviarJson('/api/videos', dados);
        if (resposta) {
            mensagem.textContent = 'Vídeo cadastrado com o ID ' + resposta.id + '.';
            cadastro.reset();
            document.querySelector('#termo-video').value = dados.titulo.trim();
            document.querySelector('#pagina').value = 1;
            buscarVideos();
        }
    };
}

const buscaVideos = document.querySelector('#busca-videos');
const buscaUsuarios = document.querySelector('#busca-usuarios');

if (buscaVideos) {
    buscaVideos.onsubmit = (evento) => {
        evento.preventDefault();
        buscarVideos();
    };
}

if (buscaUsuarios) {
    buscaUsuarios.onsubmit = (evento) => {
        evento.preventDefault();
        buscarUsuarios();
    };
}

// Carrega os dados da página assim que ela abre.
const pagina = document.body.dataset.pagina;
if (pagina === 'inicio') {
    buscarVideos();
    buscarUsuarios();
}
if (pagina === 'perfil') {
    carregarPerfil(document.body.dataset.usuarioId);
}
