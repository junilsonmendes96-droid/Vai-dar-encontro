import os
import re
from flask import Flask, request, jsonify, render_template_string
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)
DATABASE_URL = os.environ.get("DATABASE_URL", "")


def db():
    if not DATABASE_URL:
        raise RuntimeError("Define a variável de ambiente DATABASE_URL.")
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)


def criar_tabela():
    con = db()
    try:
        with con:
            with con.cursor() as cur:
                cur.execute("""
                CREATE TABLE IF NOT EXISTS perfis (
                    id SERIAL PRIMARY KEY,
                    nome TEXT NOT NULL,
                    idade INT NOT NULL,
                    pais TEXT NOT NULL DEFAULT 'Angola',
                    cidade TEXT NOT NULL,
                    numero TEXT NOT NULL,
                    foto TEXT,
                    bio TEXT
                )
                """)
                cur.execute("ALTER TABLE perfis ADD COLUMN IF NOT EXISTS pais TEXT NOT NULL DEFAULT 'Angola'")
                cur.execute("SELECT COUNT(*) AS total FROM perfis")
                if cur.fetchone()["total"] == 0:
                    cur.executemany(
                        "INSERT INTO perfis(nome,idade,pais,cidade,numero,foto,bio) VALUES(%s,%s,%s,%s,%s,%s,%s)",
                        [
                            ("Maria", 22, "Angola", "Luanda, Viana", "244923000001", "https://i.pravatar.cc/300?img=47", "Gosto de música e passear."),
                            ("João", 25, "Portugal", "Lisboa", "351912000002", "https://i.pravatar.cc/300?img=12", "Trabalho e procuro algo sério."),
                            ("Ana", 20, "Brasil", "São Paulo", "5511999990003", "https://i.pravatar.cc/300?img=44", "Adoro conversar e rir."),
                            ("Lucas", 27, "Estados Unidos", "Miami", "13055550004", "https://i.pravatar.cc/300?img=33", "Viajante e fã de café."),
                        ],
                    )
    finally:
        con.close()


HTML = """<!DOCTYPE html>
<html lang="pt">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Vai Dar Encontro Global ❤️</title>
<style>
body{font-family:Arial,sans-serif;background:#111;color:white;padding:15px;max-width:640px;margin:auto}
h1{text-align:center;color:#ff4d6d;margin-bottom:4px}
.filtros{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0}
.card{background:#222;padding:15px;border-radius:15px;margin-bottom:12px;display:flex;gap:12px;align-items:center;cursor:pointer}
.card:hover{background:#2a2a2a}
.card img{width:65px;height:65px;border-radius:50%;object-fit:cover}
.online{color:#25D366;font-size:13px}
button{background:#ff4d6d;color:white;border:none;padding:13px;width:100%;border-radius:10px;font-size:16px;margin-top:10px;font-weight:bold;cursor:pointer}
.whats{background:#25D366}.fechar{background:#444}.apagar{background:#b91c1c}
input,select,textarea{width:100%;padding:12px;margin:6px 0;border-radius:8px;border:none;box-sizing:border-box;font-family:inherit}
.painel{display:none;background:#222;padding:18px;border-radius:15px;margin-top:15px}
#perfil img{width:100%;max-height:350px;object-fit:cover;border-radius:15px}
</style>
</head>
<body>
<h1>❤️ Vai Dar Encontro Global</h1>
<p style="text-align:center;color:#ccc">Filtra por país ou cidade e clica num perfil para contactar</p>

<div class="filtros">
  <input id="buscaCidade" placeholder="Filtrar por cidade..." oninput="desenhar()">
  <select id="filtroPais" onchange="desenhar()">
    <option value="">Todos os países</option>
  </select>
</div>

<div id="lista">A carregar perfis...</div>
<button onclick="mostrar('cadastro')">+ Criar Meu Perfil</button>
<button onclick="mostrar('tradutor')" style="background:#1a73e8">🌍 Conversor de Línguas</button>
<div id="perfil" class="painel"></div>

<div id="cadastro" class="painel">
  <h3>Criar Perfil Global</h3>
  <input id="nome" placeholder="Teu nome *">
  <input id="idade" type="number" min="18" placeholder="Idade (18+) *">
  <select id="pais" onchange="aplicarIndicativo()">
    <option value="Angola" data-code="244">Angola (+244)</option>
    <option value="Portugal" data-code="351">Portugal (+351)</option>
    <option value="Brasil" data-code="55">Brasil (+55)</option>
    <option value="Moçambique" data-code="258">Moçambique (+258)</option>
    <option value="Cabo Verde" data-code="238">Cabo Verde (+238)</option>
    <option value="Estados Unidos" data-code="1">Estados Unidos (+1)</option>
    <option value="Reino Unido" data-code="44">Reino Unido (+44)</option>
    <option value="França" data-code="33">França (+33)</option>
    <option value="Espanha" data-code="34">Espanha (+34)</option>
    <option value="Alemanha" data-code="49">Alemanha (+49)</option>
    <option value="África do Sul" data-code="27">África do Sul (+27)</option>
    <option value="Canadá" data-code="1">Canadá (+1)</option>
    <option value="Outro" data-code="">Outro país</option>
  </select>
  <input id="cidade" placeholder="Cidade (ex.: Luanda, Lisboa, Madrid) *">
  <input id="numero" type="tel" placeholder="WhatsApp com indicativo (ex.: 244923000000) *">
  <input id="foto" placeholder="Link da tua foto (opcional)">
  <textarea id="bio" rows="3" placeholder="Fala um pouco de ti..."></textarea>
  <button onclick="cadastrar()">Publicar Perfil</button>
  <button class="fechar" onclick="fecharPaineis()">Cancelar</button>
</div>

<div id="tradutor" class="painel">
  <h3>🌍 Tradutor</h3>
  <textarea id="texto" rows="3" placeholder="Escreve aqui... Ex: Quero te conhecer"></textarea>
  <select id="de">
    <option value="pt">Português</option>
    <option value="en">Inglês</option>
    <option value="fr">Francês</option>
    <option value="es">Espanhol</option>
    <option value="de">Alemão</option>
    <option value="it">Italiano</option>
    <option value="ar">Árabe</option>
  </select>
  <select id="para">
    <option value="en">Inglês</option>
    <option value="pt">Português</option>
    <option value="fr">Francês</option>
    <option value="es">Espanhol</option>
    <option value="de">Alemão</option>
    <option value="it">Italiano</option>
    <option value="ar">Árabe</option>
  </select>
  <button onclick="traduzir()">Traduzir</button>
  <p id="resultado" style="background:#111;padding:10px;border-radius:8px;min-height:20px"></p>
  <button class="fechar" onclick="fecharPaineis()">Fechar</button>
</div>

<script>
let pessoas = [];

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
}

function fecharPaineis() {
  document.querySelectorAll('.painel').forEach(p => p.style.display = 'none');
}

function mostrar(id) {
  const el = document.getElementById(id);
  const aberto = el.style.display === 'block';
  fecharPaineis();
  if (!aberto) el.style.display = 'block';
}

function aplicarIndicativo() {
  const sel = document.getElementById('pais');
  const code = sel.options[sel.selectedIndex]?.dataset.code || '';
  const num = document.getElementById('numero');
  if (code && !num.value.trim()) num.value = code;
}

function atualizarFiltroPaises() {
  const sel = document.getElementById('filtroPais');
  const atual = sel.value;
  const paises = [...new Set(pessoas.map(p => p.pais).filter(Boolean))].sort((a, b) => a.localeCompare(b, 'pt'));
  sel.innerHTML = '<option value="">Todos os países</option>' + paises.map(p => `<option value="${esc(p)}">${esc(p)}</option>`).join('');
  if (paises.includes(atual)) sel.value = atual;
}

function desenhar() {
  const termo = document.getElementById('buscaCidade').value.trim().toLowerCase();
  const paisSel = document.getElementById('filtroPais').value;
  const filtrados = pessoas.filter(p => {
    const batePais = !paisSel || p.pais === paisSel;
    const bateCidade = !termo || `${p.cidade} ${p.pais} ${p.nome}`.toLowerCase().includes(termo);
    return batePais && bateCidade;
  });

  const lista = document.getElementById('lista');
  if (!filtrados.length) {
    lista.innerHTML = '<p style="text-align:center;color:#aaa">Nenhum perfil encontrado para esse filtro.</p>';
    return;
  }
  lista.innerHTML = filtrados.map(p => `
    <div class="card" onclick="abrir(${p.id})">
      <img src="${esc(p.foto)}" onerror="this.src='https://i.pravatar.cc/300?img=5'">
      <div><b>${esc(p.nome)}, ${esc(p.idade)}</b><br>📍 ${esc(p.cidade)} · ${esc(p.pais)}<br><span class="online">● online agora</span></div>
    </div>
  `).join('');
}

function abrir(id) {
  const p = pessoas.find(x => x.id === id);
  if (!p) return;
  const d = document.getElementById('perfil');
  const msg = encodeURIComponent(`Olá ${p.nome}, vi teu perfil no Vai Dar Encontro Global`);
  fecharPaineis();
  d.style.display = 'block';
  d.innerHTML = `
    <img src="${esc(p.foto)}" onerror="this.src='https://i.pravatar.cc/300?img=5'">
    <h2>${esc(p.nome)}, ${esc(p.idade)} anos</h2>
    <p>${esc(p.bio || 'Sem biografia.')}</p>
    <p>🌍 <b>País:</b> ${esc(p.pais)}</p>
    <p>📍 <b>Cidade:</b> ${esc(p.cidade)}</p>
    <p>📱 <b>Número:</b> +${esc(p.numero)}</p>
    <a href="https://wa.me/${encodeURIComponent(p.numero)}?text=${msg}" target="_blank" rel="noopener noreferrer">
      <button class="whats">💬 Chamar no WhatsApp</button>
    </a>
    <button class="apagar" onclick="apagarPerfil(${p.id})">🗑️ Apagar Perfil</button>
    <button class="fechar" onclick="fecharPaineis()">Fechar</button>
  `;
}

async function apagarPerfil(id) {
  if (!confirm('Tens a certeza de que queres apagar este perfil?')) return;
  const r = await fetch(`/api/perfis/${id}`, { method: 'DELETE' });
  if (!r.ok) {
    alert('Não foi possível apagar o perfil.');
    return;
  }
  fecharPaineis();
  await carregar();
}

async function carregar() {
  try {
    const r = await fetch('/api/perfis');
    if (!r.ok) throw new Error();
    pessoas = await r.json();
    atualizarFiltroPaises();
    desenhar();
  } catch {
    document.getElementById('lista').innerText = 'Erro ao carregar perfis.';
  }
}

async function cadastrar() {
  const payload = {
    nome: document.getElementById('nome').value.trim(),
    idade: Number(document.getElementById('idade').value),
    pais: document.getElementById('pais').value,
    cidade: document.getElementById('cidade').value.trim(),
    numero: document.getElementById('numero').value.trim(),
    foto: document.getElementById('foto').value.trim(),
    bio: document.getElementById('bio').value.trim(),
  };
  const r = await fetch('/api/perfis', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(payload),
  });
  const data = await r.json();
  if (!r.ok) {
    alert(data.erro || 'Erro ao publicar perfil.');
    return;
  }
  ['nome','idade','cidade','numero','foto','bio'].forEach(id => document.getElementById(id).value = '');
  fecharPaineis();
  await carregar();
  alert('Perfil publicado!');
}

async function traduzir() {
  const t = document.getElementById('texto').value.trim();
  const de = document.getElementById('de').value;
  const para = document.getElementById('para').value;
  const res = document.getElementById('resultado');
  if (!t) { res.innerText = 'Escreve algo primeiro.'; return; }
  if (de === para) { res.innerText = t; return; }
  res.innerText = 'A traduzir...';
  try {
    const r = await fetch(`https://api.mymemory.translated.net/get?q=${encodeURIComponent(t)}&langpair=${de}|${para}`);
    const j = await r.json();
    res.innerText = j.responseData?.translatedText || 'Sem tradução.';
  } catch {
    res.innerText = 'Erro na tradução.';
  }
}

aplicarIndicativo();
carregar();
</script>
</body>
</html>"""


@app.get("/")
def index():
    return render_template_string(HTML)


@app.get("/api/perfis")
def listar_perfis():
    con = db()
    try:
        with con.cursor() as cur:
            cur.execute("SELECT id,nome,idade,pais,cidade,numero,foto,bio FROM perfis ORDER BY id DESC")
            return jsonify(cur.fetchall())
    finally:
        con.close()


@app.post("/api/perfis")
def criar_perfil():
    data = request.get_json(silent=True) or {}
    nome = str(data.get("nome", "")).strip()
    pais = str(data.get("pais", "Outro")).strip() or "Outro"
    cidade = str(data.get("cidade", "")).strip()
    numero = re.sub(r"\D", "", str(data.get("numero", "")))
    foto = str(data.get("foto", "")).strip() or "https://i.pravatar.cc/300?img=5"
    bio = str(data.get("bio", "")).strip()
    try:
        idade = int(data.get("idade", 0))
    except (TypeError, ValueError):
        idade = 0

    if not nome or not cidade or len(numero) < 8:
        return jsonify({"erro": "Preenche nome, cidade e número de WhatsApp válido."}), 400
    if idade < 18 or idade > 120:
        return jsonify({"erro": "Apenas maiores de 18 anos."}), 400
    if not foto.startswith(("https://", "http://")):
        foto = "https://i.pravatar.cc/300?img=5"

    con = db()
    try:
        with con:
            with con.cursor() as cur:
                cur.execute(
                    "INSERT INTO perfis(nome,idade,pais,cidade,numero,foto,bio) VALUES(%s,%s,%s,%s,%s,%s,%s) RETURNING id,nome,idade,pais,cidade,numero,foto,bio",
                    (nome, idade, pais, cidade, numero, foto, bio),
                )
                return jsonify(cur.fetchone()), 201
    finally:
        con.close()


@app.delete("/api/perfis/<int:perfil_id>")
def apagar_perfil(perfil_id):
    con = db()
    try:
        with con:
            with con.cursor() as cur:
                cur.execute("DELETE FROM perfis WHERE id = %s RETURNING id", (perfil_id,))
                if not cur.fetchone():
                    return jsonify({"erro": "Perfil não encontrado."}), 404
                return jsonify({"ok": True, "id": perfil_id})
    finally:
        con.close()


if __name__ == "__main__":
    criar_tabela()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
