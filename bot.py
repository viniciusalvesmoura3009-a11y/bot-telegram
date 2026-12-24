from flask import Flask
from threading import Thread

app = Flask(__name__)

@app.route("/")
def home():
    return "Bot online!"

def run():
    app.run(host="0.0.0.0", port=8080)

Thread(target=run).start()

import re
import io
import base64
import os
from datetime import datetime, timedelta
import requests
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
import asyncio
import time
time.sleep(5)
from telegram import Update, ChatPermissions
from telegram.ext import ConversationHandler
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters, CallbackQueryHandler, ApplicationHandlerStop

FRIFAS_KEY = "907f821b-7f62-201e-4f5b-fa0083e6e447"
import os
import requests

import os
import requests

def _limpar_retorno_banff(texto):
    try:
        import json as _json2
        d = _json2.loads(texto)
        alvo = d.get('result') if isinstance(d.get('result'), dict) else d
        for k in ('Developers', 'TelegramChannel'):
            alvo.pop(k, None)
        return _json2.dumps(d, ensure_ascii=False, indent=2)[:300]
    except Exception:
        return texto[:300]

async def banff(update, context):
    # 1. Captura tudo que foi digitado após o /banff
    args = context.args
    if not args:
        await update.message.reply_text('❌ Erro! Você precisa enviar ao menos um dado (Token, JWT, ID ou Senha).')
        return

    # 2. Definimos o prazo (o último argumento é sempre o prazo)
    # Se o último for 'perm' ou '7d', usamos ele. Se não, assumimos 'perm'.
    prazo = args[-1] if args[-1] in ['perm', '7d'] else 'perm'
    
    # Removemos o prazo da lista de argumentos para não confundir com IDs ou Tokens
    dados_entrada = args[:-1] if args[-1] in ['perm', '7d'] else args

    # 3. Seleção da URL da API
    url = os.environ.get('API_URL_BAN') if prazo == 'perm' else os.environ.get('API_7D_BAN')
    
    if not url:
        await update.message.reply_text('❌ Erro: URL da API não configurada no Render!')
        return

    await update.message.reply_text('⏳ Processando modo de banimento e enviando requisição...')

    try:
        # 4. MONTAGEM DINAMICA (cada API tem seu proprio formato)
        payload = {}

        for item in dados_entrada:
            if item.isdigit():  # UID
                payload['uid'] = item
            elif len(item) > 100:  # JWT do jogo
                payload['jwt_token'] = item
            elif len(item) > 20 and len(item) < 100:  # Access Token
                payload['access_token'] = item
            else:  # Senha
                payload['password'] = item

        if prazo == '7d':
            payload = {k: v for k, v in payload.items() if k in ('access_token', 'jwt_token')}
        else:
            if 'jwt_token' in payload:
                payload.pop('access_token', None)
            payload['time'] = prazo

        # 5. Envio para a API (GET)
        response = requests.get(url, params=payload, timeout=15)

        corpo = _limpar_retorno_banff(response.text or '')
        if response.status_code == 200:
            await update.message.reply_text(f'✅ **Resposta da API (HTTP 200)**\n\nValidade: {prazo}\n\n📋 Retorno:\n{corpo}', disable_web_page_preview=True)
        else:
            await update.message.reply_text(f'❌ **Erro da API (HTTP {response.status_code})**\n\n📋 Retorno:\n{corpo}', disable_web_page_preview=True)

    except Exception as e:
        await update.message.reply_text(f'❌ **Erro de Conexão**: {str(e)}')
STORCKTEC_TOKEN = os.getenv("STORCKTEC_TOKEN")
STORCKTEC_SENHA = os.getenv("STORCKTEC_SENHA")
PASSE_API_TOKEN = os.getenv("PASSE_API_TOKEN")
PASSE_API_SENHA = os.environ.get("PASSE_API_SENHA", "")
import requests as _rq
_orig_request = _rq.sessions.Session.request
def _soyxa_request(self, method, url, **kw):
    if "passe.soyxapasse.com.br" in str(url):
        h = dict(kw.get("headers") or {})
        h["Authorization"] = f"{PASSE_API_TOKEN}:{PASSE_API_SENHA}"
        kw["headers"] = h
        pr = kw.get("params")
        if isinstance(pr, dict) and "token" in pr:
            kw["params"] = {k: v for k, v in pr.items() if k != "token"}
        js = kw.get("json")
        if isinstance(js, dict) and "token" in js and "/order" not in str(url) and "/agendamentos" not in str(url):
            kw["json"] = {k: v for k, v in js.items() if k != "token"}
    _r = _orig_request(self, method, url, **kw)
    if "passe.soyxapasse.com.br" in str(url) and ("/order" in str(url) or "/agendamentos" in str(url)):
        try:
            print(f"[SOYXA] {method} {str(url).split('soyxapasse.com.br')[-1]} status={_r.status_code} tk={len(PASSE_API_TOKEN or '')} sn={len(PASSE_API_SENHA or '')} body={_r.text[:400]}")
        except Exception:
            pass
    return _r
_rq.sessions.Session.request = _soyxa_request

LIKE2K_API_KEY = os.getenv("LIKE2K_API_KEY")

def post_com_retry(url, headers=None, json=None, timeout=30, tentativas=3, espera=2):
    import time
    ultimo_erro = None
    for i in range(tentativas):
        try:
            resp = requests.post(url, headers=headers, json=json, timeout=timeout)
            if resp.status_code in (502, 503, 504):
                ultimo_erro = Exception(f"API instavel (status {resp.status_code}), tentativa {i+1}/{tentativas}")
                time.sleep(espera)
                continue
            return resp
        except requests.exceptions.RequestException as e:
            ultimo_erro = e
            time.sleep(espera)
    raise ultimo_erro
BASE_URL = "https://fluxdevservice.com/api/frifas"
DONO_ID = 7895922394


USUARIOS_LIKES = set()

def load_likes_usuarios():
    global USUARIOS_LIKES
    try:
        usos = load_usos()
        ids = usos.get("usuarios_likes", [])
        USUARIOS_LIKES = set(ids)
    except:
        USUARIOS_LIKES = set()

def save_likes_usuarios():
    try:
        usos = load_usos()
        usos["usuarios_likes"] = list(USUARIOS_LIKES)
        save_usos(usos)
    except:
        pass

USUARIOS_AUTO = set()
USUARIOS_BIO = set()

def load_bio_usuarios():
    global USUARIOS_BIO
    try:
        usos = load_usos()
        ids = usos.get("usuarios_bio", [])
        USUARIOS_BIO = set(ids)
    except:
        USUARIOS_BIO = set()

def save_bio_usuarios():
    try:
        usos = load_usos()
        usos["usuarios_bio"] = list(USUARIOS_BIO)
        save_usos(usos)
    except:
        pass
cadastros = {}
import os as _os
def load_auto():
    try:
        usos = load_usos()
        return usos.get("auto_data", {})
    except:
        return {}
def save_auto(d):
    try:
        usos = load_usos()
        usos["auto_data"] = d
        return save_usos(usos)
    except Exception as e:
        print(f"[SAVE_AUTO] ERRO: {e}")
        return False

def load_auto_site():
    try:
        usos = load_usos()
        return usos.get("auto_data_site", {})
    except Exception as e:
        print(f"[LOAD_AUTO_SITE] ERRO: {e}")
        return {}

def save_auto_site(d):
    try:
        usos = load_usos()
        usos["auto_data_site"] = d
        return save_usos(usos)
    except Exception as e:
        print(f"[SAVE_AUTO_SITE] ERRO: {e}")
        return False
uids_auto = load_auto()

PETS = {
    1300000001: "Sensei Tig", 1300000002: "Shiba", 1300000003: "Falco",
    1300000004: "Beaston", 1300000005: "Dreki", 1300000006: "Rockie",
    1300000007: "Detective Panda", 1300000008: "Ottero", 1300000009: "Night Panther",
    1300000010: "Spirit Fox", 1300000011: "Mechanical Pup", 1300000012: "Moony",
    1300000013: "Kitty", 1300000017: "Luqueta", 1300000018: "Mr. Waggor", 1300000021: "Panda", 1300000022: "Phantom Bear", 1300000023: "Woodpecker", 1300000024: "Nargacuga", 1300000025: "Skelcho", 1300000028: "Falco", 1300000029: "Leaomar", 1300000030: "Ferret", 1300000031: "Happy Panda", 1300000032: "Panda Negro", 1300000033: "Toto", 1300000034: "Boo", 1300000035: "Bunny", 1300000036: "Hedgehog", 1300000037: "Penguin", 1300000038: "Snowball", 1300000050: "Tiger", 1300000122: "Corujita",
    1300000021: "Panda", 1300000022: "Phantom Bear", 1300000023: "Woodpecker",
    1300000024: "Nargacuga", 1300000025: "Skelcho", 1300000028: "Falco",
    1300000100: "Grim Reaper", 1300000125: "Poring",
}



import requests as _req
import json as _json

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "SEU_TOKEN_AQUI")
GIST_ID = None
GIST_FILENAME = "usos_bot.json"

def _gh():
    return {"Authorization": f"token {GITHUB_TOKEN}", "Accept": "application/vnd.github.v3+json"}

def _gist():
    global GIST_ID
    if GIST_ID: return GIST_ID
    r = _req.get("https://api.github.com/gists", headers=_gh()).json()
    for g in r:
        if GIST_FILENAME in g["files"]:
            GIST_ID = g["id"]; return GIST_ID
    r = _req.post("https://api.github.com/gists", headers=_gh(), json={"description":"usos","public":False,"files":{GIST_FILENAME:{"content":"{}"}}}).json()
    GIST_ID = r["id"]; return GIST_ID

_LAST_ETAG = None

def load_usos():
    global _LAST_ETAG
    try:
        r = _req.get(f"https://api.github.com/gists/{_gist()}", headers=_gh(), timeout=20)
        _LAST_ETAG = r.headers.get("ETag")
        return _json.loads(r.json()["files"][GIST_FILENAME]["content"])
    except Exception as e:
        print(f"[LOAD_USOS] ERRO ao carregar do Gist, mantendo dados antigos em memoria: {e}")
        raise

def save_usos(d):
    global _LAST_ETAG
    try:
        headers = dict(_gh())
        if False and _LAST_ETAG:
            headers["If-Match"] = _LAST_ETAG
        r = _req.patch(f"https://api.github.com/gists/{_gist()}", headers=headers, json={"files":{GIST_FILENAME:{"content":_json.dumps(d)}}}, timeout=20)
        if r.status_code == 412:
            print("[SAVE_USOS] CONFLITO: dados no Gist foram alterados por outro processo desde o ultimo load. Salvamento cancelado para nao sobrescrever dados novos.")
            return False
        r.raise_for_status()
        _LAST_ETAG = r.headers.get("ETag")
        return True
    except Exception as e:
        print(f"[SAVE_USOS] ERRO ao salvar no Gist: {e}")
        try:
            print(f"[SAVE_USOS] DETALHE: {e.response.text}")
        except Exception:
            pass
        return False


LIMITE_DIARIO = 100




def contar_like():
    from datetime import datetime as _dt
    usos = load_usos()
    hoje = _dt.now().strftime("%Y-%m-%d")
    if "likes_geral" not in usos or usos["likes_geral"].get("data") != hoje:
        usos["likes_geral"] = {"data": hoje, "qtd": 0}
    usos["likes_geral"]["qtd"] += 1
    save_usos(usos)

def total_likes_hoje():
    from datetime import datetime as _dt
    usos = load_usos()
    hoje = _dt.now().strftime("%Y-%m-%d")
    d = usos.get("likes_geral", {})
    return d.get("qtd", 0) if d.get("data") == hoje else 0

def contar_uso(user_id):
    from datetime import datetime as _dt
    usos = load_usos()
    uid = str(user_id)
    hoje = _dt.now().strftime("%Y-%m-%d")
    print(f"[CONTAR_USO] uid={uid} hoje={hoje} usos_antes={usos.get(uid)}")
    if uid not in usos or usos[uid].get("data") != hoje:
        usos[uid] = {"data": hoje, "qtd": 0}
    usos[uid]["qtd"] += 1
    save_usos(usos)
    return usos[uid]["qtd"]

def total_geral_hoje():
    from datetime import datetime as _dt
    usos = load_usos()
    hoje = _dt.now().strftime("%Y-%m-%d")
    total = 0
    for uid, d in usos.items():
        if not isinstance(d, dict):
            continue
        if d.get("data") == hoje:
            total += d.get("qtd", 0)
    return total

async def meususos(update, context):
    from datetime import datetime as _dt
    usos = load_usos()
    uid = str(update.message.from_user.id)
    hoje = _dt.now().strftime("%Y-%m-%d")
    qtd = usos.get(uid, {}).get("qtd", 0) if usos.get(uid, {}).get("data") == hoje else 0
    await update.message.reply_text(f"📊 Seus usos hoje: {qtd}/{LIMITE_DIARIO}")

async def usosgeral(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ Apenas o dono pode usar este comando.")
        return
    total = total_geral_hoje()
    total = total_likes_hoje()
    await update.message.reply_text(f"📊 Likes usados hoje: {total}")

async def bio(update, context):
    if not eh_dono(update.message.from_user.id) and update.message.from_user.id not in USUARIOS_BIO:
        await update.message.reply_text("⚠️ VOCÊ NÃO TEM PERMISSÃO PRA USA OS COMANDOS DO BOT\n\nCOMPRE O PLANO PRA PODE USAR TODOS OS COMANDOS DO BOT 🔥\n\n✅️ ENTRE EM CONTATO COM O DONO (82) 98863-1900 WHATSAPP\nE ADQUIRA JÁ SEU PLANO MENSAL OU SEMANAL")
        return
    if not context.args or len(context.args) < 2:
        await update.message.reply_text("Uso: /bio <token> <nova_bio>")
        return
    token_raw = context.args[0]
    if "eat=" in token_raw:
        import re
        match = re.search(r'eat=([^&]+)', token_raw)
        token = match.group(1) if match else token_raw
    else:
        token = token_raw
    bio = " ".join(context.args[1:])
    resp = requests.get(f"{BASE_URL}/update-bio/account", params={"key": FRIFAS_KEY, "eat_token": token, "newbio": bio})
    try:
        data = resp.json()
        print("DEBUG BIO DATA:", data)
    except:
        await update.message.reply_text("API fora do ar!")
        return
    if data.get("sucesso"):
        d = data["dados"][0]
        bio_antiga = d["assinatura"]["bio_antiga"]
        bio_nova = d["assinatura"]["bio_nova"]
        conta = d.get("conta", {})
        nick = conta.get("nome_conta", "?")
        uid = conta.get("id_conta", "?")
        regiao = conta.get("regiao", "BR")
        data_hoje = datetime.now().strftime("%d/%m/%Y")
        msg = (
            "✅ Bio Alterada com Sucesso!\n\n"
            "👤 Nick: " + str(nick) + "\n"
            "🆔 ID: " + str(uid) + "\n"
            "🌎 Região: " + str(regiao) + "\n\n"
            "📜 Bio Antiga:\n" + bio_antiga + "\n\n"
            "✨ Nova Bio:\n" + bio_nova + "\n\n"
            "🔱 Dono: ༒REBELDE༒VENDAS"
        )
        await update.message.reply_text(msg)
    else:
        await update.message.reply_text("Erro: " + str(data.get("mensagem", "desconhecido")))

async def cadastrar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Uso: /cadastrar <uid_freefire>")
        return
    uid = context.args[0]
    resp = requests.get(f"{BASE_URL}/info-player", params={"key": FRIFAS_KEY, "id": uid})
    try:
        data = resp.json()
    except:
        await update.message.reply_text("API fora do ar!")
        return
    if data.get("success") or data.get("sucesso"):
        d = data["data"][0]["conta"]
        nick = d.get("nome_conta", "?")
        cadastros[update.message.from_user.id] = {"uid": uid, "nick": nick}
        await update.message.reply_text("Cadastro realizado!\n\nNick: " + nick + "\nUID: " + uid)
    else:
        await update.message.reply_text("UID invalido!")

PUSSYBOX_BASE = "https://pussybox.moe"
_PB_HEADERS = {"User-Agent": "Mozilla/5.0"}


def _pb_modo(args):
    for a in args:
        if str(a).lower() in ("visualizer", "visual", "pagina", "página", "player"):
            return "visualizer"
    return "binary"


def _pb_item(body):
    if not isinstance(body, dict):
        return None
    for src in (body, body.get("job") if isinstance(body.get("job"), dict) else None):
        if not isinstance(src, dict):
            continue
        res = src.get("resultado")
        item = res[0] if isinstance(res, list) and res else (res if isinstance(res, dict) else None)
        if isinstance(item, dict) and item.get("url"):
            return item
    return None


def _pb_job_id(body):
    if not isinstance(body, dict):
        return None
    cands = [body]
    res = body.get("resultado")
    if isinstance(res, list) and res and isinstance(res[0], dict):
        cands.append(res[0])
    if isinstance(body.get("job"), dict):
        cands.append(body["job"])
    for c in cands:
        for k in ("job", "jobId", "job_id", "id"):
            v = c.get(k)
            if isinstance(v, (str, int)) and not isinstance(v, bool) and str(v):
                return str(v)
    return None


def _pb_seguir_job(job_id, limite=600):
    import time
    import urllib.parse
    t0 = time.time()
    while time.time() - t0 < limite:
        time.sleep(3)
        try:
            r = requests.get(PUSSYBOX_BASE + "/api/upload/jobs/" + urllib.parse.quote(str(job_id)), headers=_PB_HEADERS, timeout=30)
            body = r.json()
        except Exception:
            continue
        item = _pb_item(body)
        if item:
            return item, None
        if isinstance(body, dict):
            stt = str(body.get("status") or "").upper()
            if body.get("success") is False and stt not in ("", "PENDING", "QUEUED", "PROCESSING", "RUNNING"):
                return None, str(body.get("message") or stt)
    return None, "o PussyBox demorou demais para terminar"


def _pb_url(link, modo):
    r = requests.post(PUSSYBOX_BASE + "/api/upload/url", json={"url": link, "mode": modo, "quality": "ultra"}, headers=_PB_HEADERS, timeout=120)
    print("[PB] url status=" + str(r.status_code) + " body=" + r.text[:300])
    try:
        body = r.json()
    except Exception:
        return None, "resposta inválida do PussyBox (HTTP " + str(r.status_code) + ")"
    item = _pb_item(body)
    if item:
        return item, None
    job = _pb_job_id(body)
    if job and isinstance(body, dict) and body.get("success") is not False:
        return _pb_seguir_job(job)
    return None, str((body.get("message") if isinstance(body, dict) else None) or ("HTTP " + str(r.status_code)))


def _pb_arquivo(path, modo):
    import os
    with open(path, "rb") as f:
        r = requests.post(PUSSYBOX_BASE + "/api/upload/file", data={"mode": modo}, files={"file": (os.path.basename(path), f, (__import__("mimetypes").guess_type(path)[0] or "application/octet-stream"))}, headers=_PB_HEADERS, timeout=(30, 600))
    print("[PB] file status=" + str(r.status_code) + " body=" + r.text[:300])
    try:
        body = r.json()
    except Exception:
        return None, "resposta inválida do PussyBox (HTTP " + str(r.status_code) + ")"
    item = _pb_item(body)
    if item:
        return item, None
    return None, str((body.get("message") if isinstance(body, dict) else None) or ("HTTP " + str(r.status_code)))


def _pb_msg(item, modo):
    from urllib.parse import urljoin
    link = urljoin(PUSSYBOX_BASE + "/", str(item.get("url")))
    nome = str(item.get("name") or "")
    tipo = "página com player" if modo == "visualizer" else "link direto"
    return link, "✅ Pronto!\n\n🔗 " + link + "\n" + ("📦 " + nome + "\n" if nome else "") + "🎞 Tipo: " + tipo


async def upload_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    import os, mimetypes
    import re as _re
    uid_t = str(update.message.from_user.id)
    if uid_t != str(DONO_ID) and uid_t not in PASSE_USUARIOS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    src = update.message.reply_to_message or update.message
    obj = None
    nome = "arquivo"
    for attr in ("document", "video", "audio", "voice", "animation", "video_note"):
        o = getattr(src, attr, None)
        if o is not None:
            obj = o
            nome = getattr(o, "file_name", None) or attr
            break
    if obj is None and getattr(src, "photo", None):
        obj = src.photo[-1]
        nome = "foto.jpg"
    if obj is None:
        await update.message.reply_text("Responda a um vídeo, foto ou arquivo com /upload.\nPara página com player: /upload visualizer")
        return
    if getattr(obj, "file_size", None) and obj.file_size > 20 * 1024 * 1024:
        await update.message.reply_text("❌ O Telegram só deixa o bot baixar arquivos de até 20 MB. Suba pelo site ou use /baixar com um link.")
        return
    modo = _pb_modo(context.args or [])
    st = await update.message.reply_text("⏳ Enviando para o PussyBox...")

    async def _tarefa():
        import asyncio, shutil, tempfile
        d = tempfile.mkdtemp()
        try:
            base, ext = os.path.splitext(nome)
            if not ext:
                ext = mimetypes.guess_extension(getattr(obj, "mime_type", None) or "") or ""
            seguro = (_re.sub(r"[^A-Za-z0-9._-]", "_", base)[:50] or "arquivo") + ext
            path = os.path.join(d, seguro)
            tg = await obj.get_file()
            await tg.download_to_drive(path)
            item, erro = await asyncio.to_thread(_pb_arquivo, path, modo)
            if not item:
                await st.edit_text("❌ O PussyBox recusou: " + str(erro)[:300])
                return
            await st.edit_text(_pb_msg(item, modo)[1])
        except Exception as e:
            print("[PB] upload falhou: " + str(e))
            try:
                await st.edit_text("❌ Falha no upload: " + str(e)[:200])
            except Exception:
                pass
        finally:
            shutil.rmtree(d, ignore_errors=True)

    context.application.create_task(_tarefa())


async def baixar_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid_t = str(update.message.from_user.id)
    if uid_t != str(DONO_ID) and uid_t not in PASSE_USUARIOS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    args = context.args or []
    link = next((a for a in args if a.lower().startswith("http")), None)
    if not link:
        await update.message.reply_text("Uso: /baixar <link do TikTok, Instagram, Kwai, YouTube...>\nPara página com player: /baixar <link> visualizer")
        return
    modo = _pb_modo(args)
    if modo == "binary" and __import__("re").search(r"tiktok|instagram|youtube|youtu\.be|kwai|kw\.ai|twitter|x\.com|threads|facebook|fb\.watch", link, __import__("re").I):
        modo = "visualizer"  # _PB_SOCIAL
    st = await update.message.reply_text("⏳ Baixando pelo PussyBox... pode levar alguns minutos.")

    async def _tarefa():
        import asyncio
        try:
            item, erro = await asyncio.to_thread(_pb_url, link, modo)
            if not item:
                await st.edit_text("❌ O PussyBox recusou: " + str(erro)[:300])
                return
            link_pronto, texto = _pb_msg(item, modo)
            if modo == "visualizer":
                try:
                    if await _pb_botoes(update, context, st, item, texto):
                        return
                except Exception as e:
                    print("[PB] botoes falhou: " + str(e))
            await st.edit_text(texto)
            if modo == "binary":
                try:
                    await update.message.reply_video(link_pronto)
                except Exception as e:
                    print("[PB] reply_video falhou: " + str(e))
        except Exception as e:
            print("[PB] baixar falhou: " + str(e))
            try:
                await st.edit_text("❌ Falha ao baixar: " + str(e)[:200])
            except Exception:
                pass

    context.application.create_task(_tarefa())


_IA_HIST = {}
_IA_ULTIMO = {}
_IA_PROMPT_PADRAO = (
    "Você é o BOT REBELDE VENDAS. Responda curto, direto e factual. PODE responder biografias de famosos incluindo ex-atrizes adultas de forma neutra e informativa, sem detalhes explicitos ou pornográficos. Nunca diga que não pode ajudar."
    "Use SOMENTE estas informações: o site custa 29 reais; revende por 37 a 42; lucro de 8 a 13 por venda; "
    "tem consulta de ID antes de pagar; em 20 minutos libera nick verde, banner, avatar, emblema e 60k seguidores Craftland nível 6. "
    "Se perguntarem algo que não está aqui (forma de pagamento, outro prazo, garantia, reembolso), "
    "diga que vai chamar o atendente e NÃO invente nada."
)


def _ia_liberado(uid_t):
    import os
    if uid_t == str(DONO_ID) or uid_t in PASSE_USUARIOS:
        return True
    ids = [x.strip() for x in os.environ.get("IA_USUARIOS", "").replace(";", ",").replace(" ", ",").split(",")]
    return bool(uid_t) and uid_t in ids


def _ia_chamar(chave, hist):
    import os
    prompt = os.environ.get("IA_PROMPT") or _IA_PROMPT_PADRAO
    modelo = os.environ.get("IA_MODELO") or "openai/gpt-oss-20b"
    r = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": "Bearer " + chave, "Content-Type": "application/json"},
        json={"model": modelo, "messages": [{"role": "system", "content": prompt}] + hist, "max_tokens": 400},
        timeout=40,
    )
    print("[IA] status=" + str(r.status_code))
    try:
        body = r.json()
    except Exception:
        return None, "resposta inválida (HTTP " + str(r.status_code) + ")"
    try:
        return body["choices"][0]["message"]["content"], None
    except Exception:
        msg = ""
        if isinstance(body, dict) and isinstance(body.get("error"), dict):
            msg = str(body["error"].get("message") or "")
        return None, (msg[:200] or "HTTP " + str(r.status_code))


async def ia_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    import os, time, asyncio
    uid_t = str(update.message.from_user.id)
    if not _ia_liberado(uid_t):
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    chave = (os.environ.get("GROQ_KEY") or os.environ.get("GROQ_API_KEY") or "").strip()
    if not chave:
        await update.message.reply_text("⚠️ IA não configurada (falta a variável GROQ_KEY no Render).")
        return
    args = context.args or []
    if len(args) == 1 and args[0].lower() == "limpar":
        _IA_HIST.pop(uid_t, None)
        await update.message.reply_text("🧹 Conversa da IA apagada.")
        return
    texto = " ".join(args).strip()
    if not texto and update.message.reply_to_message and update.message.reply_to_message.text:
        texto = update.message.reply_to_message.text.strip()
    if not texto:
        await update.message.reply_text("Uso: /ia <sua pergunta>\nPara apagar a conversa: /ia limpar")
        return
    agora = time.time()
    if agora - _IA_ULTIMO.get(uid_t, 0) < 5:
        await update.message.reply_text("⏳ Aguarde alguns segundos.")
        return
    _IA_ULTIMO[uid_t] = agora
    h = _IA_HIST.setdefault(uid_t, [])
    h.append({"role": "user", "content": texto[:2000]})
    del h[:-8]
    while h and h[0]["role"] != "user":
        h.pop(0)
    try:
        await update.message.chat.send_action("typing")
    except Exception:
        pass
    try:
        resp, erro = await asyncio.to_thread(_ia_chamar, chave, list(h))
    except Exception as e:
        print("[IA] falhou: " + str(e))
        resp, erro = None, "falha de conexão"
    if not resp:
        h.pop()
        await update.message.reply_text("❌ A IA não respondeu: " + str(erro)[:200])
        return
    h.append({"role": "assistant", "content": resp})
    for i in range(0, len(resp), 4000):
        await update.message.reply_text(resp[i:i + 4000])


_INFO_CACHE = {}


_NOMES_ROUPA = {}
_NOMES_ROUPA_OK = False

async def _carregar_nomes_roupa():
    global _NOMES_ROUPA_OK
    if _NOMES_ROUPA_OK:
        return
    try:
        import os as _o, json as _j
        _pf = _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "nomes_roupas.json")
        if _o.path.exists(_pf):
            with open(_pf, encoding="utf-8") as _f:
                for k, v in _j.load(_f).items():
                    _NOMES_ROUPA[str(k)] = str(v)
    except Exception as e:
        print("[INFO] arquivo nomes:", type(e).__name__)
    try:
        import asyncio as _a
        u = await _a.to_thread(load_usos)
        for k, v in (u.get("nomes_roupas") or {}).items():
            _NOMES_ROUPA[str(k)] = str(v)
        _NOMES_ROUPA_OK = True
    except Exception as e:
        print("[INFO] carregar nomes:", type(e).__name__)

def _nome_roupa(r):
    return _NOMES_ROUPA.get(str(r), str(r))

def _salvar_nomes_roupa(novos):
    try:
        u = load_usos()
        nm = u.get("nomes_roupas") or {}
        nm.update(novos)
        u["nomes_roupas"] = nm
        save_usos(u)
    except Exception as e:
        print("[INFO] salvar nomes:", type(e).__name__)

def _aprender_roupas(roupas):
    novos = {}
    for r in roupas or []:
        if isinstance(r, dict) and r.get("id") and r.get("title"):
            i = str(r["id"]); t = str(r["title"])
            if _NOMES_ROUPA.get(i) != t:
                novos[i] = t
    if novos:
        _NOMES_ROUPA.update(novos)
        import threading
        threading.Thread(target=_salvar_nomes_roupa, args=(novos,), daemon=True).start()

async def info_player(update: Update, context: ContextTypes.DEFAULT_TYPE):
    import re as _re
    if not context.args:
        await update.message.reply_text("Uso: /info <uid>")
        return
    uid = context.args[0].strip()
    if not uid.isdigit():
        await update.message.reply_text("❌ UID inválido. Manda só números.")
        return
    agora = time.time()
    d = None
    em_cache = _INFO_CACHE.get(uid)
    if em_cache and agora - em_cache[0] < 300:
        d = em_cache[1]
    api_caiu = False
    if d is None:
        import asyncio as _aio
        for _t in range(3):
            try:
                resp = requests.get(
                    "https://freefireapis.lat/GetPlayer",
                    params={"uid": uid, "region": "BR", "formatar": "true", "images": "true", "forceRefresh": "true" if _t == 0 else "false"},
                    timeout=30,
                )
                data = resp.json()
                d = data.get("result") if isinstance(data, dict) and data.get("success") else None
                if d:
                    api_caiu = False
                    break
                print("[INFO] tentativa", _t + 1, "falhou:", str(data)[:200])
                if isinstance(data, dict) and data.get("error") == "ACCOUNTS_EMPTY":
                    api_caiu = True
            except Exception as _e:
                print("[INFO] erro API:", _e)
                api_caiu = True
            await _aio.sleep(1.5)
        if d:
            _INFO_CACHE[uid] = (agora, d)
            if len(_INFO_CACHE) > 300:
                for k in sorted(_INFO_CACHE, key=lambda x: _INFO_CACHE[x][0])[:100]:
                    _INFO_CACHE.pop(k, None)
    if not d:
        try:
            rb = requests.get(f"https://passe.soyxapasse.com.br/api/v1/consultar/{uid}", params={"token": PASSE_API_TOKEN}, timeout=30)
            jb = rb.json()
        except Exception:
            jb = {}
        if isinstance(jb, dict) and jb.get("success"):
            # _RESERVA_FULL2
            def _ts(x):
                try:
                    t = __import__("datetime").datetime.strptime(str(x)[:19], "%Y-%m-%dT%H:%M:%S") - __import__("datetime").timedelta(hours=3)
                    return t.strftime("%d/%m/%Y às %H:%M:%S")
                except Exception:
                    return "?"
            _pt = jb.get("pet") or {}
            _bio = _re.sub(r"\[[0-9A-Fa-f]{6}\]|\[/?[A-Za-z]\]", "", str(jb.get("assinatura") or "Sem bio")).strip()[:300] or "Sem bio"
            _rp = jb.get("roupas") or []
            await _carregar_nomes_roupa()
            print("[INFO-RESERVA] chaves:", list(jb.keys()))
            if len(context.args) > 1 and eh_dono(update.message.from_user.id):
                await update.message.reply_text("🔎 Campos da reserva: " + ", ".join(str(k) for k in jb.keys())[:3500])
            _m = "📊 INFORMAÇÕES DO JOGADOR\n\n"
            _m += f"👤 Nick: {jb.get('nickname', '?')}\n"
            _m += f"🆔 ID: {jb.get('player_id') or uid}\n"
            _m += f"📈 Level: {jb.get('level', '?')}\n"
            _m += f"🌍 Região: {jb.get('regiao', '?')}\n"
            _m += f"🏆 Rank: {jb.get('rank', '?')}\n"
            _m += f"👍 Curtidas: {jb.get('curtidas', '?')}\n"
            _m += "💎 Passe Elite: " + ("Sim" if jb.get('passe_elite') else "Não") + "\n"
            if jb.get('clan'):
                _m += f"🛡️ Clã: {jb.get('clan')} (nv {jb.get('clan_level', '?')}, {jb.get('clan_membros', '?')} membros)\n"
            if _pt.get('nome'):
                _m += f"🐾 Pet: {_pt.get('nome')} (nv {_pt.get('level', '?')})\n"
            if _rp:
                _m += "👕 Roupas: " + ", ".join(_nome_roupa(r) for r in _rp) + "\n"
            _m += f"\n📅 Criado em: {_ts(jb.get('conta_criada'))}\n"
            _m += f"🕐 Último login: {_ts(jb.get('ultimo_login'))}\n\n"
            _m += f"📝 Bio: {_bio}"
            await update.message.reply_text(_m[:4000])
            return
        await update.message.reply_text("API fora do ar!" if api_caiu else "UID inválido!")
        return
    basic = d.get("basicInfo") or {}
    social = d.get("socialInfo") or {}
    credito = d.get("creditScoreInfo") or {}
    pet = d.get("petInfo") or {}
    roupas = (d.get("inventory") or {}).get("clothes") or []
    try:
        await _carregar_nomes_roupa()
        _aprender_roupas(roupas)
    except Exception as _e:
        print("[INFO] aprender roupas:", _e)
    bio = _re.sub(r"\[[0-9A-Fa-f]{6}\]|\[/?[A-Za-z]\]", "", str(social.get("signature") or "Sem bio")).strip() or "Sem bio"
    msg = (
        "📊 INFORMAÇÕES DO JOGADOR\n\n"
        "👤 Nick: " + str(basic.get("nickname", "?")) + "\n"
        "🆔 ID: " + str(basic.get("accountId", uid)) + "\n"
        "📈 Level: " + str(basic.get("level", "?")) + " (Prime " + str(basic.get("primeLevel", "?")) + ")\n"
        "⭐ XP: " + str(basic.get("exp", "?")) + " (" + str((basic.get("xpInfo") or {}).get("rate", "?")) + "% p/ próximo nível)\n"
        "👍 Curtidas: " + str(basic.get("liked", "?")) + "\n"
        "🌍 Região: " + str(basic.get("region", "?")) + "\n"
        "🎮 Versão do jogo: " + str(basic.get("releaseVersion", "?")) + "\n\n"
        "🏆 Rank BR: " + str(basic.get("rank", "?")) + " (" + str(basic.get("rankingPoints", "?")) + " pts)\n"
        "🎖 Rank CS: " + str(basic.get("csRank", "?")) + " (" + str(basic.get("csRankingPoints", "?")) + " pts)\n"
        "🥇 Maior rank: BR " + str(basic.get("maxRank", "?")) + " | CS " + str(basic.get("csMaxRank", "?")) + "\n"
        "🏅 Badges: " + str(basic.get("badgeCnt", "?")) + "\n"
        "💎 Passe Elite: " + ("Sim" if basic.get("hasElitePass") else "Não") + "\n"
        "⭐ Credibilidade: " + str(credito.get("creditScore", "?")) + "\n"
        "🧍 Personagem: " + str((d.get("inventory") or {}).get("characterName", "?")) + "\n"
        "🐾 Pet: " + str(pet.get("name", "?")) + " (nv " + str(pet.get("level", "?")) + ")\n"
        "👕 Roupas: " + (", ".join(str(r.get("title", "?")) for r in roupas if isinstance(r, dict)) or "nenhuma") + "\n\n"
        "📅 Criado em: " + str(basic.get("createAt", "?")) + "\n"
        "🕐 Último login: " + str(basic.get("lastLoginAt", "?")) + "\n\n"
        "📝 Bio: " + bio
    )
    from telegram import InputMediaPhoto
    fotos = [u for u in ((d.get("profileCard") or {}).get("png"), (d.get("clothesCard") or {}).get("png")) if u]
    try:
        if len(fotos) > 1:
            await update.message.reply_media_group([InputMediaPhoto(u) for u in fotos])
        elif fotos:
            await update.message.reply_photo(fotos[0])
    except Exception as e:
        print(f"[INFO] fotos falharam: {e}")
    await update.message.reply_text(msg[:4000])


async def historicopasse_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid_t = str(update.message.from_user.id)
    if uid_t != str(DONO_ID) and uid_t not in PASSE_USUARIOS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    args = [a.strip() for a in (context.args or [])]
    if not args or not args[0].isdigit():
        await update.message.reply_text("Uso: /historicopasse <uid> [nomes]")
        return
    uid = args[0]
    com_nomes = len(args) > 1 and args[1].lower() in ("nomes", "nome", "lista")
    try:
        resp = requests.get("https://freefireapis.lat/history-passe", params={"uid": uid, "region": "BR"}, timeout=30)
        data = resp.json()
    except Exception:
        await update.message.reply_text("API fora do ar!")
        return
    d = data.get("result") if isinstance(data, dict) and data.get("success") else None
    if not d:
        await update.message.reply_text("UID inválido!")
        return
    hist = [x for x in (d.get("historyEpInfo") or []) if isinstance(x, dict)]
    elite = []
    for x in hist:
        if not x.get("hasElitePass"):
            continue
        try:
            ev = int(x.get("PassEvent"))
        except Exception:
            continue
        try:
            nv = int(x.get("PassLevel") or 0)
        except Exception:
            nv = 0
        elite.append((ev, nv, str(x.get("PassNamePtBr") or x.get("PassNameEn") or "?")))
    elite.sort()

    def _faixas(nums):
        nums = sorted(set(nums))
        out = []
        a = 0
        while a < len(nums):
            b = a
            while b + 1 < len(nums) and nums[b + 1] == nums[b] + 1:
                b += 1
            out.append("#" + str(nums[a]) if a == b else "#" + str(nums[a]) + "-#" + str(nums[b]))
            a = b + 1
        return ", ".join(out)

    cab = (
        "🎟 HISTÓRICO DE PASSES BOOYAH\n\n"
        "👤 Nick: " + str(d.get("Nickname", "?")) + "\n"
        "🆔 UID: " + str(d.get("UID", uid)) + "\n"
        "📈 Level: " + str(d.get("Level", "?")) + " (Prime " + str(d.get("PrimeLevel", "?")) + ")\n"
        "💎 Passes com Elite: " + str(len(elite)) + " de " + str(len(hist)) + "\n"
    )
    linhas = []
    if com_nomes:
        for ev, nv, nome in elite:
            linhas.append("#" + str(ev) + " " + nome + " - " + ("nv " + str(nv) if nv > 0 else "Elite"))
    else:
        por_nivel = {}
        for ev, nv, nome in elite:
            por_nivel.setdefault(nv, []).append(ev)
        for nv in sorted((k for k in por_nivel if k > 0), reverse=True):
            linhas.append("⭐ nv " + str(nv) + ": " + _faixas(por_nivel[nv]))
        if 0 in por_nivel:
            linhas.append("🎫 Elite (nível não informado pela API): " + _faixas(por_nivel[0]))
        linhas.append("")
        linhas.append("Use /historicopasse " + uid + " nomes para ver a lista com os nomes.")
    partes = []
    atual = cab + "\n"
    for l in linhas:
        if len(atual) + len(l) + 1 > 3900:
            partes.append(atual)
            atual = l
        else:
            atual += l + "\n"
    partes.append(atual)
    for parte in partes:
        await update.message.reply_text(parte)


def _nick_de_qualquer_fonte(uid):  # _NICK_FONTES
    uid = str(uid)
    try:
        c = _INFO_CACHE.get(uid)
        if c and isinstance(c[1], dict):
            n = (c[1].get("basicInfo") or {}).get("nickname")
            if n:
                return str(n)
    except Exception:
        pass
    try:
        r = requests.get("https://freefireapis.lat/GetPlayer",
                         params={"uid": uid, "region": "BR", "formatar": "true", "images": "true", "forceRefresh": "true"},
                         timeout=20)
        j = r.json()
        d = j.get("result") if isinstance(j, dict) and j.get("success") else None
        n = (d or {}).get("basicInfo", {}).get("nickname")
        if n:
            return str(n)
    except Exception as e:
        print("[NICK] freefireapis falhou: " + type(e).__name__)
    try:
        r = requests.get(f"https://passe.soyxapasse.com.br/api/v1/consultar/{uid}", params={"token": PASSE_API_TOKEN}, timeout=20)
        j = r.json()
        if isinstance(j, dict) and j.get("success") and j.get("nickname"):
            return str(j["nickname"])
    except Exception as e:
        print("[NICK] soyxa falhou: " + type(e).__name__)
    return None


async def start_autolike(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not eh_dono(update.message.from_user.id) and update.message.from_user.id not in USUARIOS_AUTO:
        await update.message.reply_text("⚠️ VOCÊ NÃO TEM PERMISSÃO PRA USA OS COMANDOS DO BOT\n\nCOMPRE O PLANO PRA PODE USAR TODOS OS COMANDOS DO BOT 🔥\n\n✅️ ENTRE EM CONTATO COM O DONO (82) 98863-1900 WHATSAPP\nE ADQUIRA JÁ SEU PLANO MENSAL OU SEMANAL")
        return
    if not context.args:
        await update.message.reply_text("Uso: /autolike <uid> <dias>\n\nExemplo: /autolike 123456789 30")
        return
    global uids_auto
    uid = context.args[0]
    dias = int(context.args[1]) if len(context.args) > 1 else 30
    uids_auto = load_auto()
    uids_auto[uid] = {"chat_id": update.message.chat_id, "dias_restantes": dias, "criado_em": datetime.now().strftime("%Y-%m-%d")}
    ok_salvo = save_auto(uids_auto)
    if not ok_salvo:
        uids_auto = load_auto()
        uids_auto[uid] = {"chat_id": update.message.chat_id, "dias_restantes": dias, "criado_em": datetime.now().strftime("%Y-%m-%d")}
        ok_salvo = save_auto(uids_auto)
    if not ok_salvo:
        await update.message.reply_text("\u26a0\ufe0f Erro ao salvar o autolike, tente novamente em alguns segundos.")
        return
    resultado = enviar_like(uid, region="BR")
    nick = resultado.get("nickname") or uid
    if str(nick) == str(uid):
        _n = await __import__("asyncio").to_thread(_nick_de_qualquer_fonte, uid)
        if _n:
            nick = _n
            try:
                uids_auto[uid]["nick"] = nick
                await __import__("asyncio").to_thread(save_auto, uids_auto)
            except Exception as _e:
                print("[NICK] salvar falhou: " + type(_e).__name__)
    if resultado.get("sucesso"):
        try:
            _h = (datetime.utcnow() - timedelta(hours=3)).strftime("%d/%m/%Y")
            _inf = uids_auto.get(uid) or {}
            _hist = _inf.get("historico", {})
            _hist[_h] = _hist.get(_h, 0) + int(resultado.get("likes_enviados", 0) or 0)
            _inf["historico"] = _hist
            if resultado.get("likes_antes") is not None:
                _inf["likes_antes"] = resultado.get("likes_antes")
            if resultado.get("likes_depois") is not None:
                _inf["likes_depois"] = resultado.get("likes_depois")
            uids_auto[uid] = _inf
            await __import__("asyncio").to_thread(save_auto, uids_auto)
        except Exception as _e:
            print("[AUTOLIKE] gravar imediato falhou: " + type(_e).__name__)
        msg2 = (
            f"✅ Auto like ativado!\n👤 Nick: {nick}\n🆔 UID: {uid}\n📅 Dias contratados: {dias}\n✨ Enviando todos os dias. 👍\n\n"
            f"🎯 PRIMEIRO ENVIO IMEDIATO\n📈 Antes: {resultado['likes_antes']} -> 🚀 Depois: {resultado['likes_depois']}"
        )
        await update.message.reply_text(msg2)
    else:
        await update.message.reply_text(
            f"✅ Auto like ativado!\n👤 Nick: {nick}\n🆔 UID: {uid}\n📅 Dias contratados: {dias}\n✨ Enviando todos os dias. 👍\n\n"
            f"⚠️ Primeiro envio imediato falhou: " + str(resultado.get("erro", "erro desconhecido")) +
            "\n\nO autolike continua ativo e tentará no próximo ciclo."
        )
_AUTODISP_ATIVO = False


async def autodisparar_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):  # _AUTODISPARAR
    global _AUTODISP_ATIVO
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    if _AUTODISP_ATIVO:
        await update.message.reply_text("⏳ Já tem um disparo em andamento. Aguarde terminar.")
        return
    lista = [u for u, i in load_auto().items() if not (isinstance(i, dict) and i.get("expirado"))]
    if not lista:
        await update.message.reply_text("Nenhum UID ativo no auto-like.")
        return
    _AUTODISP_ATIVO = True
    st = await update.message.reply_text("🚀 Disparando para " + str(len(lista)) + " UIDs...")
    chat = update.message.chat_id
    bot = context.bot

    async def _tarefa():
        global _AUTODISP_ATIVO
        ok, ja, falha = [], [], []
        try:
            for n, uid in enumerate(lista, 1):
                try:
                    r = await asyncio.to_thread(enviar_like, uid, "BR")
                    if not isinstance(r, dict):
                        r = {}
                    nick = r.get("nickname")
                    if not nick:
                        nick = await asyncio.to_thread(_nick_de_qualquer_fonte, uid) or uid
                    nome = str(nick) + " (" + str(uid) + ")"
                    if r.get("sucesso"):
                        ok.append(nome + " +" + str(r.get("likes_enviados", "?")))
                    elif "ja_enviado" in str(r.get("erro", "")):
                        ja.append(nome)
                    else:
                        falha.append(nome + " - " + str(r.get("erro", "erro"))[:40])
                except Exception as e:
                    print("[AUTODISPARAR] " + str(uid) + " falhou: " + type(e).__name__)
                    falha.append(str(uid) + " - " + type(e).__name__)
                if n % 5 == 0:
                    try:
                        await st.edit_text("🚀 Disparando... " + str(n) + "/" + str(len(lista)))
                    except Exception:
                        pass
                await asyncio.sleep(2)
            linhas = ["✅ AUTODISPARAR CONCLUÍDO", "",
                      "Enviados: " + str(len(ok)) + " | Já enviado hoje: " + str(len(ja)) + " | Falhas: " + str(len(falha)), ""]
            if ok:
                linhas += ["✅ Enviados:"] + ["• " + x for x in ok] + [""]
            if ja:
                linhas += ["🔁 Já enviado:"] + ["• " + x for x in ja] + [""]
            if falha:
                linhas += ["❌ Falhas:"] + ["• " + x for x in falha]
            texto = "\n".join(linhas)
            for i in range(0, len(texto), 3900):
                await bot.send_message(chat_id=chat, text=texto[i:i + 3900])
        except Exception as e:
            print("[AUTODISPARAR] erro geral: " + type(e).__name__)
            try:
                await bot.send_message(chat_id=chat, text="❌ Disparo interrompido: " + type(e).__name__)
            except Exception:
                pass
        finally:
            _AUTODISP_ATIVO = False

    context.application.create_task(_tarefa())


async def stop_autolike(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Uso: /stopauto <uid>")
        return
    global uids_auto
    uid = context.args[0]
    uids_auto = load_auto()
    uids_auto.pop(uid, None)
    ok_salvo = save_auto(uids_auto)
    if not ok_salvo:
        uids_auto = load_auto()
        uids_auto.pop(uid, None)
        ok_salvo = save_auto(uids_auto)
    if not ok_salvo:
        await update.message.reply_text("\u26a0\ufe0f Erro ao remover o autolike, tente novamente em alguns segundos.")
        return
    await update.message.reply_text("\U0001F4F1 AUTOLIKE REMOVIDO\n\n\U0001F194 UID: " + str(uid) + "\n\U0001F6AB Auto like desativado.")

async def grupos_expirados_loop(app):
    while True:
        try:
            grupos = load_grupos_autorizados()
            agora = datetime.utcnow() - timedelta(hours=3)
            mudou = False
            for gid, info in list(grupos.items()):
                if str(gid) == str(GRUPO_PRINCIPAL):
                    continue
                exp = info.get("expira_em") if isinstance(info, dict) else None
                if not exp:
                    continue
                try:
                    data_exp = datetime.strptime(exp, "%d/%m/%Y")
                except Exception:
                    continue
                if agora > data_exp:
                    grupos.pop(gid, None)
                    mudou = True
                    try:
                        await app.bot.send_message(int(gid), "⏰ A autorização deste grupo expirou.")
                    except Exception:
                        pass
                    try:
                        await app.bot.leave_chat(int(gid))
                    except Exception as e:
                        print(f"[GRUPOS LOOP] Erro ao sair do grupo {gid}: {e}")
            if mudou:
                save_grupos_autorizados(grupos)
        except Exception as e:
            print(f"[GRUPOS LOOP] Erro: {e}")
        await asyncio.sleep(3600)

async def autolike_loop(app):
    import traceback
    while True:
        try:
            await _autolike_loop_inner(app)
        except Exception:
            print("[AUTOLIKE LOOP] CRASH, reiniciando em 60s:\n" + traceback.format_exc())
            await asyncio.sleep(60)

async def _autolike_loop_inner(app):
    global uids_auto
    while True:
        uids_auto = load_auto()
        agora_limpeza = datetime.utcnow()
        for uid_lx in list(uids_auto.keys()):
            info_lx = uids_auto[uid_lx]
            if isinstance(info_lx, dict) and info_lx.get("expirado") and info_lx.get("expirado_em"):
                try:
                    exp_dt = datetime.fromisoformat(info_lx["expirado_em"])
                    if (agora_limpeza - exp_dt).total_seconds() >= 86400:
                        uids_auto.pop(uid_lx, None)
                except Exception:
                    pass
        save_auto(uids_auto)
        print(f"[AUTOLIKE LOOP] Ciclo iniciado as {datetime.utcnow()} UTC, total UIDs: {len(uids_auto)}")
        for uid, info in list(uids_auto.items()):
            chat_id = info["chat_id"] if isinstance(info, dict) else info
            if isinstance(info, dict):
                if info.get("dias_restantes", 1) <= 0 and not info.get("expirado"):
                    info["expirado"] = True
                    info["expirado_em"] = datetime.utcnow().isoformat()
                    uids_auto[uid] = info
                    save_auto(uids_auto)
                    try:
                        await app.bot.send_message(chat_id=chat_id, text=f"⏰ Auto-like do UID {uid} expirou e foi finalizado!")
                    except:
                        pass
                    continue

            if isinstance(info, dict) and info.get("expirado"):
                continue

            agora_hist_check = datetime.utcnow() - timedelta(hours=3)
            data_hoje = agora_hist_check.strftime("%d/%m/%Y")
            if isinstance(info, dict) and info.get("ultimo_envio_data") == data_hoje:
                continue

            try:
                resultado = enviar_like(uid, region="BR")
                print(f"[AUTOLIKE DEBUG] UID {uid} -> {resultado}")
                if resultado.get("sucesso"):
                    msg = (
                        f"✅ AUTO LIKE ENVIADO\n\n"
                        f"| 👤 Jogador: " + str(resultado.get("nickname", "?")) + "\n"
                        f"| 🆔 UID: " + str(resultado.get("uid", "?")) + "\n"
                        f"| 🌎 Região: " + str(resultado.get("regiao", "?")) + "\n"
                        f"| 📈 Likes antes: " + str(resultado.get("likes_antes", "?")) + "\n"
                        f"| 🚀 Enviados agora: " + str(resultado.get("likes_enviados", 0)) + "\n"
                        f"| ✅ Likes Depois: " + str(resultado.get("likes_depois", "?")) + "\n\n"
                        f"🔱 Dono: ༔REBELDE༔VENDAS"
                    )
                    try:
                        await app.bot.send_message(chat_id=chat_id, text=msg)
                    except Exception as e_msg:
                        print(f"[AUTOLIKE LOOP] Falha ao notificar UID {uid} (like ja registrado): {e_msg}")
                    if isinstance(info, dict):
                        info["dias_restantes"] = info.get("dias_restantes", 1) - 1
                        agora_hist = datetime.utcnow() - timedelta(hours=3)
                        data_hist = agora_hist.strftime("%d/%m/%Y")
                        historico = info.get("historico", {})
                        historico[data_hist] = historico.get(data_hist, 0) + resultado.get("likes_enviados", 0)
                        info["historico"] = historico
                        info["ultimo_envio_data"] = data_hist
                        uids_auto[uid] = info
                        if resultado.get("likes_antes") is not None and "likes_antes" not in info:
                            info["likes_antes"] = resultado.get("likes_antes")
                        if resultado.get("likes_depois") is not None:
                            info["likes_depois"] = resultado.get("likes_depois")
                        if resultado.get("nickname") and str(resultado.get("nickname")).strip() != str(uid):
                            info["nick"] = str(resultado.get("nickname")).strip()
                        uids_auto[uid] = info
                        save_auto(uids_auto)
            except Exception as e:
                print(f"[AUTOLIKE LOOP] Erro ao processar UID {uid}: {e}")

        uids_auto_site = load_auto_site()
        agora_limpeza_site = datetime.utcnow()
        for uid_lx in list(uids_auto_site.keys()):
            info_lx = uids_auto_site[uid_lx]
            if isinstance(info_lx, dict) and info_lx.get("expirado") and info_lx.get("expirado_em"):
                try:
                    exp_dt = datetime.fromisoformat(info_lx["expirado_em"])
                    if (agora_limpeza_site - exp_dt).total_seconds() >= 86400:
                        uids_auto_site.pop(uid_lx, None)
                except Exception:
                    pass
        save_auto_site(uids_auto_site)
        print(f"[AUTOLIKE SITE LOOP] Ciclo iniciado as {datetime.utcnow()} UTC, total UIDs site: {len(uids_auto_site)}")
        for uid, info in list(uids_auto_site.items()):
            chat_id = info["chat_id"] if isinstance(info, dict) else info
            if isinstance(info, dict):
                if info.get("expirado"):
                    continue
                if info.get("dias_restantes", 1) <= 0:
                    info["expirado"] = True
                    info["expirado_em"] = datetime.utcnow().isoformat()
                    uids_auto_site[uid] = info
                    save_auto_site(uids_auto_site)
                    if chat_id:
                        try:
                            await app.bot.send_message(chat_id=chat_id, text=f"⏰ Auto-like do UID {uid} expirou e foi finalizado!")
                        except:
                            pass
                    continue

            agora_hist_check_site = datetime.utcnow() - timedelta(hours=3)
            data_hoje_site = agora_hist_check_site.strftime("%d/%m/%Y")
            if isinstance(info, dict) and info.get("ultimo_envio_data") == data_hoje_site:
                continue

            agora_br_check = datetime.utcnow() - timedelta(hours=3)
            if agora_br_check.hour < 13 or (agora_br_check.hour == 13 and agora_br_check.minute < 1):
                continue

            try:
                resultado = enviar_like(uid, region="BR")
                if resultado.get("sucesso"):
                    if isinstance(info, dict):
                        info["dias_restantes"] = info.get("dias_restantes", 1) - 1
                        agora_hist_site = datetime.utcnow() - timedelta(hours=3)
                        data_hist_site = agora_hist_site.strftime("%d/%m/%Y")
                        historico_site = info.get("historico", {})
                        historico_site[data_hist_site] = historico_site.get(data_hist_site, 0) + resultado.get("likes_enviados", 0)
                        info["historico"] = historico_site
                        info["ultimo_envio_data"] = data_hist_site
                        if resultado.get("likes_antes") is not None and "likes_antes" not in info:
                            info["likes_antes"] = resultado.get("likes_antes")
                        if resultado.get("likes_depois") is not None:
                            info["likes_depois"] = resultado.get("likes_depois")
                        if resultado.get("nickname") and str(resultado.get("nickname")).strip() != str(uid):
                            info["nick"] = str(resultado.get("nickname")).strip()
                        uids_auto_site[uid] = info
                        save_auto_site(uids_auto_site)
                    if chat_id:
                        msg = (
                            f"✅ AUTO LIKE ENVIADO (SITE)\n\n"
                            f"| 👤 Jogador: " + str(resultado.get("nickname", "?")) + "\n"
                            f"| 🆔 UID: " + str(resultado.get("uid", "?")) + "\n"
                            f"| 🌍 Região: " + str(resultado.get("regiao", "?")) + "\n"
                            f"| 📈 Likes antes: " + str(resultado.get("likes_antes", "?")) + "\n"
                            f"| 🚀 Enviados agora: " + str(resultado.get("likes_enviados", 0)) + "\n"
                            f"| ✅ Likes Depois: " + str(resultado.get("likes_depois", "?")) + "\n\n"
                            f"༒ Dono: ༒REBELDE༒VENDAS"
                        )
                        try:
                            await app.bot.send_message(chat_id=chat_id, text=msg)
                        except:
                            pass
            except Exception as e:
                print(f"[AUTOLIKE SITE LOOP] Erro ao processar UID {uid}: {e}")
        agora_utc = datetime.utcnow()
        agora_br = agora_utc - timedelta(hours=3)
        proximo = agora_br.replace(hour=13, minute=1, second=0, microsecond=0)
        if agora_br >= proximo:
            proximo = proximo + timedelta(days=1)
        segundos_ate_proximo = (proximo - agora_br).total_seconds()
        await asyncio.sleep(segundos_ate_proximo)

async def addlikes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ VOCÊ NÃO TEM PERMISSÃO PRA USA OS COMANDOS DO BOT\n\nCOMPRE O PLANO PRA PODE USAR TODOS OS COMANDOS DO BOT 🔥\n\n✅️ ENTRE EM CONTATO COM O DONO (82) 98863-1900 WHATSAPP\nE ADQUIRA JÁ SEU PLANO MENSAL OU SEMANAL")
        return
    if not context.args:
        await update.message.reply_text("Uso: /addlikes <id_telegram>")
        return
    USUARIOS_LIKES.add(int(context.args[0]))
    await update.message.reply_text("Usuario " + context.args[0] + " pode usar /like agora!")

async def removelikes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ VOCÊ NÃO TEM PERMISSÃO PRA USA OS COMANDOS DO BOT\n\nCOMPRE O PLANO PRA PODE USAR TODOS OS COMANDOS DO BOT 🔥\n\n✅️ ENTRE EM CONTATO COM O DONO (82) 98863-1900 WHATSAPP\nE ADQUIRA JÁ SEU PLANO MENSAL OU SEMANAL")
        return
    if not context.args:
        await update.message.reply_text("Uso: /removelikes <id_telegram>")
        return
    USUARIOS_LIKES.discard(int(context.args[0]))
    await update.message.reply_text("Usuario " + context.args[0] + " removido!")

async def addautolike(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ VOCÊ NÃO TEM PERMISSÃO PRA USA OS COMANDOS DO BOT\n\nCOMPRE O PLANO PRA PODE USAR TODOS OS COMANDOS DO BOT 🔥\n\n✅️ ENTRE EM CONTATO COM O DONO (82) 98863-1900 WHATSAPP\nE ADQUIRA JÁ SEU PLANO MENSAL OU SEMANAL")
        return
    if not context.args:
        await update.message.reply_text("Uso: /addautolike <id_telegram>")
        return
    tid = int(context.args[0])
    USUARIOS_AUTO.add(tid)
    if tid in cadastros:
        nick = cadastros[tid]["nick"]
        uid = cadastros[tid]["uid"]
        msg = "AUTO LIKE ATIVADO\n\nID Telegram: " + str(tid) + "\nNick: " + nick + "\nUID: " + uid
    else:
        msg = "AUTO LIKE ATIVADO\n\nID Telegram: " + str(tid) + "\n(Usuario nao cadastrado)"
    await update.message.reply_text(msg)

async def removeautolike(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ VOCÊ NÃO TEM PERMISSÃO PRA USA OS COMANDOS DO BOT\n\nCOMPRE O PLANO PRA PODE USAR TODOS OS COMANDOS DO BOT 🔥\n\n✅️ ENTRE EM CONTATO COM O DONO (82) 98863-1900 WHATSAPP\nE ADQUIRA JÁ SEU PLANO MENSAL OU SEMANAL")
        return
    if not context.args:
        await update.message.reply_text("Uso: /removeautolike <id_telegram>")
        return
    USUARIOS_AUTO.discard(int(context.args[0]))
    await update.message.reply_text("🗑️ AUTOLIKE REMOVIDO\n\n🆔 UID: " + str(context.args[0]) + "\n🚫 Auto like desativado.")

async def addbio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ VOCÊ NÃO TEM PERMISSÃO PRA USA OS COMANDOS DO BOT\n\nCOMPRE O PLANO PRA PODE USAR TODOS OS COMANDOS DO BOT 🔥\n\n✅️ ENTRE EM CONTATO COM O DONO (82) 98863-1900 WHATSAPP\nE ADQUIRA JÁ SEU PLANO MENSAL OU SEMANAL")
        return
    if not context.args:
        await update.message.reply_text("Uso: /addbio <id_telegram>")
        return
    USUARIOS_BIO.add(int(context.args[0]))
    save_bio_usuarios()
    await update.message.reply_text("Usuario " + context.args[0] + " pode usar /bio agora!")

async def removebio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ VOCÊ NÃO TEM PERMISSÃO PRA USA OS COMANDOS DO BOT\n\nCOMPRE O PLANO PRA PODE USAR TODOS OS COMANDOS DO BOT 🔥\n\n✅️ ENTRE EM CONTATO COM O DONO (82) 98863-1900 WHATSAPP\nE ADQUIRA JÁ SEU PLANO MENSAL OU SEMANAL")
        return
    if not context.args:
        await update.message.reply_text("Uso: /removebio <id_telegram>")
        return
    USUARIOS_BIO.discard(int(context.args[0]))
    save_bio_usuarios()
    await update.message.reply_text("Usuario " + context.args[0] + " removido!")

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await mostrar_pagina_menu(update, context, 1)

async def mostrar_pagina_menu(update, context, pagina):
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    paginas = {
        1: {
            "titulo": "📋 *Menu — Página 1/3*\n👤 *Comandos do Usuário:*",
            "botoes": [
                ("👍 /like", "cmd_likes"),
                ("🔄 /autolike", "cmd_autolike"),
                ("⏹ /stopauto", "cmd_stopauto"),
                ("📝 /bio", "cmd_bio"),
                ("🎁 /token", "cmd_token"),
                ("📋 /cadastrar", "cmd_cadastrar"),
                ("📊 /info", "cmd_info"),
                ("🆔 /meuid", "cmd_meuid"),
                ("📈 /meususos", "cmd_meususos"),
                ("💰 /tabela", "cmd_tabela"),
                ("➕ /addlikes", "cmd_addlikes"),
                ("➖ /removelikes", "cmd_removelikes"),
                ("📋 /listautolike", "cmd_listautolike"),
                ("🎁 /passe", "cmd_passe"),
                ("🔍 /consultarpasse", "cmd_consultarpasse"),
                ("📅 /agendar", "cmd_agendar"),
                ("📋 /listagenda", "cmd_listagenda"),
                ("📦 /estoque", "cmd_estoque"),
                ("💰 /saldo", "cmd_saldo"),
                ("🧑 /personagem", "cmd_personagem"),
                ("👕 /traje", "cmd_traje"),
                ("🎭 /emote", "cmd_emote"),
                ("🎟️ /codiguin", "cmd_codiguin"),
            ]
        },
        2: {
            "titulo": "📋 *Menu — Página 2/3*\n👑 *Comandos Admin:*",
            "botoes": [
                ("➕ /addvip", "cmd_addvip"),
                ("➖ /removevip", "cmd_removevip"),
                ("🔄 /addautolike", "cmd_addautolike"),
                ("⚠️ /removeautolike", "cmd_removeautolike"),
                ("🚫 /ban", "cmd_ban"),
                ("✅ /unban", "cmd_unban"),
                ("🔇 /mute", "cmd_mute"),
                ("🔊 /unmute", "cmd_unmute"),
                ("📌 /pin", "cmd_pin"),
                ("📍 /unpin", "cmd_unpin"),
                ("🔒 /fechgrupo", "cmd_fechgrupo"),
                ("🔓 /abrgrupo", "cmd_abrgrupo"),
                ("➕ /addgrupo", "cmd_addgrupo"),
                ("➖ /removergrupo", "cmd_removergrupo"),
                ("🔑 /liberacesso", "cmd_liberacesso"),
                ("🚷 /removeracesso", "cmd_removeracesso"),
                ("🎁 /addpasse", "cmd_addpasse"),
                ("🚫 /removepasse", "cmd_removepasse"),
                ("⬆️/promove", "cmd_promove"),
                ("⬇️/rebaixa", "cmd_rebaixa"),
                ("📋 /listvip", "cmd_listvip"),
                ("🔍 /checkgrupo", "cmd_checkgrupo"),
                ("🆔 /idgrupo", "cmd_idgrupo"),
                ("📋 /listliberados", "cmd_listliberados"),
                ("💎 /like2k", "cmd_like2k"),
                ("➕ /addlike2k", "cmd_addlike2k"),
                ("➖ /removerlike2k", "cmd_removerlike2k"),
            ]
        },
        3: {
            "titulo": "📋 *Menu — Página 3/3*\n⚙️ *Comandos Extras:*",
            "botoes": [
                ("🤖 /ia", "cmd_ia"),
                ("🎵 /ytmp3", "cmd_ytmp3"),
                ("📈 /stats", "cmd_stats"),
                ("📊 /usosgeral", "cmd_usosgeral"),
                ("🗑️ /removebio", "cmd_removebio"),
                ("🎬 /ytmp4", "cmd_ytmp4"),
                ("📄 /desc", "cmd_desc"),
                ("ℹ️ /infoopen", "cmd_infoopen"),
                ("🔗 /link", "cmd_link"),
                ("🔇 /listamute", "cmd_listamute"),
                ("📊 /resumoautolike", "cmd_resumoautolike"),
                ("🏷️ /title", "cmd_title"),
                ("📅 /usohoje", "cmd_usohoje"),
                    ("💰 /vendas", "cmd_vendas"),
            ]
        }
    }
    p = paginas[pagina]
    keyboard = []
    botoes = p["botoes"]
    for j in range(0, len(botoes), 2):
        row = [InlineKeyboardButton(botoes[j][0], callback_data=botoes[j][1])]
        if j+1 < len(botoes):
            row.append(InlineKeyboardButton(botoes[j+1][0], callback_data=botoes[j+1][1]))
        keyboard.append(row)
    nav = []
    if pagina > 1:
        nav.append(InlineKeyboardButton("⬅️ Anterior", callback_data=f"menu_{pagina-1}"))
    if pagina < len(paginas):
        nav.append(InlineKeyboardButton("Próximo ➡️", callback_data=f"menu_{pagina+1}"))
    if nav:
        keyboard.append(nav)
    markup = InlineKeyboardMarkup(keyboard)
    if hasattr(update, "callback_query") and update.callback_query:
        await update.callback_query.edit_message_text(p["titulo"], parse_mode="Markdown", reply_markup=markup)
    else:
        await update.message.reply_text(p["titulo"], parse_mode="Markdown", reply_markup=markup)

async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    query = update.callback_query
    await query.answer()
    data = query.data
    descricoes = {
        "cmd_likes": ("👍 /like", "Envia likes para um jogador.\n\nComo usar:\n/like <uid>\n\nExemplo:\n/like 2031944584"),
        "cmd_addlikes": ("➕ /addlikes", "Libera um usuário para usar likes.\n\nComo usar:\n/addlikes <id_telegram>"),
        "cmd_removelikes": ("➖ /removelikes", "Remove o acesso de um usuário aos likes.\n\nComo usar:\n/removelikes <id_telegram>"),
        "cmd_autolike": ("🔄 /autolike", "Ativa o autolike diário.\n\nComo usar:\n/autolike <uid>\n\nExemplo:\n/autolike 2031944584"),
        "cmd_stopauto": ("⏹ /stopauto", "Para o autolike de um UID.\n\nComo usar:\n/stopauto <uid>\n\nExemplo:\n/stopauto 2031944584"),
        "cmd_bio": ("📝 /bio", "Muda a bio da conta.\n\nComo usar:\n/bio <token> <nova bio>"),
        "cmd_cadastrar": ("📋 /cadastrar", "Cadastra um UID.\n\nComo usar:\n/cadastrar <uid>"),
        "cmd_info": ("📊 /info", "Info do jogador.\n\nComo usar:\n/info <uid>"),
        "cmd_meuid": ("🆔 /meuid", "Mostra seu ID do Telegram.\n\nComo usar:\n/meuid"),
        "cmd_meususos": ("📈 /meususos", "Mostra seus usos de hoje.\n\nComo usar:\n/meususos"),
        "cmd_addvip": ("➕ /addvip", "Adiciona um VIP.\n\nComo usar:\n/addvip <dias> <usos> <uid> <nome>"),
        "cmd_removevip": ("➖ /removevip", "Remove um VIP.\n\nComo usar:\n/removevip <uid>"),
        "cmd_ia": ("🤖 /ia", "Pergunta para a Flux IA (exclusivo VIP).\n\nComo usar:\n/ia <pergunta>"),
        "cmd_ytmp3": ("🎵 /ytmp3", "Baixa áudio do YouTube (exclusivo VIP).\n\nComo usar:\n/ytmp3 <nome ou link>"),
        "cmd_ytmp4": ("🎬 /ytmp4", "Baixa vídeo do YouTube (exclusivo VIP).\n\nComo usar:\n/ytmp4 <nome ou link>"),
        "cmd_promove": ("⬆️ /promove", "Promove um usuário a admin.\n\nComo usar:\n/promove <id> ou responda a mensagem"),
        "cmd_rebaixa": ("⬇️ /rebaixa", "Remove admin de um usuário.\n\nComo usar:\n/rebaixa <id> ou responda a mensagem"),
        "cmd_listautolike": ("📋 /listautolike", "Lista todos os auto-likes ativos com dias restantes."),
        "cmd_listvip": ("📋 /listvip", "Lista todos os VIPs.\n\nComo usar:\n/listvip"),
        "cmd_addautolike": ("🔄 /addautolike", "Adiciona autolike admin.\n\nComo usar:\n/addautolike <id>"),
        "cmd_removeautolike": ("⏹ /removeautolike", "Remove autolike admin.\n\nComo usar:\n/removeautolike <id>"),
        "cmd_ban": ("🚫 /ban", "Bane um usuário.\n\nComo usar:\nResponda a mensagem com /ban"),
        "cmd_fechgrupo": ("🔒 /fechgrupo", "Fecha o grupo.\n\nComo usar:\n/fechgrupo"),
        "cmd_token": ("🎁 /token", "Acesse o link para pegar seu token.\n\nUse:\n/token"),
        "cmd_tabela": ("💰 /tabela", "Ver tabela de preços de likes.\n\nUse:\n/tabela"),
        "cmd_abrgrupo": ("🔓 /abrgrupo", "Abre o grupo.\n\nComo usar:\n/abrgrupo"),
        "cmd_passe": ("🎁 /passe", "Envia um passe Booyah.\n\nComo usar:\n/passe <uid>"),
        "cmd_consultarpasse": ("🔍 /consultarpasse", "Consulta dados de um jogador para passe.\n\nComo usar:\n/consultarpasse <uid>"),
        "cmd_agendar": ("📅 /agendar", "Agenda um passe para o próximo dia 01.\n\nComo usar:\n/agendar <uid>"),
        "cmd_listagenda": ("📋 /listagenda", "Lista todos os agendamentos ativos."),
        "cmd_estoque": ("📦 /estoque", "Mostra o estoque e preço atual do passe."),
        "cmd_unban": ("📋 /unban", "Desbane um usuario.\n\nComo usar:\nResponda a mensagem com /unban"),
        "cmd_mute": ("📋 /mute", "Muta um usuario no grupo.\n\nComo usar:\nResponda a mensagem com /mute"),
        "cmd_unmute": ("📋 /unmute", "Desmuta um usuario no grupo.\n\nComo usar:\nResponda a mensagem com /unmute"),
        "cmd_pin": ("📋 /pin", "Fixa uma mensagem no grupo.\n\nComo usar:\nResponda a mensagem com /pin"),
        "cmd_unpin": ("📋 /unpin", "Desafixa a mensagem fixada.\n\nComo usar:\n/unpin"),
        "cmd_addgrupo": ("📋 /addgrupo", "Autoriza um grupo a usar o bot.\n\nComo usar:\n/addgrupo <id>"),
        "cmd_removergrupo": ("📋 /removergrupo", "Remove a autorizacao de um grupo.\n\nComo usar:\n/removergrupo <id>"),
        "cmd_checkgrupo": ("📋 /checkgrupo", "Verifica se o grupo esta autorizado.\n\nComo usar:\n/checkgrupo"),
        "cmd_idgrupo": ("📋 /idgrupo", "Mostra o ID do grupo atual.\n\nComo usar:\n/idgrupo"),
        "cmd_liberacesso": ("📋 /liberacesso", "Libera acesso de um usuario a comandos restritos.\n\nComo usar:\n/liberacesso <id>"),
        "cmd_removeracesso": ("📋 /removeracesso", "Remove o acesso liberado de um usuario.\n\nComo usar:\n/removeracesso <id>"),
        "cmd_listliberados": ("📋 /listliberados", "Lista usuarios com acesso liberado."),
        "cmd_addpasse": ("📋 /addpasse", "Autoriza um usuario a usar /passe.\n\nComo usar:\n/addpasse <id>"),
        "cmd_removepasse": ("📋 /removepasse", "Remove a autorizacao de um usuario para /passe.\n\nComo usar:\n/removepasse <id>"),
        "cmd_desc": ("📋 /desc", "Mostra a descricao/sobre do bot."),
        "cmd_infoopen": ("📋 /infoopen", "Mostra informacoes abertas do bot/grupo."),
        "cmd_link": ("📋 /link", "Gera o link de convite do grupo."),
        "cmd_listamute": ("📋 /listamute", "Lista os usuarios mutados."),
        "cmd_resumoautolike": ("📋 /resumoautolike", "Mostra um resumo dos autolikes ativos."),
        "cmd_title": ("📋 /title", "Define o titulo/cargo de um membro no grupo."),
        "cmd_usohoje": ("📋 /usohoje", "Mostra o uso do bot hoje."),
        "cmd_vendas": ("📋 /vendas", "Mostra o total de vendas confirmadas."),
        "cmd_saldo": ("💰 /saldo", "Mostra seu saldo e precos de custo.\n\nUse:\n/saldo"),
        "cmd_personagem": ("🧑 /personagem", "Envia pacote de 50 personagens.\n\nComo usar:\n/personagem <uid>"),
        "cmd_traje": ("👕 /traje", "Envia um traje.\n\nComo usar:\n/traje <uid> [modelo]"),
        "cmd_emote": ("🎭 /emote", "Envia um emote da vitrine.\n\nComo usar:\n/emote <uid>"),
        "cmd_codiguin": ("🎟️ /codiguin", "Gera um codigo promocional.\n\nComo usar:\n/codiguin [produto]"),
        "cmd_likes": ("👍 /like", "Envia likes para um jogador.\n\nComo usar:\n/like <uid>"),
        "cmd_autolike": ("🔄 /autolike", "Ativa auto-like diário.\n\nComo usar:\n/autolike <dias>"),
        "cmd_stopauto": ("🛢 /stopauto", "Para o auto-like ativo.\n\nComo usar:\n/stopauto"),
        "cmd_bio": ("📝 /bio", "Configura sua bio/token.\n\nComo usar:\n/bio <link ou token>"),
        "cmd_addlikes": ("➕ /addlikes", "Adiciona likes manualmente.\n\nComo usar:\n/addlikes <uid> <quantidade>"),
        "cmd_removelikes": ("➖ /removelikes", "Remove likes manualmente.\n\nComo usar:\n/removelikes <uid> <quantidade>"),
        "cmd_stats": ("📈 /stats", "Mostra estatísticas gerais do bot."),
        "cmd_usosgeral": ("📊 /usosgeral", "Mostra o uso geral de todos os usuários."),
        "cmd_removebio": ("🎬 /removebio", "Remove sua bio/token cadastrado."),
        "cmd_like2k": ("💎 /like2k", "Envia likes via Like2k (dono ou autorizado).\n\nComo usar:\n/like2k <uid> <quantidade>"),
        "cmd_addlike2k": ("➕ /addlike2k", "Libera/soma saldo de likes2k pra um usuario.\n\nComo usar:\n/addlike2k <id do telegram> <quantidade>"),
        "cmd_removerlike2k": ("➖ /removerlike2k", "Remove o acesso de um usuario ao /like2k.\n\nComo usar:\n/removerlike2k <id do telegram>"),
    }
    if data.startswith("menu_"):
        pagina = int(data.split("_")[1])
        await mostrar_pagina_menu(update, context, pagina)
        return
    if data in descricoes:
        titulo, desc = descricoes[data]
        keyboard = [[InlineKeyboardButton("⬅️ Voltar ao Menu", callback_data="menu_1")]]
        markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(f"*{titulo}*\n\n{desc}", parse_mode="Markdown", reply_markup=markup)

async def boas_vindas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for membro in update.message.new_chat_members:
        nome = membro.first_name
        msg = "Bem vindo(a) ao REBELDE VENDAS!\n\nNome: " + str(nome) + "\n\nRegras:\n- Respeite todos os membros\n- Sem spam ou flood\n- Duvidas use os comandos do bot\n\nComandos: /menu"
        await update.message.reply_text(msg)


async def ban(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ VOCÊ NÃO TEM PERMISSÃO PRA USA OS COMANDOS DO BOT\n\nCOMPRE O PLANO PRA PODE USAR TODOS OS COMANDOS DO BOT 🔥\n\n✅️ ENTRE EM CONTATO COM O DONO (82) 98863-1900 WHATSAPP\nE ADQUIRA JÁ SEU PLANO MENSAL OU SEMANAL")
        return
    if not update.message.reply_to_message:
        await update.message.reply_text("Responda a mensagem de alguem para banir!")
        return
    user = update.message.reply_to_message.from_user
    await update.message.chat.ban_member(user.id)
    nome_banido = user.first_name or user.username or "Desconhecido"
    await update.message.reply_text("🚫 USUÁRIO BANIDO!\n👤 Nome: " + str(nome_banido) + "\n🆔 ID: " + str(user.id))
avisos_link = {}

_AT_HIST = {}
_AT_ULTIMO = {}
_AT_FALLBACK = "Opa, tive um probleminha aqui 😅 Chama a gente no WhatsApp (82) 98863-1900 (atendimento das 08h às 20h) que resolvemos rapidinho!"


def _atendimento_chamar(hist, uid):
    url = (os.environ.get("ATENDIMENTO_URL") or "").strip()
    cab = {"x-bot-key": os.environ.get("BOT_CHAT_KEY", "")}
    r = requests.post(url + "?acao=chat&site=like", json={"mensagens": hist, "uid": str(uid), "canal": "telegram"}, headers=cab, timeout=40)
    return (r.json().get("resposta") or "").strip()


async def _atendimento_privado(update, context):
    msg = update.message
    uid = msg.from_user.id
    agora = time.time()
    if agora - _AT_ULTIMO.get(uid, 0) < 3:
        return
    _AT_ULTIMO[uid] = agora
    h = _AT_HIST.setdefault(uid, [])
    h.append({"role": "user", "content": msg.text[:500]})
    del h[:-8]
    while h and h[0]["role"] != "user":
        h.pop(0)
    try:
        await msg.chat.send_action("typing")
    except Exception:
        pass
    try:
        resp = await asyncio.to_thread(_atendimento_chamar, list(h), uid)
    except Exception as e:
        print("[ATENDIMENTO] falhou: " + str(e))
        resp = ""
    if not resp:
        h.pop()
        await msg.reply_text(_AT_FALLBACK)
        return
    h.append({"role": "assistant", "content": resp})
    await msg.reply_text(resp[:4000])


async def anti_link(update, context):
    import re
    msg = update.message
    if msg and msg.text and msg.chat.type == "private" and os.environ.get("ATENDIMENTO_URL") and not re.search(r"(https?://|t.me/|www.)", msg.text):
        await _atendimento_privado(update, context)
        return
    if msg and msg.text:
        import re
        if re.search(r"(https?://|t.me/|www.)", msg.text):
            user = msg.from_user
            await msg.delete()
            avisos_link[user.id] = avisos_link.get(user.id, 0) + 1
            if avisos_link[user.id] >= 2:
                await msg.chat.ban_member(user.id)
                await context.bot.send_message(msg.chat.id, f"🚫 Usuario @{user.username or user.first_name} foi banido por reincidencia (link).")
                avisos_link.pop(user.id, None)
            else:
                await context.bot.send_message(msg.chat.id, f"⚠️ @{user.username or user.first_name}, links nao sao permitidos. Proxima vez voce sera banido.")

import sys
print("Iniciando bot...", flush=True)
token = os.environ.get("BOT_TOKEN", "")
print(f"Token: {token[:10]}...", flush=True)

async def fechar_grupo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔄 Iniciando fechamento...")
    try:
        member = await context.bot.get_chat_member(update.message.chat_id, update.message.from_user.id)
        if member.status not in ['administrator', 'creator']:
            await update.message.reply_text("❌ Apenas administradores podem usar este comando.")
            return
        perms = ChatPermissions(can_send_messages=False)
        await context.bot.set_chat_permissions(update.message.chat_id, perms)
        await update.message.reply_text("🔒 Grupo fechado!")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {e}")
    perms = ChatPermissions(
        can_send_messages=False,
        can_send_media_messages=False,
        can_send_polls=False,
        can_send_other_messages=False,
        can_add_web_page_previews=False
    )
    await context.bot.set_chat_permissions(update.message.chat_id, perms)
    await update.message.reply_text("🔒 *GRUPO FECHADO:* ordem programada e executada.", parse_mode="Markdown")

async def abrir_grupo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    member = await context.bot.get_chat_member(update.message.chat_id, update.message.from_user.id)
    if member.status not in ['administrator', 'creator']:
        await update.message.reply_text("❌ Apenas administradores podem usar este comando.")
        return
    perms = ChatPermissions(
        can_send_messages=True,
        can_send_polls=True,
        can_send_other_messages=True,
        can_add_web_page_previews=True
    )
    await context.bot.set_chat_permissions(update.message.chat_id, perms)
    await update.message.reply_text("✅ *GRUPO ABERTO:* Agora todos os membros podem enviar mensagens.", parse_mode="Markdown")

async def meu_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.from_user.id
    await update.message.reply_text("✅ Seu ID do Telegram\n🆔: <" + str(uid) + ">")

app = ApplicationBuilder().token(token).connect_timeout(30).read_timeout(30).write_timeout(30).pool_timeout(30).concurrent_updates(True).build()

GRUPO_PRINCIPAL = -1003789672313

def load_grupos_autorizados():
    u = load_usos()
    dados = u.get("grupos_autorizados", [])
    if isinstance(dados, list):
        return {str(gid): {"expira_em": None, "limite_diario": None, "usados_hoje": {"data": "", "qtd": 0}} for gid in dados}
    return dados

def save_grupos_autorizados(grupos):
    u = load_usos()
    u["grupos_autorizados"] = grupos
    save_usos(u)

def checar_limite_grupo_diario(chat_id):
    grupos_atuais = load_grupos_autorizados()
    info = grupos_atuais.get(str(chat_id))
    if not info or not isinstance(info, dict):
        return True
    limite = info.get("limite_diario")
    if not limite:
        return True
    hoje = (datetime.utcnow() - timedelta(hours=3)).strftime("%d/%m/%Y")
    usados = info.get("usados_hoje") or {"data": "", "qtd": 0}
    if usados.get("data") != hoje:
        usados = {"data": hoje, "qtd": 0}
    if usados["qtd"] >= limite:
        info["usados_hoje"] = usados
        grupos_atuais[str(chat_id)] = info
        save_grupos_autorizados(grupos_atuais)
        return False
    usados["qtd"] += 1
    info["usados_hoje"] = usados
    grupos_atuais[str(chat_id)] = info
    save_grupos_autorizados(grupos_atuais)
    return True

def load_liberados():
    u = load_usos()
    return set(u.get("acessos_liberados", []))

def save_liberados(liberados):
    u = load_usos()
    u["acessos_liberados"] = list(liberados)
    save_usos(u)

def eh_dono(user_id):
    try:
        uid = int(user_id)
    except Exception:
        return False
    if uid == DONO_ID:
        return True
    return uid in load_liberados()

GRUPOS_AUTORIZADOS = set()

async def checar_grupo_autorizado(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat is None or chat.type == "private":
        return True
    if update.message and update.message.from_user and update.message.from_user.id == DONO_ID:
        return True
    chat_id = chat.id
    grupos_atuais = load_grupos_autorizados()
    if chat_id == GRUPO_PRINCIPAL:
        return True
    if str(chat_id) in grupos_atuais:
        info = grupos_atuais[str(chat_id)]
        expira_em = info.get("expira_em") if isinstance(info, dict) else None
        if expira_em:
            try:
                data_exp = datetime.strptime(expira_em, "%d/%m/%Y")
                agora = datetime.utcnow() - timedelta(hours=3)
                if agora > data_exp:
                    grupos_atuais.pop(str(chat_id), None)
                    save_grupos_autorizados(grupos_atuais)
                    try:
                        await context.bot.send_message(chat_id, "⏰ A autorização deste grupo expirou.")
                        await context.bot.leave_chat(chat_id)
                    except Exception:
                        pass
                    return False
            except Exception:
                pass
        return True
    try:
        await context.bot.send_message(chat_id, "❌ Este bot não está autorizado a funcionar neste grupo.")
        await context.bot.leave_chat(chat_id)
    except Exception:
        pass
    return False

async def addgrupo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    args = context.args
    if not args or len(args) not in (2, 3):
        await update.message.reply_text("Uso:\n/addgrupo <dias> <limite_diario>  (dentro do grupo)\nou\n/addgrupo <id_do_grupo> <dias> <limite_diario>")
        return
    try:
        if len(args) == 2:
            gid = update.effective_chat.id
            dias = int(args[0])
            limite = int(args[1])
        else:
            gid = int(args[0])
            dias = int(args[1])
            limite = int(args[2])
    except ValueError:
        await update.message.reply_text("Parâmetros inválidos.")
        return
    expira_em = (datetime.utcnow() - timedelta(hours=3) + timedelta(days=dias)).strftime("%d/%m/%Y")
    grupos_atuais = load_grupos_autorizados()
    grupos_atuais[str(gid)] = {"expira_em": expira_em, "limite_diario": limite, "usados_hoje": {"data": "", "qtd": 0}}
    save_grupos_autorizados(grupos_atuais)
    await update.message.reply_text(f"✅ Grupo {gid} autorizado!\n📅 Validade: {dias} dias (expira em {expira_em})\n🔢 Limite: {limite} IDs por dia")

async def removergrupo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /removergrupo <id_do_grupo>")
        return
    try:
        gid = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ID inválido.")
        return
    grupos_atuais = load_grupos_autorizados()
    grupos_atuais.pop(str(gid), None)
    save_grupos_autorizados(grupos_atuais)
    try:
        await context.bot.send_message(gid, "❌ Este bot foi desautorizado deste grupo.")
        await context.bot.leave_chat(gid)
    except Exception:
        pass
    await update.message.reply_text(f"✅ Grupo {gid} removido e bot saiu de lá.")

async def checkgrupo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    grupos_atuais = load_grupos_autorizados()
    linhas = [f"🏠 Principal: {GRUPO_PRINCIPAL}"]
    for gid in list(grupos_atuais.keys()):
        try:
            chat = await context.bot.get_chat(gid)
            nome = chat.title or "Sem nome"
        except Exception:
            nome = "Desconhecido"
        _inf = grupos_atuais.get(gid) or {}
        _exp = _inf.get("expira_em") if isinstance(_inf, dict) else None
        _lim = _inf.get("limite_diario") if isinstance(_inf, dict) else None
        if _exp:
            try:
                _d = (datetime.strptime(_exp, "%d/%m/%Y") - (datetime.utcnow() - timedelta(hours=3))).days
                _val = f"{_exp} ({_d} dias)" if _d >= 0 else f"{_exp} (EXPIRADO)"
            except Exception:
                _val = str(_exp)
        else:
            _val = "sem data (nunca expira)"
        linhas.append(f"{nome}: {gid}\n   ⏰ Validade: {_val}\n   🔢 Limite/dia: {_lim}")
    msg = "📋 Grupos usando o bot:\n\n" + "\n".join(linhas)
    await update.message.reply_text(msg)

async def liberacesso(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != DONO_ID:
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /liberacesso <id_do_usuario>")
        return
    try:
        uid = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ID inválido.")
        return
    liberados = load_liberados()
    liberados.add(uid)
    save_liberados(liberados)
    await update.message.reply_text(f"✅ Acesso total liberado para o ID {uid}.")

async def removeracesso(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != DONO_ID:
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /removeracesso <id_do_usuario>")
        return
    try:
        uid = int(context.args[0])
    except ValueError:
        await update.message.reply_text("ID inválido.")
        return
    liberados = load_liberados()
    liberados.discard(uid)
    save_liberados(liberados)
    await update.message.reply_text(f"🗑️ Acesso removido do ID {uid}.")

async def listliberados(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != DONO_ID:
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    liberados = load_liberados()
    if not liberados:
        await update.message.reply_text("Nenhum acesso liberado no momento.")
        return
    msg = "🔓 IDs com acesso total liberado:\n\n" + "\n".join(str(uid) for uid in liberados)
    await update.message.reply_text(msg)

from upguilda import get_upguilda_handler
app.add_handler(get_upguilda_handler(DONO_ID))
app.add_handler(CommandHandler("liberacesso", liberacesso))
app.add_handler(CommandHandler("removeracesso", removeracesso))
app.add_handler(CommandHandler("listliberados", listliberados))
app.add_handler(CommandHandler("addgrupo", addgrupo))
app.add_handler(CommandHandler("removergrupo", removergrupo))
app.add_handler(CommandHandler("checkgrupo", checkgrupo))

async def filtro_grupo_global(update: Update, context: ContextTypes.DEFAULT_TYPE):
    autorizado = await checar_grupo_autorizado(update, context)
    if not autorizado:
        raise ApplicationHandlerStop

app.add_handler(MessageHandler(filters.ALL, filtro_grupo_global), group=-1)

async def post_init(application):
    asyncio.create_task(autolike_loop(application))
    asyncio.create_task(grupos_expirados_loop(application))

app.post_init = post_init

async def info_open(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID) and uid not in PASSE_USUARIOS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /infoopen <access_id>")
        return
    access_id = context.args[0]
    try:
        resp = requests.get(f"{BASE_URL}/info-open", params={"key": FRIFAS_KEY, "access_id": access_id}, timeout=30)
        data = resp.json()
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")
        return
    if data.get("sucesso"):
        d = data["data"]
        await update.message.reply_text(
            f"📊 Info do Open\n"
            f"🆔 ID: {d['access_id']}\n"
            f"👥 Contas: {d['contas_registradas']}/{d['max_contas']}\n"
            f"✅ Ativas: {d['contas_ativas']} | Concluídas: {d['contas_concluidas']}\n"
            f"🔗 {d['checkpage_url']}"
        )
    else:
        await update.message.reply_text(f"❌ Erro: {data.get('status')}")

async def list_open(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID) and uid not in PASSE_USUARIOS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /listopen <access_id>")
        return
    access_id = context.args[0]
    try:
        resp = requests.get(f"{BASE_URL}/list-open", params={"key": FRIFAS_KEY, "access_id": access_id}, timeout=30)
        data = resp.json()
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")
        return
    if data.get("sucesso"):
        contas = data["data"]
        msg = f"📋 Contas no Open ({len(contas)}):\n\n"
        for c in contas:
            msg += (
                f"👤 {c['conta']['player']} | {c['conta']['uid']}\n"
                f"❤️ Enviados: {c['likes']['enviados']} | "
                f"Dias restantes: {c['progresso']['dias_restantes']}\n\n"
            )
        await update.message.reply_text(msg)
    else:
        await update.message.reply_text(f"❌ Erro: {data.get('status')}")

app.add_handler(CommandHandler("infoopen", info_open))
async def versao_cmd(update, context):  # _VERSAO
    if not eh_dono(update.message.from_user.id):
        return
    c = (__import__("os").environ.get("RENDER_GIT_COMMIT") or "?")[:7]
    await update.message.reply_text("🤖 Rodando commit: " + c)

LUNEXIS_BASE = "https://lunexis.squareweb.app/api/v1"

def _lunexis_headers():
    import os as _o
    k = (_o.environ.get("LUNEXIS_API_KEY") or "").strip()
    t = (_o.environ.get("LUNEXIS_SECURITY_TOKEN") or "").strip()
    if not k or not t:
        return None
    return {"X-API-Key": k, "X-Security-Token": t, "Content-Type": "application/json"}

_TABELA_DIAMANTES = [(200, 10.0), (620, 20.0), (930, 33.0), (1001, 35.0), (1040, 37.0), (1276, 42.0),
                     (2120, 75.0), (4360, 155.0), (5300, 175.0), (9800, 295.0), (11200, 325.0), (22400, 615.0)]

_CUSTO_DIAMANTES = {200: 8.0, 620: 19.5, 930: 30.0, 1001: 32.0, 1040: 33.0, 1276: 37.0,
                    2120: 67.0, 4360: 140.0, 5300: 160.0, 9800: 279.0, 11200: 310.0, 22400: 569.0}

async def _lunexis_saldo():
    h = _lunexis_headers()
    if not h:
        return None
    try:
        import asyncio as _a4
        r = await _a4.to_thread(lambda: requests.get(LUNEXIS_BASE + "/saldo", headers=h, timeout=8))
        if r.status_code == 200:
            return float((r.json() or {}).get("saldo"))
    except Exception as e:
        print("[LUNEXIS] saldo:", type(e).__name__)
    return None

def _brl2(v):
    return "R$" + "{:,.2f}".format(v).replace(",", "X").replace(".", ",").replace("X", ".")

def _qtd_fmt(q):
    return "{:,}".format(q).replace(",", ".")

async def diamantes_cmd(update, context):  # _DIAMANTES
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    indisp = set()
    h = _lunexis_headers()
    if h:
        try:
            import asyncio as _a
            r = await _a.to_thread(lambda: requests.get(LUNEXIS_BASE + "/diamantes", headers=h, timeout=8))
            if r.status_code == 200:
                for it in (r.json() or {}).get("diamantes") or []:
                    if not it.get("disponivel"):
                        indisp.add(int(it.get("quantidade")))
        except Exception as e:
            print("[DIAMANTES] lunexis:", type(e).__name__)
    saldo_l = await _lunexis_saldo()
    if saldo_l is not None:
        for _q, _c in _CUSTO_DIAMANTES.items():
            if saldo_l < _c:
                indisp.add(_q)
    linhas = ["💎 DIAMANTES RB VENDAS", "━━━━━━━━━━━━"]
    for q, v in _TABELA_DIAMANTES:
        if q in indisp:
            linhas.append("⛔ " + _qtd_fmt(q) + "  💎  " + _brl2(v) + " (indisponível)")
        else:
            linhas.append("🛒 " + _qtd_fmt(q) + "  💎  " + _brl2(v))
    if update.effective_chat.type == "private" and eh_dono(update.message.from_user.id) and saldo_l is not None:
        linhas.append("💰 Saldo Lunexis (só você vê): " + _brl2(saldo_l))
    linhas += ["", "⚡ Cai em até 10 min (prazo máximo 8h)"]
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("➡️ Prosseguir", callback_data="dmprosseguir")]])
    await update.message.reply_text(chr(10).join(linhas), reply_markup=kb)

_DM_TTL = 600

def _dm_host():
    return LUNEXIS_BASE.split("/api/")[0]

def _dm_kb_cancel():
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    return InlineKeyboardMarkup([[InlineKeyboardButton("❌ Cancelar", callback_data="dmcancel")]])

async def _dm_qtds_ok(is_owner):
    import asyncio as _a
    h = _lunexis_headers()
    ok = []
    if not h:
        return ok
    disp = set()
    try:
        r = await _a.to_thread(lambda: requests.get(LUNEXIS_BASE + "/diamantes", headers=h, timeout=10))
        if r.status_code == 200:
            for it in (r.json() or {}).get("diamantes") or []:
                if it.get("disponivel"):
                    disp.add(int(it.get("quantidade")))
    except Exception as e:
        print("[DM] lista:", type(e).__name__)
        return ok
    saldo = await _lunexis_saldo()
    for q, v in _TABELA_DIAMANTES:
        if q not in disp:
            continue
        if not is_owner and (saldo is None or saldo < _CUSTO_DIAMANTES.get(q, 10**9)):
            continue
        ok.append((q, v))
    return ok

async def dm_start(update, context):
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    from telegram.ext import ApplicationHandlerStop
    q = update.callback_query
    if q.message.chat.type != "private":
        await q.answer("🔒 Faça sua compra no privado: abra o bot e mande /diamantes", show_alert=True)
        raise ApplicationHandlerStop
    await q.answer()
    is_owner = str(q.from_user.id) == str(DONO_ID)
    itens = await _dm_qtds_ok(is_owner)
    if not itens:
        await context.bot.send_message(q.message.chat_id, "⛔ Nenhuma quantidade disponível agora. Tente mais tarde.")
        raise ApplicationHandlerStop
    kb = []
    linha = []
    for qt, v in itens:
        linha.append(InlineKeyboardButton(_qtd_fmt(qt) + " 💎 " + _brl2(v), callback_data="dmq_" + str(qt)))
        if len(linha) == 2:
            kb.append(linha)
            linha = []
    if linha:
        kb.append(linha)
    kb.append([InlineKeyboardButton("❌ Cancelar", callback_data="dmcancel")])
    context.user_data["dm"] = {"etapa": "qtd", "ate": time.time() + _DM_TTL}
    await context.bot.send_message(q.message.chat_id, "💎 Escolha a quantidade:", reply_markup=InlineKeyboardMarkup(kb))
    raise ApplicationHandlerStop

_DM_SUP = "(82) 98863-1900"

async def _dm_msg(context, chat_id, texto):
    try:
        await context.bot.send_message(chat_id, texto)
    except Exception as e:
        print("[DM] msg:", type(e).__name__)

async def _dm_dono(context, texto):
    try:
        await context.bot.send_message(DONO_ID, texto)
    except Exception as e:
        print("[DM] dono:", type(e).__name__)

async def _dm_gerar_pix(q, context, d):
    import asyncio as _a, base64 as _b64, io as _io, html as _html
    chat_id = q.message.chat_id
    try:
        await q.edit_message_text("⏳ Gerando o PIX...")
    except Exception:
        pass
    quem = "Telegram " + str(q.from_user.id) + ((" @" + q.from_user.username) if q.from_user.username else "")
    payload = {"tipo": "diamante", "uid": d["uid"], "nome": d.get("nick") or "Cliente", "whatsapp": quem,
               "quantidade": d["qtd"], "verificacao": d["verificacao"]}
    data = {}
    ok = False
    try:
        resp = await _a.to_thread(lambda: requests.post(SITE_PASSE + "/api/create-pix-passe", json=payload, timeout=30))
        ok = resp.ok
        data = resp.json() or {}
    except Exception as e:
        print("[DM] pix:", type(e).__name__)
    if not ok or not data.get("qrCode"):
        erro = str(data.get("erro") or "tente de novo em /diamantes")[:150]
        await _dm_msg(context, chat_id, "❌ Não foi possível gerar o PIX: " + erro)
        context.user_data.pop("dm", None)
        return
    valor = data.get("valor") or d["preco"]
    try:
        buf = _io.BytesIO(_b64.b64decode(data["qrCodeBase64"]))
        buf.name = "pix.png"
        await context.bot.send_photo(chat_id, photo=buf, caption="📷 Escaneie o QR Code pra pagar " + _brl2(float(valor)))
    except Exception as e:
        print("[DM] qr:", type(e).__name__)
    try:
        await context.bot.send_message(chat_id, "📋 Código PIX copia e cola:\n\n<code>" + _html.escape(str(data.get("qrCode"))) + "</code>", parse_mode="HTML")
    except Exception as e:
        print("[DM] copia e cola:", type(e).__name__)
    pay_id = data.get("paymentId")
    if pay_id:
        context.job_queue.run_repeating(dm_checar_pagamento, interval=8, first=8,
            data={"payment_id": str(pay_id), "chat_id": chat_id, "tentativas": 0, "aprovado": 0, "qtd": d["qtd"], "nick": d.get("nick")},
            name="dm_" + str(pay_id))
    context.user_data.pop("dm", None)

async def dm_checar_pagamento(context):
    import asyncio as _a
    job = context.job
    jd = job.data
    jd["tentativas"] += 1
    if jd["tentativas"] > 70 and not jd.get("aprovado"):
        await _dm_msg(context, jd["chat_id"], "⏳ Tempo esgotado pra esse PIX. Se você já pagou, chame no WhatsApp " + _DM_SUP + ". Se não, mande /diamantes pra tentar de novo.")
        job.schedule_removal()
        return
    try:
        r = await _a.to_thread(lambda: requests.get(SITE_PASSE + "/api/check-payment", params={"id": jd["payment_id"]}, timeout=15))
        info = r.json()
    except Exception:
        return
    if info.get("status") != "approved":
        return
    if not jd.get("aprovado"):
        jd["aprovado"] = jd["tentativas"]
        await _dm_msg(context, jd["chat_id"], "✅ Pagamento confirmado! Criando seu pedido...")
    comp = info.get("comprovante")
    if not comp:
        if jd["tentativas"] - jd["aprovado"] > 20:
            await _dm_msg(context, jd["chat_id"], "⚠️ Pagamento confirmado, mas o pedido ainda está sendo processado. Se demorar, chame no WhatsApp " + _DM_SUP + ".")
            job.schedule_removal()
        return
    job.schedule_removal()
    res = comp.get("resultado") or {}
    if res.get("sucesso"):
        link = res.get("comprovante_link") or ""
        await _dm_msg(context, jd["chat_id"], "🎉 Pedido criado!\n💎 " + _qtd_fmt(jd["qtd"]) + " diamantes\n" + (("🧾 Comprovante: " + link + "\n") if link else "") + "\n⚡ Cai em até 10 min (prazo máximo 8h). Te aviso quando concluir.")
        if res.get("pedido"):
            context.job_queue.run_repeating(dm_acompanhar, interval=60, first=30,
                data={"pedido": str(res.get("pedido")), "chat_id": jd["chat_id"], "t": 0, "ultimo": "", "qtd": jd["qtd"], "link": link, "pay": jd["payment_id"]},
                name="dmp_" + str(res.get("pedido")))
    else:
        await _dm_msg(context, jd["chat_id"], "⚠️ Recebemos seu pagamento, mas houve um problema ao criar o pedido. Chame no WhatsApp " + _DM_SUP + " que resolvemos.")

async def dm_acompanhar(context):
    import asyncio as _a
    job = context.job
    jd = job.data
    jd["t"] += 1
    if jd["t"] > 480:
        job.schedule_removal()
        await _dm_dono(context, "⚠️ Pedido " + jd["pedido"] + " (pagamento " + jd["pay"] + ") sem conclusão depois de 8h. Confira no painel da Lunexis.")
        return
    h = _lunexis_headers()
    if not h:
        return
    try:
        r = await _a.to_thread(lambda: requests.get(LUNEXIS_BASE + "/pedidos/" + jd["pedido"], headers=h, timeout=15))
        j = r.json() if r.status_code == 200 else {}
    except Exception:
        return
    st = str((j or {}).get("status") or "").lower()
    if not st or st == jd.get("ultimo"):
        return
    jd["ultimo"] = st
    if st == "concluido":
        job.schedule_removal()
        await _dm_msg(context, jd["chat_id"], "✅ Diamantes enviados!\n💎 " + _qtd_fmt(jd["qtd"]) + " na sua conta" + (("\n🧾 " + jd["link"]) if jd.get("link") else "") + "\n\nObrigado pela compra! 🙌")
        await _dm_dono(context, "✅ Pedido " + jd["pedido"] + " concluído (" + _qtd_fmt(jd["qtd"]) + " diamantes).")
    elif st == "falhou":
        job.schedule_removal()
        await _dm_msg(context, jd["chat_id"], "⚠️ Não conseguimos enviar seus diamantes. Chame no WhatsApp " + _DM_SUP + " que resolvemos (nova tentativa ou reembolso).")
        await _dm_dono(context, "❌ Pedido " + jd["pedido"] + " FALHOU (valor volta pro saldo da Lunexis). Pix do cliente: pagamento " + jd["pay"] + ". Refaça o pedido ou reembolse.")
    elif st == "analise":
        await _dm_msg(context, jd["chat_id"], "🔎 Seu pedido está em conferência pelo suporte. Assim que liberar, te aviso.")
        await _dm_dono(context, "🔎 Pedido " + jd["pedido"] + " em ANÁLISE na Lunexis (pagamento " + jd["pay"] + ").")
    elif st == "aguardar":
        await _dm_dono(context, "⏳ Pedido " + jd["pedido"] + " com status AGUARDAR (conta no prazo de espera, nada cobrado). Pagamento " + jd["pay"] + ".")

async def dm_cb(update, context):
    from telegram.ext import ApplicationHandlerStop
    q = update.callback_query
    data = q.data or ""
    d = context.user_data.get("dm") or {}
    if data == "dmcancel":
        await q.answer()
        context.user_data.pop("dm", None)
        try:
            await q.edit_message_text("❌ Compra cancelada.")
        except Exception:
            pass
        raise ApplicationHandlerStop
    if not d or time.time() > d.get("ate", 0):
        context.user_data.pop("dm", None)
        await q.answer("Sessão expirada. Mande /diamantes de novo.", show_alert=True)
        raise ApplicationHandlerStop
    await q.answer()
    if data.startswith("dmq_") and d.get("etapa") == "qtd":
        try:
            qt = int(data[4:])
        except Exception:
            raise ApplicationHandlerStop
        tab = dict(_TABELA_DIAMANTES)
        if qt not in tab:
            raise ApplicationHandlerStop
        d.update({"etapa": "token", "qtd": qt, "preco": tab[qt], "ate": time.time() + _DM_TTL})
        context.user_data["dm"] = d
        await q.edit_message_text(
            "💎 " + _qtd_fmt(qt) + " diamantes por " + _brl2(tab[qt]) + "\n\n"
            "🔐 Agora mande o token da sua conta Free Fire.\n\n"
            "A mensagem com o token é apagada na hora, e ele é enviado só à Lunexis pra verificar a conta.",
            reply_markup=_dm_kb_cancel())
    elif data == "dmok" and d.get("etapa") == "conf":
        d["etapa"] = "pix"
        context.user_data["dm"] = d
        await _dm_gerar_pix(q, context, d)
    raise ApplicationHandlerStop

async def _dm_token_flow(m, context, tok, d):
    import asyncio as _a
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    qt = d.get("qtd")
    h = _lunexis_headers()
    if not h:
        await context.bot.send_message(m.chat_id, "⚠️ Serviço indisponível no momento. Tente mais tarde.")
        context.user_data.pop("dm", None)
        return
    aviso = await context.bot.send_message(m.chat_id, "⏳ Verificando sua conta, pode levar até 2 minutos...")
    code = 0
    j = {}
    try:
        r = await _a.to_thread(lambda: requests.post(LUNEXIS_BASE + "/diamantes/verificar", headers=h, json={"token": tok, "quantidade": qt}, timeout=20))
        code = r.status_code
        try:
            j = r.json() or {}
        except Exception:
            j = {}
    except Exception as e:
        print("[DM] verificar:", type(e).__name__)
    if code not in (200, 201, 202) or not j.get("verificacao"):
        print("[DM] verificar HTTP", code)
        if code in (401, 402, 403, 503):
            try:
                await context.bot.send_message(DONO_ID, "⚠️ Lunexis respondeu HTTP " + str(code) + " ao verificar a conta de um cliente.")
            except Exception:
                pass
        txt = {429: "Muitas consultas agora. Tente de novo em 1 minuto.",
               503: "Estamos em manutenção. Tente mais tarde.",
               402: "Estamos sem estoque dessa quantidade agora.",
               409: "Essa conta está em prazo de espera. Tente mais tarde."}.get(code, "Não consegui verificar essa conta. Confira o token e tente de novo em /diamantes.")
        _dx = ("\n\n🛠 (só você vê) HTTP " + str(code) + " | " + str(j)[:250]) if str(m.chat_id) == str(DONO_ID) else ""
        await aviso.edit_text("❌ " + txt + _dx)
        context.user_data.pop("dm", None)
        return
    vid = str(j["verificacao"])
    cand = []  # _DM_CAND
    _c = str(j.get("consultar") or "")
    if _c.startswith("http"):
        cand.append(_c)
    elif _c:
        cand.append(_dm_host() + (_c if _c.startswith("/") else "/" + _c))
    cand.append(LUNEXIS_BASE + "/diamantes/verificar/" + vid)
    cand = list(dict.fromkeys(cand))
    url = cand[0]
    res = None
    _ult = "nenhuma resposta"
    for _i in range(50):
        await _a.sleep(2)
        try:
            rr = None
            for _u in [url] + [c2 for c2 in cand if c2 != url]:
                rr = await _a.to_thread(lambda u=_u: requests.get(u, headers=h, timeout=15))
                if rr.status_code != 404:
                    url = _u
                    break
            _ult = "GET " + url + " -> HTTP " + str(rr.status_code) + " " + rr.text[:200]
            jj = rr.json()
        except Exception as _e:
            _ult = _ult + " [" + type(_e).__name__ + "]"
            continue
        if isinstance(jj, dict) and jj.get("status") in ("pronto", "erro"):
            res = jj
            break
    if not res or res.get("status") != "pronto":
        print("[DM] verificacao sem sucesso:", (res or {}).get("status"))
        _dx = ("\n\n🛠 (só você vê) " + (str(res)[:250] if res else "sem pronto no prazo. POST: " + str(j)[:180] + " | " + _ult)) if str(m.chat_id) == str(DONO_ID) else ""
        await aviso.edit_text("❌ Não consegui verificar essa conta. Confira o token e tente de novo em /diamantes." + _dx)
        context.user_data.pop("dm", None)
        return
    nick = str(res.get("nick") or "?")
    pid = str(res.get("id") or "")
    disp = []
    for x in res.get("quantidades_disponiveis") or []:
        try:
            disp.append(int(x))
        except Exception:
            pass
    if qt not in disp:
        ofertas = [_qtd_fmt(q2) for q2, _v in _TABELA_DIAMANTES if q2 in disp]
        txt = "⚠️ Essa conta já recebeu essa quantidade (cada conta recebe 1 vez cada quantidade)."
        if ofertas:
            txt += "\n\nAinda disponíveis pra ela: " + ", ".join(ofertas) + "\nMande /diamantes e escolha outra."
        await aviso.edit_text(txt)
        context.user_data.pop("dm", None)
        return
    d.update({"etapa": "conf", "verificacao": vid, "uid": pid, "nick": nick, "ate": time.time() + _DM_TTL})
    context.user_data["dm"] = d
    kb = InlineKeyboardMarkup([[InlineKeyboardButton("✅ Confirmar", callback_data="dmok")],
                               [InlineKeyboardButton("❌ Cancelar", callback_data="dmcancel")]])
    await aviso.edit_text("✅ Conta verificada\n\n👤 Nick: " + nick + "\n🆔 ID: " + pid + "\n💎 " + _qtd_fmt(qt) + " diamantes\n💰 Valor: " + _brl2(d["preco"]) + "\n\nOs dados estão certos?", reply_markup=kb)

async def dm_msg(update, context):
    import re as _r
    from telegram.ext import ApplicationHandlerStop
    m = update.message
    if not m or not m.text:
        return
    txt = _r.sub(r"\s+", "", m.text)
    d = context.user_data.get("dm") or {}
    ativo = d.get("etapa") == "token" and time.time() <= d.get("ate", 0)
    if not ativo:
        if _r.fullmatch(r"[A-Za-z0-9._\-]{40,}", txt):
            try:
                await m.delete()
            except Exception:
                pass
            try:
                await context.bot.send_message(m.chat_id, "🔐 Apaguei sua mensagem por segurança. Pra comprar diamantes, mande /diamantes e toque em Prosseguir.")
            except Exception:
                pass
            raise ApplicationHandlerStop
        return
    try:
        await m.delete()
    except Exception as e:
        print("[DM] nao apagou a mensagem:", type(e).__name__)
    try:
        if not _r.fullmatch(r"[A-Za-z0-9._\-]{40,512}", txt):
            await context.bot.send_message(m.chat_id, "❌ Token inválido. Confira se copiou inteiro e mande de novo, ou cancele.", reply_markup=_dm_kb_cancel())
        else:
            await _dm_token_flow(m, context, txt, d)
    except Exception as e:
        print("[DM] erro no fluxo:", type(e).__name__)
        try:
            await context.bot.send_message(m.chat_id, "⚠️ Deu erro. Tente de novo em /diamantes.")
        except Exception:
            pass
        context.user_data.pop("dm", None)
    raise ApplicationHandlerStop

from telegram.ext import CallbackQueryHandler as _CQH3, MessageHandler as _MH3, filters as _f3
app.add_handler(_CQH3(dm_start, pattern=r"^dmprosseguir$"), group=-3)
app.add_handler(_CQH3(dm_cb, pattern=r"^(dmq_\d+|dmok|dmcancel)$"), group=-3)
app.add_handler(_MH3(_f3.TEXT & ~_f3.COMMAND & _f3.ChatType.PRIVATE, dm_msg), group=-3)
app.add_handler(CommandHandler("diamantes", diamantes_cmd))
app.add_handler(CommandHandler("versao", versao_cmd))
app.add_handler(CommandHandler("info", info_player))
app.add_handler(CommandHandler("ia", ia_cmd))
app.add_handler(CommandHandler("upload", upload_cmd))
app.add_handler(CommandHandler("baixar", baixar_cmd))
app.add_handler(CommandHandler("historicopasse", historicopasse_cmd))

JSONBIN_KEY = "$2a$10$2zUobgrptNlTik8VoI2BhuWqDxXp/L9WwS1tOLHdSF5Wmo7wss2XS"
JSONBIN_ID = "6a308646da38895dfec6a1b9"
JSONBIN_URL = f"https://api.jsonbin.io/v3/b/{JSONBIN_ID}"
JSONBIN_HEADERS = {"X-Master-Key": JSONBIN_KEY, "Content-Type": "application/json"}

def load_vips():
    try:
        r = requests.get(JSONBIN_URL + "/latest", headers=JSONBIN_HEADERS)
        return r.json().get("record", {}).get("vips", {})
    except Exception as e:
        print(f"[LOAD_VIPS ERRO] {type(e).__name__}: {e}", flush=True)
        return {}

def save_vips(vips):
    try:
        r = requests.get(JSONBIN_URL + "/latest", headers=JSONBIN_HEADERS)
        data = r.json().get("record", {})
        data["vips"] = vips
        pr = requests.put(JSONBIN_URL, headers=JSONBIN_HEADERS, json=data)
        print(f"[SAVE_VIPS] status={pr.status_code} resp={pr.text[:200]}", flush=True)
    except Exception as e:
        print(f"[SAVE_VIPS ERRO] {type(e).__name__}: {e}", flush=True)


def load_manutencao():
    try:
        r = requests.get(JSONBIN_URL + "/latest", headers=JSONBIN_HEADERS)
        return r.json().get("record", {}).get("manutencao", {})
    except Exception as e:
        print(f"[LOAD_MANUTENCAO ERRO] {type(e).__name__}: {e}", flush=True)
        return {}

def save_manutencao(manutencao):
    try:
        r = requests.get(JSONBIN_URL + "/latest", headers=JSONBIN_HEADERS)
        data = r.json().get("record", {})
        data["manutencao"] = manutencao
        pr = requests.put(JSONBIN_URL, headers=JSONBIN_HEADERS, json=data)
        print(f"[SAVE_MANUTENCAO] status={pr.status_code} resp={pr.text[:200]}", flush=True)
    except Exception as e:
        print(f"[SAVE_MANUTENCAO ERRO] {type(e).__name__}: {e}", flush=True)

async def manutencao(update, context):
    if not eh_dono(update.message.from_user.id):
        return
    if len(context.args) < 2:
        await update.message.reply_text("Uso: /manutencao <index|passe> <on|off>")
        return
    site = context.args[0].lower()
    estado = context.args[1].lower()
    if site not in ("like", "passe"):
        await update.message.reply_text("Site invalido. Use: index ou passe")
        return
    if estado not in ("on", "off"):
        await update.message.reply_text("Estado invalido. Use: on ou off")
        return
    m = load_manutencao()
    m[site] = estado
    save_manutencao(m)
    emoji_estado = "✔️" if estado == "on" else "🚫"
    await update.message.reply_text(f"✅️ OK:\n⚠️ manutencao do 🌐 site \'{site}\' = `{estado}` {emoji_estado}")

async def addvip(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ VOCÊ NÃO TEM PERMISSÃO PRA USA OS COMANDOS DO BOT\n\nCOMPRE O PLANO PRA PODE USAR TODOS OS COMANDOS DO BOT 🔥\n\n✅️ ENTRE EM CONTATO COM O DONO (82) 98863-1900 WHATSAPP\nE ADQUIRA JÁ SEU PLANO MENSAL OU SEMANAL")
        return
    if len(context.args) < 3:
        await update.message.reply_text("Uso: /addvip <dias> <usos_por_dia> <id_usuario>")
        return
    dias = int(context.args[0])
    usos = int(context.args[1])
    uid = str(context.args[2])
    vips = load_vips()
    vips[uid] = {
            "nome": context.args[3] if len(context.args) > 3 else "Desconhecido",
            "data_inicio": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "expira": (datetime.now() + timedelta(days=dias)).strftime("%Y-%m-%d %H:%M:%S"),
        "usos_por_dia": usos,
        "usos_hoje": 0,
        "ultimo_reset": datetime.now().strftime("%Y-%m-%d")
    }
    save_vips(vips)
    await update.message.reply_text("👑 VIP ATIVO\n\n👤 " + str(context.args[3] if len(context.args) > 3 else "Desconhecido") + "\n🆔 " + str(uid) + "\n📅 Inicio: " + datetime.now().strftime("%d/%m/%Y") + "  Expira: " + (datetime.now() + timedelta(days=dias)).strftime("%d/%m/%Y") + "\n🔄 Usos/dia: " + str(usos))
async def removevip(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ VOCÊ NÃO TEM PERMISSÃO PRA USA OS COMANDOS DO BOT\n\nCOMPRE O PLANO PRA PODE USAR TODOS OS COMANDOS DO BOT 🔥\n\n✅️ ENTRE EM CONTATO COM O DONO (82) 98863-1900 WHATSAPP\nE ADQUIRA JÁ SEU PLANO MENSAL OU SEMANAL")
        return
    if not context.args:
        await update.message.reply_text("Uso: /removevip <id_usuario>")
        return
    uid = str(context.args[0])
    vips = load_vips()
    if uid in vips:
        del vips[uid]
        save_vips(vips)
        await update.message.reply_text("🗑️ VIP REMOVIDO\n\n🆔 UID: " + str(uid) + "\n🚫 vip desativado.")
    else:
        await update.message.reply_text("Usuário não encontrado no VIP!")

async def listvip(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ VOCÊ NÃO TEM PERMISSÃO PRA USA OS COMANDOS DO BOT\n\nCOMPRE O PLANO PRA PODE USAR TODOS OS COMANDOS DO BOT 🔥\n\n✅️ ENTRE EM CONTATO COM O DONO (82) 98863-1900 WHATSAPP\nE ADQUIRA JÁ SEU PLANO MENSAL OU SEMANAL")
        return
    vips = load_vips()
    if not vips:
        await update.message.reply_text("Nenhum VIP ativo!")
        return
    msgs = []
    msg = "👑 VIPs ATIVOS:\n\n"
    now = datetime.now()
    for uid, data in list(vips.items()):
        try:
            if now > datetime.strptime(data['expira'], "%Y-%m-%d %H:%M:%S"):
                del vips[uid]
                save_vips(vips)
                continue
        except:
            pass
        linha = f"👤 {data.get('nome', 'Desconhecido')}\n🆔 {uid}\n📅 Inicio: {data.get('data_inicio', '-')}  Expira: {data['expira']}\n🔄 Usos/dia: {data['usos_por_dia']}\n\n"
        if len(msg) + len(linha) > 3500:
            msgs.append(msg)
            msg = "👑 VIPs ATIVOS (continuação):\n\n"
        msg += linha
    msgs.append(msg)
    for m in msgs:
        await update.message.reply_text(m)

app.add_handler(CommandHandler("addvip", addvip))
app.add_handler(CommandHandler("removevip", removevip))
app.add_handler(CommandHandler("listvip", listvip))
app.add_handler(CommandHandler("meususos", meususos))
app.add_handler(CommandHandler("usosgeral", usosgeral))
app.add_handler(CommandHandler("bio", bio))
def checar_vip(uid):
    vips = load_vips()
    uid = str(uid)
    if uid not in vips:
        return False, 0, "sem_vip"
    v = vips[uid]
    if datetime.now() > datetime.strptime(v["expira"], "%Y-%m-%d %H:%M:%S"):
        del vips[uid]
        save_vips(vips)
        return False, 0, "expirado"
    hoje = datetime.now().strftime("%Y-%m-%d")
    if v["ultimo_reset"] != hoje:
        v["usos_hoje"] = 0
        v["ultimo_reset"] = hoje
        save_vips(vips)
    if v["usos_hoje"] >= v["usos_por_dia"]:
        return False, 0, "limite"
    return True, v["usos_por_dia"] - v["usos_hoje"], "ok"

def incrementar_uso_vip(uid):
    vips = load_vips()
    uid = str(uid)
    if uid in vips:
        vips[uid]["usos_hoje"] = vips[uid].get("usos_hoje", 0) + 1
        save_vips(vips)
app.add_handler(CommandHandler("abrgrupo", abrir_grupo))
app.add_handler(CommandHandler("fechgrupo", fechar_grupo))
app.add_handler(CommandHandler("meuid", meu_id))

async def stats(update, context):
    usos = load_usos()
    vips = load_vips()
    total_usuarios = len(usos.get("usuarios_bio", []))
    total_likes_hoje = usos.get("likes_geral", {}).get("qtd", 0)
    total_vips = len(vips)
    msg = (
        "📊 *Estatísticas do Bot*\n\n"
        f"👥 Usuários cadastrados: *{total_usuarios}*\n"
        f"💗 Likes enviados hoje: *{total_likes_hoje}*\n"
        f"⭐ VIPs ativos: *{total_vips}*"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")

app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, boas_vindas))

async def tabela(update, context):
    texto = (
        "✅ *LIKES MANUALMENTE*\n"
        "*TABELA DE LIKES VIA ID 👍*\n\n"
        "• 200 LIKES 💰 R$1,50 \`1 DIA\`\n"
        "• 400 LIKES 💰 R$3,00 \`2 DIA\`\n"
        "• 600 LIKES 💰 R$4,50 \`3 DIA\`\n"
        "• 800 LIKES 💰 R$6,00 \`4 DIA\`\n"
        "• 1\.000 LIKES 💰 R$7,50 \`5 DIA\`\n"
        "• 2\.000 LIKES 💰 R$15,00 \`10 DIA\`\n"
        "• 3\.000 LIKES 💰 R$22,50 \`15 DIA\`\n"
        "• 4\.000 LIKES 💰 R$30,00 \`20 DIA\`\n"
        "• 5\.000 LIKES 💰 R$37,50 \`25 DIA\`\n"
        "• 10\.000 LIKES 💰 R$75,00 \`50 DIA\`\n\n"
        "● Caindo de *200* likes por dia\!\n\n"
        "*Semanal R$10,50* — 1\.400 👍\n"
        "*Mensal R$45,00* — 6\.000 👍\n\n"
        "[🛒 CLIQUE AQUI PRA COMPRAR](https://wa.me/5582988631900?text=OL%C3%81%20REBELDE,%20QUERO%20ESCOLHER%20O%20PLANO%20DE%20LIKES%20POR%20FREE%20FIRE%20POR%20FAVOR%20%F0%9F%98%8D%E2%9C%A8%EF%B8%8F)"
    )
    await update.message.reply_text(texto, parse_mode="MarkdownV2", disable_web_page_preview=True)

app.add_handler(CommandHandler("stats", stats))
app.add_handler(CommandHandler("tabela", tabela))
async def token(update, context):
    texto = (
        "🎁 *ACESSE AO LINK AQUI EM BAIXO*\n\n"
        "👇\n\n"
        "https://discstore.recargajogo.com.br/"
    )
    await update.message.reply_text(texto, parse_mode="Markdown", disable_web_page_preview=True)

async def sitepasse(update, context):
    texto = (
        "🌐 *SITE DE PASSE*\n\n"
        "https://site-rebelde-ff.vercel.app/passe.html"
    )
    await update.message.reply_text(texto, parse_mode="Markdown", disable_web_page_preview=True)

async def sitelike(update, context):
    texto = (
        "🌐 *SITE DE LIKE*\n\n"
        "https://rebelde-ff.vercel.app"
    )
    await update.message.reply_text(texto, parse_mode="Markdown", disable_web_page_preview=True)

async def comandos(update, context):
    if str(update.effective_user.id) != str(DONO_ID):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    blocos = [
"""📋 COMANDOS (1/3)

LIKES
/like - envia likes pro UID
/like2k - envia pela quota individual (Like2k)
/addlike2k, /removerlike2k - da ou tira quota do Like2k
/autolike, /addautolike, /removeautolike - like automatico diario
/listautolike, /resumoautolike - lista e resume os autolikes
/stopauto <uid> - para o autolike do UID
/chatautolike (dono)* - define o chat dos avisos do autolike
/autolikesite* - autolike do site
/usohoje, /vendas - uso e vendas do dia
/vendidos - total vendido por produto (likes, passe, personagem, traje, emote, lotes)
/backupgist - faz backup do Gist principal agora (tambem roda sozinho de madrugada)
/addcupom <codigo> <%> <limite> [produto], /removecupom, /listcupons - cupons de desconto
/meususos - seus usos hoje
/usosgeral (dono) - usos de todos

PASSE E PRODUTOS
/passe - envia Passe Booyah
/consultarpasse* - consulta o jogador na API
/historicopasse <uid> - passes Booyah com Elite do jogador
/saldo, /estoque - saldo e estoque da API
/personagem, /traje, /emote, /codiguin - envia cada produto
/addpasse, /removepasse* - libera ou remove quem usa o /passe
/agendar, /listagenda - agenda envio de passe e lista""",
"""📋 COMANDOS (2/3)

VIP E ACESSO
/addvip, /removevip, /listvip - VIP do bot
/offvip (dono)* - desliga VIP do bot
/vipsite, /removervipsite, /listvipsite - VIP do site
/addmensalidade - soma mensalidade VIP (R$ 7,00 por 30 dias)
/excluirvipsite, /limparvipsite - apaga contas VIP revogadas do site
/isentovip <id> [nao] - isenta VIP da suspensao por falta de estoque
/libsite, /suspendersite (dono)* - libera ou suspende conta do site
/valorpassesite (dono)* - muda o valor do passe no site
/liberacesso, /removeracesso, /listliberados - acesso total a outro ID
/addviplike <id> <nome>, /removeviplike, /listviplike - revendedor de likes (site)
/addmensalidadelike <id> [dias] - soma mensalidade do revendedor de likes
/resumovip <id>, /resumoviplike <id> - resumo do vendedor (estoque, auto-like, vendas)

GRUPOS E MODERACAO
/ban, /unban, /mute, /unmute, /listamute
/pin, /unpin, /promove, /rebaixa
/link, /title, /desc, /bio - dados do grupo
/addgrupo*, /removergrupo*, /abrgrupo*, /fechgrupo*, /checkgrupo*
/idgrupo - mostra o ID do grupo
/D* - comando de admin de grupo""",
"""📋 COMANDOS (3/3)

INFO E UTILIDADES
/info - perfil do jogador no Free Fire
/banff* - checa conta Free Fire (pede Token, JWT, ID ou Senha)
/infoopen (dono)* - nao confirmado
/ia - IA do bot
/baixar <link> - baixa video (TikTok, Instagram, Kwai, YouTube)
/upload - responda a um arquivo e gera link
/ytmp3*, /ytmp4* - audio e video do YouTube
/upguilda - pedido de UP de guilda
/tabela - tabela de precos
/stats - estatisticas
/sitepasse, /sitelike - links dos sites
/token - link da loja de tokens
/linkzap <numero> <frase> - gera link do WhatsApp (qualquer pessoa usa)
/qr <texto ou link> - gera QR Code
/encurtar <link> - encurta o link
/avisomensalidade - avisa VIPs que vencem em ate 3 dias (teste: /avisomensalidade teste)

CONTROLE
/manutencao - liga ou desliga manutencao dos sites
/webhookinfo - diagnostico do webhook
/varrersite (dono)* - varredura nos dados do site
/menu, /meuid, /cancel

* = descricao provavel, pelo nome""",
    ]
    for b in blocos:
        await update.message.reply_text(b)

app.add_handler(CommandHandler("comandos", comandos))

def load_vip_like():
    usos = load_usos()
    return usos.get("vip_like_usuarios", {})

def save_vip_like(dados):
    usos = load_usos()
    usos["vip_like_usuarios"] = dados
    return save_usos(usos)

def _iso_mais_dias(dias, base_iso=None):
    import datetime as _d
    agora = _d.datetime.utcnow()
    base = agora
    if base_iso:
        try:
            b = _d.datetime.strptime(str(base_iso)[:19], "%Y-%m-%dT%H:%M:%S")
            if b > agora:
                base = b
        except Exception:
            pass
    return (base + _d.timedelta(days=dias)).strftime("%Y-%m-%dT%H:%M:%S.000Z")

def _mensalidade_like_txt(info):
    import datetime as _d
    s = info.get("mensalidade_ate")
    if not s:
        return "pendente"
    try:
        b = _d.datetime.strptime(str(s)[:19], "%Y-%m-%dT%H:%M:%S")
        if b <= _d.datetime.utcnow():
            return "vencida"
        return "ate " + b.strftime("%d/%m")
    except Exception:
        return "pendente"

async def addviplike(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if len(context.args) < 2:
        await update.message.reply_text("Uso: /addviplike <id_telegram> <nome>")
        return
    alvo = str(context.args[0]).strip()
    if not alvo.isdigit():
        await update.message.reply_text("❌ O ID do Telegram deve ter só números.")
        return
    nome = " ".join(context.args[1:]).strip()
    dados = load_vip_like()
    existente = dados.get(alvo, {})
    dados[alvo] = {**existente, "autorizado": True, "nome": nome}
    if save_vip_like(dados) is False:
        await update.message.reply_text("⚠️ Não consegui salvar. Tente de novo em alguns segundos.")
        return
    await update.message.reply_text(
        f"✅ {nome} (ID {alvo}) autorizado como revendedor de likes.\n"
        f"Mensalidade: {_mensalidade_like_txt(dados[alvo])}\n"
        f"Ele cria a senha no site de likes: Entrar como revendedor > Criar conta."
    )

async def removeviplike(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /removeviplike <id_telegram>")
        return
    alvo = str(context.args[0]).strip()
    dados = load_vip_like()
    if alvo not in dados:
        await update.message.reply_text(f"❌ ID {alvo} não está na lista VIP de likes.")
        return
    dados[alvo]["autorizado"] = False
    save_vip_like(dados)
    await update.message.reply_text(f"✅ Acesso de {dados[alvo].get('nome', alvo)} (ID {alvo}) revogado.")

async def listviplike(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    dados = load_vip_like()
    if not dados:
        await update.message.reply_text("Nenhum VIP de likes cadastrado ainda.")
        return
    linhas = ["VIPs de likes:"]
    for k, v in dados.items():
        if not isinstance(v, dict):
            continue
        st = "✅ autorizado" if v.get("autorizado") else "❌ revogado"
        cad = "cadastrado" if v.get("cadastrado") else "aguardando cadastro"
        linhas.append(f"ID: {k} | {st} | {cad} | {v.get('nome', 'sem nome')} | mensalidade: {_mensalidade_like_txt(v)} | vendas: {int(v.get('vendas', 0) or 0)}")
    bloco = ""
    for l in linhas:
        if len(bloco) + len(l) + 1 > 3500:
            await update.message.reply_text(bloco)
            bloco = ""
        bloco += l + "\n"
    if bloco:
        await update.message.reply_text(bloco)

async def addmensalidadelike(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /addmensalidadelike <id_telegram> [dias]")
        return
    alvo = str(context.args[0]).strip()
    try:
        dias = int(context.args[1]) if len(context.args) > 1 else 30
    except ValueError:
        await update.message.reply_text("Uso: /addmensalidadelike <id_telegram> [dias]")
        return
    dados = load_vip_like()
    if alvo not in dados:
        await update.message.reply_text(f"❌ ID {alvo} não está na lista VIP de likes. Use /addviplike primeiro.")
        return
    dados[alvo]["mensalidade_ate"] = _iso_mais_dias(dias, dados[alvo].get("mensalidade_ate"))
    save_vip_like(dados)
    await update.message.reply_text(f"✅ Mensalidade de {dados[alvo].get('nome', alvo)} (ID {alvo}): {_mensalidade_like_txt(dados[alvo])}")

app.add_handler(CommandHandler("addviplike", addviplike))
app.add_handler(CommandHandler("removeviplike", removeviplike))
app.add_handler(CommandHandler("listviplike", listviplike))
app.add_handler(CommandHandler("addmensalidadelike", addmensalidadelike))

def _nome_resumo(s):
    return str(s).replace("`", "'").replace("*", "").replace("_", " ").replace("[", "(")

async def _responder_resumo(update, texto):
    try:
        await update.message.reply_text(texto, parse_mode="Markdown")
    except Exception:
        await update.message.reply_text(texto.replace("`", ""))

async def resumovip(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /resumovip <id_telegram>")
        return
    alvo = str(context.args[0]).strip()
    usos = load_usos()
    dados = usos.get("vip_site_usuarios", {}) or {}
    info = dados.get(alvo)
    if not isinstance(info, dict):
        await update.message.reply_text(f"❌ ID {alvo} não está na lista VIP do site.")
        return
    saldos = usos.get("passe_usuarios", {}) or {}
    sd = saldos.get(alvo)
    if alvo in saldos and sd is None:
        est = "ilimitado"
    else:
        try:
            est = int(float(sd or 0))
        except Exception:
            est = 0
    try:
        vendas = int(float(info.get("vendas", 0) or 0))
    except Exception:
        vendas = 0
    aut = "`SIM` ✔️" if info.get("autorizado") else "`NÃO` 🚫"
    nome = _nome_resumo(info.get("nome") or info.get("name") or "sem nome")
    texto = (
        f"🫱🏻‍🫲🏼 VENDEDOR : `{nome}`\n"
        f"🆔️ : {alvo}\n"
        f"✅️ AUTORIZADO : {aut}\n"
        f"📦 ESTOQUE : `{est}`\n"
        f"⚡️ VENDAS (site) : `{vendas}`\n"
        f"⚡️ VENDAS (bot /passe) : `{int(float(info.get('vendas_bot_passe', 0) or 0))}`"
    )
    await _responder_resumo(update, texto)

async def resumoviplike(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /resumoviplike <id_telegram>")
        return
    alvo = str(context.args[0]).strip()
    usos = load_usos()
    dados = usos.get("vip_like_usuarios", {}) or {}
    info = dados.get(alvo)
    if not isinstance(info, dict):
        await update.message.reply_text(f"❌ ID {alvo} não está na lista VIP de likes.")
        return
    n_auto = 0
    for _u, _v in (usos.get("auto_data_site", {}) or {}).items():
        if isinstance(_v, dict) and str(_v.get("vip_id", "")) == alvo:
            try:
                if float(_v.get("dias_restantes", 0) or 0) > 0:
                    n_auto += 1
            except Exception:
                pass
    try:
        vendas = int(float(info.get("vendas", 0) or 0))
    except Exception:
        vendas = 0
    aut = "`SIM` ✔️" if info.get("autorizado") else "`NÃO` 🚫"
    nome = _nome_resumo(info.get("nome") or "sem nome")
    texto = (
        f"🫱🏻‍🫲🏼 VENDEDOR : `{nome}`\n"
        f"🆔️ : {alvo}\n"
        f"✅️ AUTORIZADO : {aut}\n"
        f"👍🏻 IDS NO AUTO-LIKE : `{n_auto}`\n"
        f"⚡️ VENDAS : `{vendas}`"
    )
    await _responder_resumo(update, texto)

app.add_handler(CommandHandler("resumovip", resumovip))
app.add_handler(CommandHandler("resumoviplike", resumoviplike))

def load_usos_passe():
    try:
        r = _req.get(f"https://api.github.com/gists/{_gist()}", headers=_gh(), timeout=20)
        arq = r.json()["files"].get("usos_passe.json")
        return _json.loads(arq["content"]) if arq else {}
    except Exception as e:
        print(f"[VENDIDOS] erro ao ler usos_passe.json: {e}")
        return {}

def _contar_comprovantes(comps, tipos):
    n = 0
    v = 0.0
    for c in (comps or {}).values():
        if isinstance(c, dict) and c.get("tipo") in tipos:
            n += 1
            try:
                v += float(c.get("valor", 0) or 0)
            except Exception:
                pass
    return n, v

def _fmt_rs(v):
    return ("R$ %.2f" % v).replace(".", ",")

async def vendidos(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    try:
        bot_d = load_usos()
    except Exception as e:
        await update.message.reply_text(f"⚠️ Não consegui ler os dados: {str(e)[:120]}")
        return
    passe_d = load_usos_passe()
    cb = (bot_d or {}).get("comprovantes", {}) or {}
    cp = (passe_d or {}).get("comprovantes", {}) or {}

    def linha(emoji, nome, comps, tipos, sempre=True):
        n, v = _contar_comprovantes(comps, tipos)
        if n == 0 and not sempre:
            return ""
        return f"{emoji} {nome}: {n} ({_fmt_rs(v)})\n"

    texto = "📊 VENDIDOS\n\n"
    texto += linha("👍", "Likes", cb, ("likes",))
    texto += linha("🎫", "Passes", cp, ("passe",))
    texto += linha("🧑", "Personagens", cp, ("personagem",))
    texto += linha("👕", "Trajes", cp, ("traje",))
    texto += linha("🎭", "Emotes", cp, ("emote",))
    texto += linha("🧥", "Conjuntos", cp, ("conjunto",), False)
    texto += linha("🎟", "Codiguins", cp, ("codiguin",), False)
    texto += "\n🤝 MODO VIP\n"
    texto += linha("📦", "Lotes de passes", cp, ("passe_lote",))
    texto += linha("💳", "Mensalidades", cp, ("mensalidade_vip",))
    texto += linha("♻️", "Reativações", cp, ("reativacao_vip",))
    texto += "\nConta os comprovantes guardados. Vendas antigas sem comprovante não entram."
    await update.message.reply_text(texto)

app.add_handler(CommandHandler("vendidos", vendidos))

async def linkzap(update, context):
    import re as _re
    from urllib.parse import quote as _quote
    dono_cmd = eh_dono(update.message.from_user.id)
    partes = (update.message.text or "").split(None, 1)
    resto = partes[1].strip() if len(partes) > 1 else ""
    if not resto:
        await update.message.reply_text(
            "Uso: /linkzap <numero> <frase>\n"
            "Exemplo: /linkzap 82999999999 Olá, tudo bem?"
            + ("\nSem número, usa o seu WhatsApp: /linkzap <frase>" if dono_cmd else "")
        )
        return
    m = _re.match(r"(\S+)\s*(.*)", resto, _re.S)
    primeiro, msg = m.group(1), m.group(2).strip()
    digitos = _re.sub(r"\D", "", primeiro)
    if _re.fullmatch(r"[+\d()\-]+", primeiro) and 10 <= len(digitos) <= 13:
        numero = digitos
        if len(numero) in (10, 11):
            numero = "55" + numero
    elif dono_cmd:
        numero = "5582988631900"
        msg = resto
    else:
        await update.message.reply_text("❌ Informe o número com DDD. Exemplo: /linkzap 82999999999 Olá, tudo bem?")
        return
    msg = msg[:1000]
    link = "https://wa.me/" + numero
    if msg:
        link += "?text=" + _quote(msg, safe="")
    texto = "🔗 Link pronto:\n\n`" + link + "`\n\n📱 Número: +" + numero
    try:
        await update.message.reply_text(texto, parse_mode="Markdown", disable_web_page_preview=True)
    except Exception:
        await update.message.reply_text("🔗 Link pronto:\n\n" + link + "\n\n📱 Número: +" + numero)

app.add_handler(CommandHandler("linkzap", linkzap))

_AVISO_MENS_ENVIADOS = set()
_ENCURTAR_ULTIMO = {}
_LINK_PASSE_VIP = "https://site-rebelde-ff.vercel.app/passe.html"
_LINK_LIKE_VIP = "https://rebelde-ff.vercel.app"

def _parse_dt_mens(s):
    import datetime as _d
    if not s:
        return None
    t = str(s).strip().replace(" ", "T")
    try:
        return _d.datetime.strptime(t[:19], "%Y-%m-%dT%H:%M:%S")
    except Exception:
        pass
    try:
        return _d.datetime.strptime(t[:10], "%Y-%m-%d")
    except Exception:
        return None

def _texto_aviso_mens(tipo, dias, data_txt):
    d = "1 dia" if dias == 1 else f"{dias} dias"
    if tipo == "like":
        onde = f"Renove pelo site de likes ({_LINK_LIKE_VIP}): entre como revendedor e toque em Pagar mensalidade."
    else:
        onde = f"Renove na área VIP do site de passe: {_LINK_PASSE_VIP}"
    return (
        f"⏰ Sua mensalidade de revendedor vence em {d} ({data_txt}).\n"
        f"Valor: R$ 7,00.\n{onde}\n"
        f"Se vencer, você perde os preços de revendedor até renovar."
    )

async def aviso_mensalidade(context):
    import asyncio, math
    import datetime as _d
    agora = _d.datetime.utcnow()
    avisados = []
    falhas = []
    for tipo, loader, saver in (("site", load_vip_site, save_vip_site), ("like", load_vip_like, save_vip_like)):
        try:
            dados = await asyncio.to_thread(loader)
        except Exception as e:
            print(f"[AVISO_MENS] erro ao carregar {tipo}: {e}")
            continue
        alvos = []
        for k, v in (dados or {}).items():
            if not isinstance(v, dict) or not v.get("autorizado") or v.get("suspenso"):
                continue
            exp = _parse_dt_mens(v.get("mensalidade_ate"))
            if not exp:
                continue
            resta = (exp - agora).total_seconds()
            if resta <= 0 or resta > 3 * 86400:
                continue
            marca = str(v.get("mensalidade_ate"))
            if v.get("aviso_mensalidade_para") == marca or (tipo, k, marca) in _AVISO_MENS_ENVIADOS:
                continue
            alvos.append((k, v.get("nome") or v.get("name") or "sem nome", marca, exp, resta))
        ok_ids = []
        for k, nome, marca, exp, resta in alvos:
            dias = max(1, math.ceil(resta / 86400))
            data_txt = (exp - _d.timedelta(hours=3)).strftime("%d/%m")
            _AVISO_MENS_ENVIADOS.add((tipo, k, marca))
            try:
                await context.bot.send_message(chat_id=int(k), text=_texto_aviso_mens(tipo, dias, data_txt))
                ok_ids.append((k, marca))
                avisados.append(f"{nome} ({k}, {tipo})")
            except Exception:
                falhas.append(f"{nome} ({k}, {tipo})")
        if ok_ids:
            try:
                fresco = await asyncio.to_thread(loader)
                mudou = False
                for k, marca in ok_ids:
                    inf = (fresco or {}).get(k)
                    if isinstance(inf, dict) and str(inf.get("mensalidade_ate")) == marca:
                        inf["aviso_mensalidade_para"] = marca
                        mudou = True
                if mudou:
                    await asyncio.to_thread(saver, fresco)
            except Exception as e:
                print(f"[AVISO_MENS] erro ao gravar marca {tipo}: {e}")
    if avisados or falhas:
        linhas = ["⏰ Avisos de mensalidade (vence em até 3 dias)"]
        if avisados:
            linhas.append("✅ Avisados: " + ", ".join(avisados))
        if falhas:
            linhas.append("📵 Sem entrega (precisam apertar Iniciar no bot): " + ", ".join(falhas))
        try:
            await context.bot.send_message(chat_id=int(DONO_ID), text="\n".join(linhas)[:4000])
        except Exception:
            pass
    return len(avisados), len(falhas)

async def avisomensalidade(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if context.args and context.args[0].lower() == "teste":
        await update.message.reply_text(_texto_aviso_mens("site", 3, "00/00") + "\n\n(exemplo: VIP do site de passe)")
        await update.message.reply_text(_texto_aviso_mens("like", 3, "00/00") + "\n\n(exemplo: revendedor de likes)")
        return
    await update.message.reply_text("🔎 Conferindo mensalidades...")
    try:
        a, f = await aviso_mensalidade(context)
    except Exception as e:
        await update.message.reply_text("⚠️ Erro ao conferir: " + str(e)[:150])
        return
    await update.message.reply_text(f"✅ Avisados agora: {a}\n📵 Sem entrega: {f}")

async def qr_cmd(update, context):
    partes = (update.message.text or "").split(None, 1)
    texto = partes[1].strip() if len(partes) > 1 else ""
    if not texto:
        await update.message.reply_text("Uso: /qr <texto ou link>\nExemplo: /qr https://rebelde-ff.vercel.app")
        return
    if len(texto) > 1000:
        await update.message.reply_text("❌ Texto muito grande (máximo 1000 caracteres).")
        return
    try:
        import io
        import segno
    except ImportError:
        await update.message.reply_text("⚠️ QR indisponível no momento (biblioteca ainda não instalada).")
        return
    try:
        buf = io.BytesIO()
        segno.make(texto, error="m", micro=False).save(buf, kind="png", scale=10, border=4)
        buf.seek(0)
        buf.name = "qr.png"
        legenda = texto if len(texto) <= 200 else texto[:197] + "..."
        await update.message.reply_photo(photo=buf, caption=legenda)
    except Exception as e:
        print(f"[QR] erro: {e}")
        await update.message.reply_text("⚠️ Não consegui gerar o QR Code.")

async def encurtar(update, context):
    import asyncio, time as _t
    partes = (update.message.text or "").split(None, 1)
    resto = partes[1].strip() if len(partes) > 1 else ""
    if not resto:
        await update.message.reply_text("Uso: /encurtar <link>\nExemplo: /encurtar https://rebelde-ff.vercel.app/passe.html")
        return
    url = resto.split()[0]
    uid = update.message.from_user.id
    agora = _t.time()
    if not eh_dono(uid) and agora - _ENCURTAR_ULTIMO.get(uid, 0) < 15:
        await update.message.reply_text("⏳ Aguarde alguns segundos e tente de novo.")
        return
    _ENCURTAR_ULTIMO[uid] = agora
    if not url.lower().startswith(("http://", "https://")):
        url = "https://" + url
    if len(url) > 2000 or "." not in url:
        await update.message.reply_text("❌ Link inválido.")
        return
    try:
        r = await asyncio.to_thread(lambda: _req.get("https://is.gd/create.php", params={"format": "simple", "url": url}, timeout=10))
        curto = (r.text or "").strip()
    except Exception as e:
        print(f"[ENCURTAR] erro: {e}")
        await update.message.reply_text("⚠️ Serviço de encurtar fora do ar. Tente de novo em instantes.")
        return
    if r.status_code == 200 and curto.startswith("http"):
        await update.message.reply_text("🔗 Link curto:\n" + curto, disable_web_page_preview=True)
    else:
        await update.message.reply_text("❌ Não consegui encurtar esse link. " + curto[:120])

app.add_handler(CommandHandler("avisomensalidade", avisomensalidade))
app.add_handler(CommandHandler("qr", qr_cmd))
app.add_handler(CommandHandler("encurtar", encurtar))

async def isentovip(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text(
            "Uso: /isentovip <id_telegram>\n"
            "Para remover a isenção: /isentovip <id_telegram> nao\n"
            "Isento = nunca é suspenso por falta de estoque."
        )
        return
    alvo = str(context.args[0]).strip()
    remover = len(context.args) > 1 and context.args[1].lower() in ("nao", "não", "off", "remover")
    dados = load_vip_site()
    info = dados.get(alvo)
    if not isinstance(info, dict):
        await update.message.reply_text("❌ ID " + alvo + " não está na lista VIP do site.")
        return
    if remover:
        info.pop("isento", None)
    else:
        info["isento"] = True
        info.pop("sem_estoque_desde", None)
    dados[alvo] = info
    r = save_vip_site(dados)
    if r is False:
        await update.message.reply_text("⚠️ Não consegui salvar. Tente de novo em alguns segundos.")
        return
    nome = info.get("nome") or info.get("name") or "sem nome"
    if remover:
        await update.message.reply_text("✅ " + str(nome) + " (" + alvo + ") deixou de ser isento.")
    else:
        await update.message.reply_text("✅ " + str(nome) + " (" + alvo + ") agora é ISENTO: não será suspenso por falta de estoque.")

app.add_handler(CommandHandler("isentovip", isentovip))

def _fazer_backup_gist():
    import datetime as _dt
    gid = _gist()
    r = _req.get(f"https://api.github.com/gists/{gid}", headers=_gh(), timeout=20)
    r.raise_for_status()
    arquivos = r.json().get("files", {})
    conteudo_bot = (arquivos.get(GIST_FILENAME) or {}).get("content", "{}")
    conteudo_passe = (arquivos.get("usos_passe.json") or {}).get("content", "{}")

    rl = _req.get("https://api.github.com/gists", headers=_gh(), timeout=20)
    rl.raise_for_status()
    backup_id = None
    for g in rl.json():
        if "backup_usos_bot.json" in (g.get("files") or {}):
            backup_id = g["id"]
            break

    agora = _dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    payload = {
        "description": "Backup Rebelde FF - " + agora,
        "public": False,
        "files": {
            "backup_usos_bot.json": {"content": conteudo_bot},
            "backup_usos_passe.json": {"content": conteudo_passe},
        },
    }
    if backup_id:
        rr = _req.patch(f"https://api.github.com/gists/{backup_id}", headers=_gh(), json=payload, timeout=20)
    else:
        rr = _req.post("https://api.github.com/gists", headers=_gh(), json=payload, timeout=20)
    rr.raise_for_status()
    return rr.json().get("html_url", ""), agora

async def backupgist(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    await update.message.reply_text("🔄 Fazendo backup...")
    try:
        link, agora = await context.application.create_task(
            __import__("asyncio").to_thread(_fazer_backup_gist)
        )
        await update.message.reply_text(f"✅ Backup feito ({agora})\n🔗 {link}")
    except Exception as e:
        await update.message.reply_text(f"⚠️ Erro ao fazer backup: {str(e)[:150]}")

async def backup_diario(context):
    try:
        import asyncio
        link, agora = await asyncio.to_thread(_fazer_backup_gist)
        print(f"[BACKUP_DIARIO] ok em {agora}: {link}")
    except Exception as e:
        print(f"[BACKUP_DIARIO] erro: {e}")

app.add_handler(CommandHandler("backupgist", backupgist))

def load_cupons():
    usos = load_usos()
    return usos.get("cupons", {})

def save_cupons(cupons):
    usos = load_usos()
    usos["cupons"] = cupons
    return save_usos(usos)

PRODUTOS_VALIDOS_CUPOM = {"passe", "traje", "emote", "personagem", "likes", "vip", "tudo"}

async def addcupom(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if len(context.args) < 3:
        await update.message.reply_text(
            "Uso: /addcupom <codigo> <percentual> <limite_pessoas> [produto]\n"
            "Exemplo: /addcupom FFVENDAS 15 10\n"
            "Exemplo so pro passe: /addcupom SOPASSE 15 10 passe\n"
            "produto: passe, traje, emote, personagem, likes, vip ou tudo (padrao: tudo)"
        )
        return
    codigo = context.args[0].strip().upper()
    try:
        pct = float(context.args[1].replace(",", "."))
        limite = int(context.args[2])
    except ValueError:
        await update.message.reply_text("❌ Percentual e limite precisam ser números. Exemplo: /addcupom FFVENDAS 15 10")
        return
    if pct <= 0 or pct >= 90:
        await update.message.reply_text("❌ Percentual deve ser entre 1 e 89.")
        return
    if limite <= 0:
        await update.message.reply_text("❌ Limite de pessoas deve ser maior que 0.")
        return
    produto = context.args[3].strip().lower() if len(context.args) > 3 else "tudo"
    if produto not in PRODUTOS_VALIDOS_CUPOM:
        await update.message.reply_text("❌ Produto inválido. Use: " + ", ".join(sorted(PRODUTOS_VALIDOS_CUPOM)))
        return
    cupons = load_cupons()
    cupons[codigo] = {
        "percentual": pct,
        "limite_pessoas": limite,
        "produto": produto,
        "usados_por": cupons.get(codigo, {}).get("usados_por", []),
        "ativo": True,
    }
    r = save_cupons(cupons)
    if r is False:
        await update.message.reply_text("⚠️ Não consegui salvar. Tente de novo em alguns segundos.")
        return
    alvo_txt = "todos os produtos" if produto == "tudo" else produto
    await update.message.reply_text(
        f"✅ Cupom {codigo} criado: {pct:g}% off em {alvo_txt}, válido pra {limite} pessoas (1 uso cada)."
    )

async def removecupom(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /removecupom <codigo>")
        return
    codigo = context.args[0].strip().upper()
    cupons = load_cupons()
    if codigo not in cupons:
        await update.message.reply_text(f"❌ Cupom {codigo} não existe.")
        return
    cupons[codigo]["ativo"] = False
    save_cupons(cupons)
    await update.message.reply_text(f"✅ Cupom {codigo} desativado.")

async def listcupons(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    cupons = load_cupons()
    if not cupons:
        await update.message.reply_text("Nenhum cupom cadastrado ainda.")
        return
    linhas = ["🎟 Cupons:"]
    for cod, c in cupons.items():
        if not isinstance(c, dict):
            continue
        usados = len(c.get("usados_por", []))
        limite = c.get("limite_pessoas", 0)
        status = "✅ ativo" if c.get("ativo") else "❌ desativado"
        if c.get("ativo") and limite and usados >= limite:  # _ESGOTADO_LIST
            status = "⛔ esgotado"
        linhas.append(f"{cod}: {c.get('percentual', 0):g}% off | {c.get('produto', 'tudo')} | {usados}/{limite} usos | {status}")
    bloco = ""
    for l in linhas:
        if len(bloco) + len(l) + 1 > 3500:
            await update.message.reply_text(bloco)
            bloco = ""
        bloco += l + "\n"
    if bloco:
        await update.message.reply_text(bloco)

app.add_handler(CommandHandler("addcupom", addcupom))
app.add_handler(CommandHandler("removecupom", removecupom))
async def delcupom(update, context):  # _DELCUPOM
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ Apenas o dono pode usar esse comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /delcupom <codigo>")
        return
    cupons = load_cupons()
    cod = context.args[0].strip()
    if cod not in cupons:
        cod = cod.upper()
    if cod not in cupons:
        await update.message.reply_text("❌ Cupom " + cod + " não existe.")
        return
    cupons.pop(cod, None)
    save_cupons(cupons)
    await update.message.reply_text("🗑️ Cupom " + cod + " excluído.")


async def limparcupons(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ Apenas o dono pode usar esse comando.")
        return
    cupons = load_cupons()
    apagar = [k for k, v in cupons.items() if isinstance(v, dict) and v.get("ativo") is False]
    if not apagar:
        await update.message.reply_text("Nenhum cupom desativado pra limpar.")
        return
    for k in apagar:
        cupons.pop(k, None)
    save_cupons(cupons)
    await update.message.reply_text("🗑️ " + str(len(apagar)) + " cupons desativados excluídos: " + ", ".join(apagar))


app.add_handler(CommandHandler("listcupons", listcupons))
app.add_handler(CommandHandler("delcupom", delcupom))
app.add_handler(CommandHandler("limparcupons", limparcupons))


CMP_CAT, CMP_PROD, CMP_NOME, CMP_UID, CMP_WHATS, CMP_CUPOM = range(100, 106)
SITE_LIKES = "https://rebelde-ff.vercel.app"
SITE_PASSE = "https://site-rebelde-ff.vercel.app"

CMP_PACOTES_LIKES = [
    ("p200", "200 likes - R$ 1,50"), ("p400", "400 likes - R$ 3,00"),
    ("p600", "600 likes - R$ 4,50"), ("p800", "800 likes - R$ 6,00"),
    ("p1000", "1.000 likes - R$ 7,50"), ("p2000", "2.000 likes - R$ 15,00"),
    ("p3000", "3.000 likes - R$ 22,50"), ("p4000", "4.000 likes - R$ 30,00"),
    ("p5000", "5.000 likes - R$ 37,50"), ("p10000", "10.000 likes - R$ 75,00"),
    ("vip_semanal", "Plano Semanal - R$ 10,50"), ("vip_mensal", "Plano Mensal - R$ 45,00"),
]
CMP_MODELOS_TRAJE = [
    ("branco", "Ninja Branco"), ("preto", "Ninja Preto"), ("diabinha", "Diabinha"),
    ("anjinha", "Anjinha"), ("astronauta", "Astronauta"), ("spacefarer", "Spacefarer"),
    ("velho_rabujento", "Velho Rabujento"),
]

CMP_TXT_CAT = "🛒 *O que você quer comprar?*"
CMP_TXT_NOME = "👤 Agora, digite seu *nome*:"
CMP_TXT_UID = "🆔 Agora digite o *UID* (ID do jogo):"
CMP_TXT_WHATS = "📱 Agora digite seu *WhatsApp* com DDD (ex: 11999998888):"
CMP_TXT_CUPOM = "🎟 Se tiver um *cupom de desconto*, digite agora.\nSe não tiver, mande /pular"

def _cmp_voltar(destino):
    return [InlineKeyboardButton("⬅️ Voltar", callback_data="cmpvoltar_" + destino)]

def _cmp_kb_categorias():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💜 Likes / Planos", callback_data="cmpcat_likes")],
        [InlineKeyboardButton("🎫 Passe Booyah - R$ 6,00", callback_data="cmpcat_passe")],
        [InlineKeyboardButton("👕 Traje", callback_data="cmpcat_traje")],
        [InlineKeyboardButton("🎭 Emote", callback_data="cmpcat_emote")],
        [InlineKeyboardButton("🧑 Personagem (pacote de 50) - R$ 4,00", callback_data="cmpcat_personagem")],
    ])

async def comprar_start(update, context):
    if update.effective_chat.type != "private":
        await update.message.reply_text(f"🔒 Faça sua compra no privado: https://t.me/{context.bot.username}?start=comprar")
        return ConversationHandler.END
    context.user_data["comprar"] = {}
    m = await update.message.reply_text(CMP_TXT_CAT, reply_markup=_cmp_kb_categorias(), parse_mode="Markdown")
    context.user_data["comprar"]["_msg_id"] = m.message_id
    return CMP_CAT

async def comprar_pede_nome(update_or_query, context, editar=False):
    markup = InlineKeyboardMarkup([_cmp_voltar("nome")])
    if editar:
        await update_or_query.edit_message_text(CMP_TXT_NOME, reply_markup=markup, parse_mode="Markdown")
        context.user_data["comprar"]["_msg_id"] = update_or_query.message.message_id
    else:
        m = await update_or_query.message.reply_text(CMP_TXT_NOME, reply_markup=markup, parse_mode="Markdown")
        context.user_data["comprar"]["_msg_id"] = m.message_id
    return CMP_NOME

async def _cmp_mostrar_produtos(query, context, cat):
    if cat == "likes":
        kb = [[InlineKeyboardButton(label, callback_data="cmpprod_" + pid)] for pid, label in CMP_PACOTES_LIKES]
        kb.append(_cmp_voltar("prod"))
        await query.edit_message_text("💜 Escolha o pacote:", reply_markup=InlineKeyboardMarkup(kb))
        return CMP_PROD
    if cat == "traje":
        kb = [[InlineKeyboardButton(f"{nome_m} - R$ 20,00", callback_data="cmpprod_" + mid)] for mid, nome_m in CMP_MODELOS_TRAJE]
        kb.append(_cmp_voltar("prod"))
        await query.edit_message_text("👕 Escolha o modelo:", reply_markup=InlineKeyboardMarkup(kb))
        return CMP_PROD
    if cat == "emote":
        try:
            r = requests.get(SITE_PASSE + "/api/emotes-list", timeout=15)
            dados_e = r.json()
            lista_e = dados_e.get("emotes") or dados_e.get("result") or []
            if not lista_e:
                raise ValueError("vazio")
        except Exception:
            await query.edit_message_text("⚠️ Não consegui carregar a lista de emotes agora. Tente de novo em instantes.", reply_markup=InlineKeyboardMarkup([_cmp_voltar("prod")]))
            return CMP_PROD
        kb = []
        for em in lista_e[:20]:
            slug_e = em.get("slug") or em.get("id")
            nome_e = em.get("nome") or em.get("name") or slug_e
            preco_e = em.get("preco") or em.get("valor") or ""
            if not slug_e:
                continue
            label = f"{nome_e} - R$ {preco_e}" if preco_e else str(nome_e)
            kb.append([InlineKeyboardButton(label, callback_data="cmpprod_" + str(slug_e))])
        if not kb:
            await query.edit_message_text("⚠️ Nenhum emote disponível agora.", reply_markup=InlineKeyboardMarkup([_cmp_voltar("prod")]))
            return CMP_PROD
        kb.append(_cmp_voltar("prod"))
        await query.edit_message_text("🎭 Escolha o emote:", reply_markup=InlineKeyboardMarkup(kb))
        return CMP_PROD
    return CMP_CAT

async def comprar_cat_choice(update, context):
    query = update.callback_query
    await query.answer()
    cat = query.data.replace("cmpcat_", "")
    context.user_data["comprar"] = {"categoria": cat, "_msg_id": query.message.message_id}
    if cat in ("likes", "traje", "emote"):
        return await _cmp_mostrar_produtos(query, context, cat)
    if cat in ("passe", "personagem"):
        context.user_data["comprar"]["tipo"] = cat
        return await comprar_pede_nome(query, context, editar=True)
    return ConversationHandler.END

async def comprar_prod_choice(update, context):
    query = update.callback_query
    await query.answer()
    valor_cb = query.data.replace("cmpprod_", "")
    d = context.user_data.setdefault("comprar", {})
    cat = d.get("categoria")
    if cat == "likes":
        d["packageId"] = valor_cb
    elif cat == "traje":
        d["tipo"] = "traje"
        d["modelo"] = valor_cb
    elif cat == "emote":
        d["tipo"] = "emote"
        d["slug"] = valor_cb
    return await comprar_pede_nome(query, context, editar=True)

async def comprar_voltar(update, context):
    query = update.callback_query
    d = context.user_data.setdefault("comprar", {})
    if d.get("_msg_id") and query.message.message_id != d["_msg_id"]:
        await query.answer("Esse botão expirou. Use o último menu.")
        return
    await query.answer()
    de = query.data.replace("cmpvoltar_", "")
    if de == "prod" or (de == "nome" and d.get("categoria") not in ("likes", "traje", "emote")):
        context.user_data["comprar"] = {"_msg_id": query.message.message_id}
        await query.edit_message_text(CMP_TXT_CAT, reply_markup=_cmp_kb_categorias(), parse_mode="Markdown")
        return CMP_CAT
    if de == "nome":
        return await _cmp_mostrar_produtos(query, context, d.get("categoria"))
    if de == "uid":
        return await comprar_pede_nome(query, context, editar=True)
    if de == "whats":
        await query.edit_message_text(CMP_TXT_UID, reply_markup=InlineKeyboardMarkup([_cmp_voltar("uid")]), parse_mode="Markdown")
        return CMP_UID
    if de == "cupom":
        await query.edit_message_text(CMP_TXT_WHATS, reply_markup=InlineKeyboardMarkup([_cmp_voltar("whats")]), parse_mode="Markdown")
        return CMP_WHATS
    return CMP_CAT

async def comprar_nome(update, context):
    nome = (update.message.text or "").strip()
    if not nome:
        await update.message.reply_text("❌ Digite um nome válido.")
        return CMP_NOME
    context.user_data["comprar"]["nome"] = nome[:60]
    m = await update.message.reply_text(CMP_TXT_UID, reply_markup=InlineKeyboardMarkup([_cmp_voltar("uid")]), parse_mode="Markdown")
    context.user_data["comprar"]["_msg_id"] = m.message_id
    return CMP_UID

async def comprar_uid(update, context):
    uid_txt = (update.message.text or "").strip()
    if not uid_txt.isdigit():
        await update.message.reply_text("❌ O UID deve conter só números. Tente de novo:")
        return CMP_UID
    context.user_data["comprar"]["uid"] = uid_txt
    m = await update.message.reply_text(CMP_TXT_WHATS, reply_markup=InlineKeyboardMarkup([_cmp_voltar("whats")]), parse_mode="Markdown")
    context.user_data["comprar"]["_msg_id"] = m.message_id
    return CMP_WHATS

async def comprar_whats(update, context):
    w = re.sub(r"\D", "", update.message.text or "")
    if len(w) not in (10, 11):
        await update.message.reply_text("❌ Número inválido. Digite com DDD, ex: 11999998888")
        return CMP_WHATS
    context.user_data["comprar"]["whatsapp"] = w
    m = await update.message.reply_text(CMP_TXT_CUPOM, reply_markup=InlineKeyboardMarkup([_cmp_voltar("cupom")]), parse_mode="Markdown")
    context.user_data["comprar"]["_msg_id"] = m.message_id
    return CMP_CUPOM

async def comprar_gerar(update, context, cupom_txt):
    d = context.user_data.get("comprar", {})
    cat = d.get("categoria")
    aviso = await update.message.reply_text("⏳ Gerando o PIX...")
    try:
        if cat == "likes":
            url_pix = SITE_LIKES + "/api/create-pix"
            payload = {"uid": d["uid"], "packageId": d["packageId"], "nome": d["nome"], "whatsapp": d["whatsapp"]}
        else:
            url_pix = SITE_PASSE + "/api/create-pix-passe"
            payload = {"tipo": d.get("tipo"), "uid": d["uid"], "nome": d["nome"], "whatsapp": d["whatsapp"]}
            if d.get("modelo"):
                payload["modelo"] = d["modelo"]
            if d.get("slug"):
                payload["slug"] = d["slug"]
        if cupom_txt:
            payload["cupom"] = cupom_txt.strip().upper()
        resp = requests.post(url_pix, json=payload, timeout=25)
        data = resp.json()
    except Exception as e:
        await aviso.edit_text(f"⚠️ Erro ao gerar o PIX: {str(e)[:150]}")
        return ConversationHandler.END
    if not resp.ok or not data.get("qrCodeBase64"):
        await aviso.edit_text(f"❌ Não foi possível gerar o PIX: {data.get('erro', 'erro desconhecido')}")
        return ConversationHandler.END
    try:
        img_bytes = base64.b64decode(data["qrCodeBase64"])
        buf = io.BytesIO(img_bytes)
        buf.name = "pix.png"
        await update.message.reply_photo(photo=buf, caption="📷 Escaneie o QR Code pra pagar")
    except Exception:
        pass
    await update.message.reply_text("📋 Código PIX copia e cola:\n\n`" + data.get("qrCode", "") + "`", parse_mode="Markdown")
    await aviso.delete()
    payment_id = data.get("paymentId")
    if payment_id:
        context.job_queue.run_repeating(
            comprar_checar_pagamento, interval=8, first=8,
            data={"payment_id": payment_id, "chat_id": update.effective_chat.id, "tentativas": 0},
            name=f"comprar_{payment_id}",
        )
    context.user_data["comprar"] = {}
    return ConversationHandler.END

async def comprar_cupom(update, context):
    return await comprar_gerar(update, context, (update.message.text or "").strip())

async def comprar_pular(update, context):
    return await comprar_gerar(update, context, None)

async def comprar_checar_pagamento(context):
    job = context.job
    job.data["tentativas"] += 1
    if job.data["tentativas"] > 70:
        try:
            await context.bot.send_message(chat_id=job.data["chat_id"], text="⌛ Tempo esgotado pra esse PIX. Use /comprar pra tentar de novo.")
        except Exception:
            pass
        job.schedule_removal()
        return
    try:
        r = requests.get(SITE_PASSE + "/api/check-payment", params={"id": job.data["payment_id"]}, timeout=15)
        info = r.json()
    except Exception:
        return
    if info.get("status") == "approved":
        try:
            await context.bot.send_message(chat_id=job.data["chat_id"], text="✅ Pagamento confirmado! Seu produto está sendo entregue.")
        except Exception:
            pass
        job.schedule_removal()

async def comprar_cancelar(update, context):
    context.user_data["comprar"] = {}
    await update.message.reply_text("❌ Compra cancelada.")
    return ConversationHandler.END

def get_comprar_handler():
    voltar = CallbackQueryHandler(comprar_voltar, pattern="^cmpvoltar_")
    return ConversationHandler(
        entry_points=[CommandHandler("comprar", comprar_start)],
        states={
            CMP_CAT: [CallbackQueryHandler(comprar_cat_choice, pattern="^cmpcat_")],
            CMP_PROD: [CallbackQueryHandler(comprar_prod_choice, pattern="^cmpprod_"), voltar],
            CMP_NOME: [voltar, MessageHandler(filters.TEXT & ~filters.COMMAND, comprar_nome)],
            CMP_UID: [voltar, MessageHandler(filters.TEXT & ~filters.COMMAND, comprar_uid)],
            CMP_WHATS: [voltar, MessageHandler(filters.TEXT & ~filters.COMMAND, comprar_whats)],
            CMP_CUPOM: [
                voltar,
                CommandHandler("pular", comprar_pular),
                MessageHandler(filters.TEXT & ~filters.COMMAND, comprar_cupom),
            ],
        },
        fallbacks=[CommandHandler("cancelarcompra", comprar_cancelar), CommandHandler("comprar", comprar_start)],
        conversation_timeout=1200,
    )

app.add_handler(get_comprar_handler())

app.add_handler(CommandHandler("token", token))
app.add_handler(CommandHandler("sitepasse", sitepasse))
app.add_handler(CommandHandler("sitelike", sitelike))

IA_COOLDOWN = {}

async def ia(update, context):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID):
        valido, restantes, motivo = checar_vip(uid)
        if not valido:
            await update.message.reply_text("❌ Esse comando é exclusivo para VIPs!\n\nEntre em contato com o dono para adquirir.\n📱 (82) 98863-1900 WhatsApp")
            return
    if not context.args:
        await update.message.reply_text("Uso: /ia <pergunta>")
        return
    import time as _time_ia
    _agora_ia = _time_ia.time()
    _ultimo_ia = IA_COOLDOWN.get(uid, 0)
    if _agora_ia - _ultimo_ia < 30:
        _restante_ia = int(30 - (_agora_ia - _ultimo_ia))
        await update.message.reply_text(f"⏳ Aguarde {_restante_ia}s para usar o /ia novamente.")
        return
    IA_COOLDOWN[uid] = _agora_ia
    prompt = " ".join(context.args)
    chat_id = str(update.message.from_user.id)[:6]
    await update.message.reply_text("🤖 Processando sua pergunta...")
    try:
        import requests as req, json
        resp = req.get(
            "https://fluxdevservice.com/api/ia/flux-chat",
            params={"key": FRIFAS_KEY, "prompt": prompt, "chat_id": chat_id, "model": "flux-thinking-search-max"},
            stream=True, timeout=120
        )
        resposta = ""
        for line in resp.iter_lines():
            if line:
                try:
                    data = json.loads(line.decode("utf-8"))
                    if data.get("type") in ("flux-text-start", "flux-text"):
                        resposta += data.get("result", "")
                except:
                    pass
        if resposta:
            await update.message.reply_text(f"🤖 *Flux IA:*\n\n{resposta}", parse_mode="Markdown")
        else:
            await update.message.reply_text("❌ Não obtive resposta da IA. Tente novamente.")
    except Exception as e:
        await update.message.reply_text("🔧 Comando /ia temporariamente indisponível. Tente novamente mais tarde.")

app.add_handler(CommandHandler("ia", ia))

async def listautolike(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ Apenas o dono pode usar esse comando.")
        return
    uids_auto = load_auto()
    if not uids_auto:
        await update.message.reply_text("Nenhum auto-like ativo!")
        return
    msg = "🔄 AUTO-LIKES ATIVOS:\n\n"
    for uid, info in uids_auto.items():
        if isinstance(info, dict):
            msg += f"👤 UID: {uid}\n📅 Dias restantes: {info.get('dias_restantes','?')}\n🗓 Criado em: {info.get('criado_em','?')}\n\n"
        else:
            msg += f"👤 UID: {uid}\n(sem controle de dias)\n\n"
    await update.message.reply_text(msg)

app.add_handler(CommandHandler("listautolike", listautolike))

async def autolikesite(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ Apenas o dono pode usar esse comando.")
        return
    uids_auto_site = load_auto_site()
    if not uids_auto_site:
        await update.message.reply_text("Nenhum auto-like do site ativo!")
        return
    msg = "🌐 AUTO-LIKES DO SITE ATIVOS:\n\n"
    for uid, info in uids_auto_site.items():
        if isinstance(info, dict):
            msg += f"👤 UID: {uid}\n📅 Dias restantes: {info.get('dias_restantes','?')}\n📦 Criado em: {info.get('criado_em','?')}\n\n"
        else:
            msg += f"👤 UID: {uid}\n(sem controle de dias)\n\n"
    await update.message.reply_text(msg)

app.add_handler(CommandHandler("autolikesite", autolikesite))

async def acompanhar_cmd(update, context):  # _ACOMPANHAR
    import secrets
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ Apenas o dono pode usar esse comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /acompanhar <uid do Free Fire>")
        return
    uid = context.args[0].strip()
    todos = load_auto_site()
    info = todos.get(uid)
    if not info or not isinstance(info, dict):
        await update.message.reply_text("❌ Esse UID não tem pedido do site ativo.")
        return
    codigo = info.get("codigo_acomp")
    if not codigo:
        codigo = secrets.token_hex(6)
        info["codigo_acomp"] = codigo
        todos[uid] = info
        save_auto_site(todos)
    base = (os.environ.get("SITE_URL") or "").rstrip("/")
    if not base:
        await update.message.reply_text("⚠️ Falta a variável SITE_URL no Render (endereço do site).")
        return
    await update.message.reply_text("📦 Acompanhamento do UID " + uid + ":\n" + base + "/acompanhar.html#" + codigo)


async def resumoautolike(update, context):  # _RESUMO_V2
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ Apenas o dono pode usar esse comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /resumoautolike <uid>")
        return
    uid = context.args[0]
    uids_auto = load_auto()
    uids_auto_site = load_auto_site()
    info = uids_auto.get(uid) or uids_auto_site.get(uid)
    if not info or not isinstance(info, dict):
        await update.message.reply_text("❌ UID não encontrado ou sem histórico.")
        return
    historico = info.get("historico", {})
    if not historico:
        await update.message.reply_text("Nenhum registro de likes ainda para esse UID.")
        return
    dias_semana = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]
    nick = info.get("nick")  # _NICK_SALVA
    if not nick:
        nick = await asyncio.to_thread(_nick_de_qualquer_fonte, uid)
        if nick:
            try:
                info["nick"] = nick
                if uid in uids_auto:
                    uids_auto[uid] = info
                    save_auto(uids_auto)
                else:
                    uids_auto_site[uid] = info
                    save_auto_site(uids_auto_site)
            except Exception as e:
                print("[RESUMO] salvar nick falhou: " + type(e).__name__)
        else:
            print("[RESUMO] nick nao encontrado para " + str(uid))
            nick = "?"
    linhas = ["📊 RESUMO AUTO-LIKE", "👤 Jogador: " + str(nick), "🆔 UID: " + str(uid)]
    if info.get("likes_antes") is not None:
        linhas.append("📈 Likes antes: " + str(info.get("likes_antes")))
    if info.get("likes_depois") is not None:
        linhas.append("✅ Likes depois: " + str(info.get("likes_depois")))
    try:
        total = sum(int(v) for v in historico.values())
        linhas.append("🚀 Total enviado: " + str(total) + " em " + str(len(historico)) + " dias")
    except Exception:
        pass
    if info.get("expirado"):
        linhas.append("⚠️ Plano expirado (historico some em 24h)")
    elif info.get("dias_restantes") is not None:
        linhas.append("⏳ Dias restantes: " + str(info.get("dias_restantes")))
    linhas.append("")
    for data_str in sorted(historico.keys(), key=lambda d: datetime.strptime(d, "%d/%m/%Y")):
        data_obj = datetime.strptime(data_str, "%d/%m/%Y")
        linhas.append("📅 " + data_str + " (" + dias_semana[data_obj.weekday()] + "): " + str(historico[data_str]) + " likes")
    texto = "\n".join(linhas)
    for i in range(0, len(texto), 3900):
        await update.message.reply_text(texto[i:i + 3900])

app.add_handler(CommandHandler("resumoautolike", resumoautolike))
app.add_handler(CommandHandler("acompanhar", acompanhar_cmd))

async def ytmp3(update, context):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID):
        valido, restantes, motivo = checar_vip(uid)
        if not valido:
            await update.message.reply_text("❌ Esse comando é exclusivo para VIPs!\n\nEntre em contato com o dono para adquirir.\n📱 (82) 98863-1900 WhatsApp")
            return
    if not context.args:
        await update.message.reply_text("Uso: /ytmp3 <nome ou link do video>")
        return
    query = " ".join(context.args)
    msg_id = str(update.message.message_id)
    usos = load_usos()
    processados = usos.get("processados_ytmp3", [])
    if msg_id in processados:
        return
    processados.append(msg_id)
    if len(processados) > 100:
        processados = processados[-100:]
    usos["processados_ytmp3"] = processados
    save_usos(usos)
    await update.message.reply_text("🎵 Processando áudio, aguarde...")
    try:
        resp = requests.get(f"https://fluxdevservice.com/api/download/ytmp3", params={"key": FRIFAS_KEY, "q": query}, timeout=100)
        data = resp.json()
        if data.get("success"):
            d = data["data"]
            media_url = f"https://fluxdevservice.com{d['url']}"
            await update.message.reply_audio(audio=media_url, caption=f"🎵 Áudio baixado com sucesso!")
        else:
            await update.message.reply_text(f"❌ Erro: {data.get('message','Não foi possível processar')}")
    except Exception as e:
        erro_msg = await update.message.reply_text(f"❌ Erro: {str(e)}")
        await asyncio.sleep(8)
        try:
            await erro_msg.delete()
        except Exception:
            pass

async def ytmp4(update, context):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID):
        valido, restantes, motivo = checar_vip(uid)
        if not valido:
            await update.message.reply_text("❌ Esse comando é exclusivo para VIPs!\n\nEntre em contato com o dono para adquirir.\n📱 (82) 98863-1900 WhatsApp")
            return
    if not context.args:
        await update.message.reply_text("Uso: /ytmp4 <nome ou link do video>")
        return
    query = " ".join(context.args)
    await update.message.reply_text("🎬 Processando vídeo, aguarde...")
    try:
        resp = requests.get(f"https://fluxdevservice.com/api/download/ytmp4", params={"key": FRIFAS_KEY, "q": query}, timeout=100)
        data = resp.json()
        if data.get("success"):
            d = data["data"]
            media_url = f"https://fluxdevservice.com{d['url']}"
            await update.message.reply_video(video=media_url, caption=f"🎬 Vídeo baixado com sucesso!")
        else:
            await update.message.reply_text(f"❌ Erro: {data.get('message','Não foi possível processar')}")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")

app.add_handler(CommandHandler("ytmp3", ytmp3))
app.add_handler(CommandHandler("ytmp4", ytmp4))

async def promove(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ Apenas o dono pode usar esse comando.")
        return
    target_id = None
    if update.message.reply_to_message:
        target_id = update.message.reply_to_message.from_user.id
    elif context.args:
        try:
            target_id = int(context.args[0])
        except:
            await update.message.reply_text("Uso: /promove <id> ou responda a mensagem do usuário")
            return
    else:
        await update.message.reply_text("Uso: /promove <id> ou responda a mensagem do usuário")
        return
    try:
        await context.bot.promote_chat_member(
            chat_id=update.effective_chat.id,
            user_id=target_id,
            can_change_info=True,
            can_delete_messages=True,
            can_invite_users=True,
            can_restrict_members=True,
            can_pin_messages=True,
            can_promote_members=False
        )
        await update.message.reply_text(f"✅ Usuário {target_id} promovido a ADM!")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro ao promover: {str(e)}\n\nVerifique se o bot é admin com permissão de promover membros.")

async def rebaixa(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ Apenas o dono pode usar esse comando.")
        return
    target_id = None
    if update.message.reply_to_message:
        target_id = update.message.reply_to_message.from_user.id
    elif context.args:
        try:
            target_id = int(context.args[0])
        except:
            await update.message.reply_text("Uso: /rebaixa <id> ou responda a mensagem do usuário")
            return
    else:
        await update.message.reply_text("Uso: /rebaixa <id> ou responda a mensagem do usuário")
        return
    try:
        await context.bot.promote_chat_member(
            chat_id=update.effective_chat.id,
            user_id=target_id,
            can_change_info=False,
            can_delete_messages=False,
            can_invite_users=False,
            can_restrict_members=False,
            can_pin_messages=False,
            can_promote_members=False
        )
        await update.message.reply_text(f"✅ ADM removido do usuário {target_id}!")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro ao rebaixar: {str(e)}\n\nVerifique se o bot é admin com permissão de promover membros.")

app.add_handler(CommandHandler("promove", promove))
app.add_handler(CommandHandler("rebaixa", rebaixa))


# fix

async def passe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID) and uid not in PASSE_USUARIOS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /passe <uid> <mensagem opcional>\n\nExemplo: /passe 123456789 Aproveite o passe!")
        return
    if uid != str(DONO_ID):
        limite = PASSE_USUARIOS.get(uid)
        if limite is not None and limite <= 0:
            await update.message.reply_text("❌ Você não tem mais envios de passe disponíveis. Fale com o dono.")
            return
    player_id = context.args[0]
    MENSAGEM_PASSE_PADRAO = "𝗢𝗕𝗥𝗜𝗚𝗔𝗗𝗢 𝗣𝗘𝗟𝗔 𝗖𝗢𝗠𝗣𝗥𝗔!\n\n༒ REBELDE  ༒ VENDAS ༒  AGRADECE  PELA COMPRA E SUA CONFIANÇA\n\nAproveite o ( passe booyha ) ✌︎㋡"
    mensagem_passe = " ".join(context.args[1:])[:120] if len(context.args) > 1 else MENSAGEM_PASSE_PADRAO
    context.user_data["passe_mensagem_pendente"] = mensagem_passe
    await update.message.reply_text("🔎 Buscando informações do jogador, aguarde...")
    try:
        resp_info = requests.get(f"https://passe.soyxapasse.com.br/api/v1/consultar/{player_id}", params={"token": PASSE_API_TOKEN}, timeout=40)
        data_info = resp_info.json()
    except Exception:
        await update.message.reply_text("❌ Não foi possível verificar o jogador. Tente novamente.")
        return
    if not data_info.get("success"):
        await update.message.reply_text("❌ Jogador não encontrado. Verifique o UID.")
        return
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    nick = data_info.get("nickname", "?")
    nivel = data_info.get("level", "?")
    regiao = data_info.get("regiao", "?")
    keyboard = [[
        InlineKeyboardButton("✅ Confirmar", callback_data=f"passe_confirm_{player_id}"),
        InlineKeyboardButton("❌ Cancelar", callback_data="passe_cancel")
    ]]
    markup = InlineKeyboardMarkup(keyboard)
    linha_mensagem = f"💬 Mensagem: {mensagem_passe}\n\n" if mensagem_passe else ""
    msg = (
        f"🎁 CONFIRMAR ENVIO PASSE BOOYAH\n\n"
        f"👤 Nick: {nick}\n"
        f"🆔 ID: {player_id}\n"
        f"⭐ Level: {nivel}\n"
        f"🌍 Região: {regiao}\n\n"
        + linha_mensagem +
        f"Confirma o envio do passe para esse jogador?"
    )
    await update.message.reply_text(msg, reply_markup=markup)

async def passe_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "passe_cancel":
        await query.edit_message_text("❌ Envio de passe cancelado.")
        return
    if query.data.startswith("passe_confirm_"):
        player_id = query.data.replace("passe_confirm_", "")
        await query.edit_message_text("📦 Enviando passe, aguarde...")
        try:
            resp = post_com_retry(
                "https://passe.soyxapasse.com.br/api/v1/order",
                headers={
                    "Content-Type": "application/json",
                    "X-Bot-Name": "RebeldeFF"
                },
                json={"token": f"{PASSE_API_TOKEN}:{PASSE_API_SENHA}", "player_id": player_id, "mensagem": context.user_data.get("passe_mensagem_pendente", "")},  # _ORDER_TOKEN_SENHA
                timeout=30
            )
            if resp.status_code != 200 or not resp.text.strip():
                raise Exception(f"API fora do ar (status {resp.status_code}): {resp.text[:200] or 'resposta vazia'}")
            try:
                data = resp.json()
            except ValueError:
                raise Exception(f"API retornou algo inválido (status {resp.status_code}): {resp.text[:200]}")
            if data.get("success"):
                jogador = data.get("jogador", {})
                nick = jogador.get("nickname", player_id)
                nivel = jogador.get("level", "?")
                from datetime import datetime, timezone, timedelta
                agora = datetime.now(timezone(timedelta(hours=-3))).strftime("%d/%m/%Y %H:%M")
                msg = (
                    f"✅ Passe enviado com sucesso!\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"📦 Produto: Passe Booyah 🎗\n"
                    f"👤 Jogador: {nick}\n"
                    f"🆔 UID: {player_id}\n"
                    f"⭐ Nível: {nivel}\n"
                    f"📅 Data: {agora}\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"🏅 OBRIGADO PELA COMPRA!\n"
                    f"༒REBELDE༒ VENDAS"
                )
                uid_solicitante = str(query.from_user.id)
                if uid_solicitante != str(DONO_ID):
                    limite = PASSE_USUARIOS.get(uid_solicitante)
                    if limite is not None:
                        PASSE_USUARIOS[uid_solicitante] = limite - 1
                        try:
                            _usos_v = load_usos()
                            _vip_v = _usos_v.get('vip_site_usuarios', {}) or {}
                            _info_v = _vip_v.get(str(uid_solicitante))
                            if isinstance(_info_v, dict):
                                _info_v['vendas_bot_passe'] = int(_info_v.get('vendas_bot_passe', 0) or 0) + 1
                                _vip_v[str(uid_solicitante)] = _info_v
                                _usos_v['vip_site_usuarios'] = _vip_v
                                save_usos(_usos_v)
                        except Exception as _e_vb:
                            print(f'[VENDAS_BOT_PASSE] erro: {_e_vb}')

                        save_passe_usuarios(PASSE_USUARIOS)
                await query.edit_message_text(msg)
            else:
                await query.edit_message_text(f"❌ {data.get('message', 'Erro ao enviar passe.')}")
        except Exception as e:
            await query.edit_message_text(f"❌ Erro: {str(e)}")

app.add_handler(CommandHandler("passe", passe))

async def consultarpasse(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID) and uid not in PASSE_USUARIOS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /consultarpasse <uid>")
        return
    player_id = context.args[0]
    await update.message.reply_text("🔎 Consultando, aguarde...")
    try:
        resp = requests.get(
            f"https://passe.soyxapasse.com.br/api/v1/consultar/{player_id}",
            params={"token": PASSE_API_TOKEN},
            timeout=30
        )
        data = resp.json()
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")
        return
    if data.get("success"):
        msg = (
            f"🔍 CONSULTA DE JOGADOR\n\n"
            f"👤 Nick: {data.get('nickname', '?')}\n"
            f"🆔 ID: {player_id}\n"
            f"⭐ Level: {data.get('level', '?')}\n"
            f"❤️ Likes: {data.get('curtidas', '?')}\n"
            f"🌍 Região: {data.get('regiao', '?')}"
        )
        await update.message.reply_text(msg)
    else:
        await update.message.reply_text(f"❌ {data.get('message', 'ID não encontrado.')}")

app.add_handler(CommandHandler("consultarpasse", consultarpasse))

async def idgrupo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"🆔 ID deste chat: {update.effective_chat.id}")

app.add_handler(CommandHandler("idgrupo", idgrupo))




app.add_handler(CallbackQueryHandler(passe_callback, pattern="^passe_"))

async def agendar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID) and uid not in PASSE_USUARIOS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /agendar <uid>")
        return
    player_id = context.args[0]
    await update.message.reply_text("🔍 Buscando informações do jogador, aguarde...")
    try:
        resp_info = requests.get(f"https://passe.soyxapasse.com.br/api/v1/consultar/{player_id}", params={"token": PASSE_API_TOKEN}, timeout=40)
        data_info = resp_info.json()
    except Exception:
        await update.message.reply_text("❌ Não foi possível verificar o jogador. Tente novamente.")
        return
    if not data_info.get("success"):
        await update.message.reply_text("❌ Jogador não encontrado. Verifique o UID.")
        return
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    nick = data_info.get("nickname", "?")
    nivel = data_info.get("level", "?")
    regiao = data_info.get("regiao", "?")
    keyboard = [[
        InlineKeyboardButton("✅ Confirmar", callback_data=f"agendar_confirm_{player_id}"),
        InlineKeyboardButton("❌ Cancelar", callback_data="agendar_cancel")
    ]]
    markup = InlineKeyboardMarkup(keyboard)
    msg = (
        f"📅 CONFIRMAR AGENDAMENTO\n\n"
        f"👤 Nick: {nick}\n"
        f"🆔 ID: {player_id}\n"
        f"⭐ Level: {nivel}\n"
        f"🌍 Região: {regiao}\n\n"
        f"Confirma o agendamento para esse jogador?"
    )
    await update.message.reply_text(msg, reply_markup=markup)

async def agendar_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "agendar_cancel":
        await query.edit_message_text("❌ Agendamento cancelado.")
        return
    if query.data.startswith("agendar_confirm_"):
        player_id = query.data.replace("agendar_confirm_", "")
        await query.edit_message_text("📦 Agendando, aguarde...")
        try:
            try:
                resp_nome = requests.get(f"https://passe.soyxapasse.com.br/api/v1/consultar/{player_id}", params={"token": PASSE_API_TOKEN}, timeout=30)
                data_nome = resp_nome.json()
                nome_agendamento = data_nome.get("nickname", player_id)
                nick_confirmado = data_nome.get("nickname", player_id)
                nivel_confirmado = data_nome.get("level", "?")
            except Exception:
                nome_agendamento = player_id
            resp = requests.post(
                "https://passe.soyxapasse.com.br/api/agendamentos/agendar",
                headers={"Content-Type": "application/json"},
                json={"token": PASSE_API_TOKEN, "player_id": player_id, "nome": nome_agendamento},
                timeout=30
            )
            if resp.status_code != 200 or not resp.text.strip():
                raise Exception(f"API fora do ar (status {resp.status_code}): {resp.text[:200] or 'resposta vazia'}")
            try:
                data = resp.json()
            except ValueError:
                raise Exception(f"API retornou algo inválido (status {resp.status_code}): {resp.text[:200]}")
            if data.get("success"):
                jogador = data.get("jogador", {})
                nick = nick_confirmado
                nivel = nivel_confirmado
                _ag_id = None
                for _src, _keys in ((data, ("agendamento_id", "agendamentoId", "id_agendamento")), (data.get("agendamento"), ("id", "agendamento_id")), (data.get("data"), ("agendamento_id", "agendamentoId", "id_agendamento", "id"))):
                    if isinstance(_src, dict):
                        for _k in _keys:
                            if _src.get(_k) not in (None, ""):
                                _ag_id = _src.get(_k)
                                break
                    if _ag_id is not None:
                        break
                agendamento_id = _ag_id if _ag_id is not None else "?"
                linha_id = ("📅 ID do agendamento: " + str(_ag_id) + "\n") if _ag_id is not None else ""
                msg = (
                    f"✅ Agendamento realizado com sucesso!\n"
                    f"━━━━━━━━━━━━━━\n"
                    f"{linha_id}"
                    f"👤 Jogador: {nick}\n"
                    f"🆔 UID: {player_id}\n"
                    f"⭐ Nível: {nivel}\n"
                    f"━━━━━━━━━━━━━━\n"
                    f"💎 OBRIGADO PELA COMPRA!\n"
                    f"༒REBELDE༒ VENDAS"
                )
                from datetime import datetime as _dt
                try:
                    _usos_ag = load_usos()
                    if "agendamentos_passe" not in _usos_ag:
                        _usos_ag["agendamentos_passe"] = []
                    _usos_ag["agendamentos_passe"].append({
                        "id": agendamento_id,
                        "uid": player_id,
                        "nick": nick,
                        "nivel": nivel,
                        "data": (_dt.now() - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M"),
                    })
                    save_usos(_usos_ag)
                except Exception:
                    pass
                await query.edit_message_text(msg)
            else:
                await query.edit_message_text(f"❌ {data.get('message', 'Erro ao agendar.')}")
        except Exception as e:
            await query.edit_message_text(f"❌ Erro: {str(e)}")

app.add_handler(CommandHandler("agendar", agendar))
app.add_handler(CallbackQueryHandler(agendar_callback, pattern="^agendar_"))

async def listagenda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID) and uid not in PASSE_USUARIOS:
        await update.message.reply_text("\u274C Voc\u00ea n\u00e3o tem permiss\u00e3o para usar este comando.")
        return
    from datetime import datetime as _dt3
    usos_ag = load_usos()
    todos = usos_ag.get("agendamentos_passe", [])
    mes_atual = (_dt3.now() - timedelta(hours=3)).strftime("%Y-%m")
    do_mes = [a for a in todos if a.get("data", "").startswith(mes_atual)]
    if not do_mes:
        await update.message.reply_text("\U0001F4C5 Nenhum agendamento neste m\u00eas ainda.")
        return
    msg = f"\U0001F4C5 *AGENDAMENTOS DO M\u00caS* ({mes_atual})\n\u2015\u2015\u2015\u2015\u2015\u2015\u2015\u2015\u2015\u2015\u2015\u2015\u2015\n"
    for a in do_mes:
        msg += (
            f"\U0001F464 {a.get('nick', '?')}\n"
            f"   UID: {a.get('uid', '?')}\n"
            f"   N\u00edvel: {a.get('nivel', '?')}\n"
            f"   Data: {a.get('data', '?')}\n"
            f"   ID: {a.get('id', '?')}\n\n"
        )
    msg += f"Total: {len(do_mes)} agendamento(s) este m\u00eas."
    await update.message.reply_text(msg, parse_mode="Markdown")

app.add_handler(CommandHandler("listagenda", listagenda))





def load_passe_usuarios():
    usos = load_usos()
    dados = usos.get("passe_usuarios", {})
    if isinstance(dados, list):
        dados = {str(u): None for u in dados}
    return {str(k): v for k, v in dados.items()}

def save_passe_usuarios(usuarios):
    usos = load_usos()
    usos["passe_usuarios"] = usuarios
    save_usos(usos)

PASSE_USUARIOS = load_passe_usuarios()
PROCESSADOS = set()

async def addpasse(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /addpasse <id_telegram>")
        return
    alvo = context.args[0]
    if len(context.args) > 1:
        try:
            quantidade = int(context.args[1])
        except ValueError:
            await update.message.reply_text("❌ Quantidade inválida, use um número.")
            return
        PASSE_USUARIOS[alvo] = quantidade
        save_passe_usuarios(PASSE_USUARIOS)
        await update.message.reply_text(f"✅ Usuário {alvo} autorizado a usar /passe com limite de {quantidade} envio(s).")
    else:
        PASSE_USUARIOS[alvo] = None
        save_passe_usuarios(PASSE_USUARIOS)
        await update.message.reply_text(f"✅ Usuário {alvo} autorizado a usar /passe (ilimitado).")

async def removepasse(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /removepasse <id_telegram>")
        return
    alvo = context.args[0]
    PASSE_USUARIOS.pop(alvo, None)
    save_passe_usuarios(PASSE_USUARIOS)
    await update.message.reply_text(f"✅ Usuário {alvo} removido do acesso ao /passe.")

app.add_handler(CommandHandler("addpasse", addpasse))
app.add_handler(CommandHandler("ban", ban))
app.add_handler(CommandHandler("removepasse", removepasse))

def load_vip_site():
    usos = load_usos()
    return usos.get("vip_site_usuarios", {})

def save_vip_site(dados):
    usos = load_usos()
    usos["vip_site_usuarios"] = dados
    save_usos(usos)

async def vipsite(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /vipsite <id_telegram>")
        return
    alvo = context.args[0]
    nome = " ".join(context.args[1:]) if len(context.args) > 1 else None
    dados = load_vip_site()
    existente = dados.get(alvo, {})
    dados[alvo] = {
        **existente,
        "autorizado": True,
        "senha_hash": existente.get("senha_hash"),
        "nome": nome if nome else existente.get("nome"),
        "cadastrado": existente.get("cadastrado", False),
    }
    save_vip_site(dados)
    nome_msg = f" ({nome})" if nome else ""
    await update.message.reply_text(f"✅ ID {alvo}{nome_msg} autorizado a criar conta VIP no site.")

async def addmensalidade(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /addmensalidade <id_telegram> [dias]")
        return
    alvo = context.args[0]
    try:
        dias = int(context.args[1]) if len(context.args) > 1 else 30
    except ValueError:
        await update.message.reply_text("Uso: /addmensalidade <id_telegram> [dias]")
        return
    dados = load_vip_site()
    if alvo not in dados:
        await update.message.reply_text(f"❌ ID {alvo} nao esta na lista VIP do site. Use /vipsite primeiro.")
        return
    from datetime import datetime as _dt, timedelta as _td, timezone as _tz
    agora = _dt.now(_tz.utc)
    base = agora
    atual = dados[alvo].get("mensalidade_ate")
    if atual:
        try:
            dt_atual = _dt.fromisoformat(str(atual).replace("Z", "+00:00"))
            if dt_atual > agora:
                base = dt_atual
        except Exception:
            pass
    novo = base + _td(days=dias)
    dados[alvo]["mensalidade_ate"] = novo.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    save_vip_site(dados)
    venc = (novo - _td(hours=3)).strftime("%d/%m/%Y %H:%M")
    await update.message.reply_text(f"✅ Mensalidade do ID {alvo} liberada por {dias} dias.\nVence em: {venc} (Brasilia)")

async def removervipsite(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /removervipsite <id_telegram>")
        return
    alvo = context.args[0]
    dados = load_vip_site()
    if alvo in dados:
        dados[alvo]["autorizado"] = False
        save_vip_site(dados)
        await update.message.reply_text(f"✅ Acesso VIP do ID {alvo} revogado.")
    else:
        await update.message.reply_text(f"❌ ID {alvo} não encontrado.")

async def listvipsite(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    dados = load_vip_site()
    if not dados:
        await update.message.reply_text("Nenhum ID VIP cadastrado ainda.")
        return
    saldos_vip = load_usos().get("passe_usuarios", {}) or {}
    import time as _t
    agora_ms = _t.time() * 1000
    linhas = ["VIPs do site:"]
    for id_tg, info in dados.items():
        status = "✅ autorizado" if info.get("autorizado") else "❌ revogado"
        cad = "cadastrado" if info.get("cadastrado") else "aguardando cadastro"
        nome_txt = f" | {info.get('nome')}" if info.get('nome') else ""
        sd = saldos_vip.get(str(id_tg))
        est = "ilimitado" if (str(id_tg) in saldos_vip and sd is None) else str(sd if sd is not None else 0)
        extra = ""
        try:
            sem = info.get("sem_estoque_desde")
            if sem:
                v = float(sem)
                if v < 1e12:
                    v *= 1000
                extra = f" | sem estoque ha {int((agora_ms - v) // 86400000)}d"
        except Exception:
            pass
        susp = (" | SUSPENSA" if info.get("suspenso") else "") + (" | ISENTO" if info.get("isento") else "")
        linhas.append(f"ID: {id_tg} | {status} | {cad}{nome_txt} | estoque: {est}{extra}{susp}")
    bloco = ""
    for _l in linhas:
        if len(bloco) + len(_l) + 1 > 3500:
            await update.message.reply_text(bloco)
            bloco = ""
        bloco += _l + "\n"
    if bloco:
        await update.message.reply_text(bloco)

app.add_handler(CommandHandler("vipsite", vipsite))
app.add_handler(CommandHandler("removervipsite", removervipsite))
app.add_handler(CommandHandler("listvipsite", listvipsite))


def _vip_revogados(dados):
    return [k for k, v in dados.items() if isinstance(v, dict) and not v.get("autorizado")]

def _vip_nome(info):
    return str(info.get("nome") or info.get("name") or "sem nome")

async def excluirvipsite(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /excluirvipsite <id_telegram>\n\nExclui de vez a conta VIP do site de quem ja esta revogado. Se ainda estiver ativo, revogue antes com /removervipsite.")
        return
    alvo = str(context.args[0]).strip()
    dados = load_vip_site()
    info = dados.get(alvo)
    if not isinstance(info, dict):
        await update.message.reply_text(f"❌ ID {alvo} nao esta na lista VIP do site.")
        return
    if info.get("autorizado"):
        await update.message.reply_text(f"❌ O ID {alvo} ainda esta autorizado. Revogue antes com /removervipsite {alvo}.")
        return
    from telegram import InlineKeyboardButton as _B, InlineKeyboardMarkup as _M
    kb = _M([[_B("🗑 Excluir de vez", callback_data=f"exclvip_ok_{alvo}"), _B("❌ Cancelar", callback_data="exclvip_no")]])
    await update.message.reply_text(f"🗑 Excluir a conta VIP do site?\n\nID: {alvo}\nNome: {_vip_nome(info)}\n\nApaga login e senha de vez. Nao da pra desfazer.", reply_markup=kb)

async def libsite(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    dados = load_vip_site()
    susp = [k for k, v in dados.items() if isinstance(v, dict) and v.get("suspenso")]
    if not context.args:
        if not susp:
            await update.message.reply_text("✅ Nenhuma conta VIP do site está suspensa.\n\nUso: /libsite <id_telegram>")
            return
        linhas = ["• " + str(k) + " — " + str(_vip_nome(dados[k])) for k in susp[:40]]
        mais = "\n... e mais " + str(len(susp) - 40) if len(susp) > 40 else ""
        await update.message.reply_text("⛔ Contas VIP suspensas (" + str(len(susp)) + "):\n\n" + "\n".join(linhas) + mais + "\n\nPara liberar: /libsite <id_telegram>")
        return
    alvo = str(context.args[0]).strip()
    info = dados.get(alvo)
    if not isinstance(info, dict):
        await update.message.reply_text("❌ ID " + alvo + " não está na lista VIP do site.")
        return
    if not info.get("suspenso"):
        await update.message.reply_text("ℹ️ A conta " + alvo + " não está suspensa.")
        return
    import time as _t
    agora = int(_t.time() * 1000)
    info["suspenso"] = False
    info.pop("suspenso_em", None)
    info["sem_estoque_desde"] = agora
    info["reativado_em"] = agora
    try:
        r = save_vip_site(dados)
    except Exception as e:
        print("[LIBSITE] erro ao salvar: " + str(e))
        r = False
    if r is False:
        await update.message.reply_text("⚠️ Não consegui salvar. Tente de novo em alguns segundos.")
        return
    await update.message.reply_text("✅ Conta liberada: " + alvo + " — " + str(_vip_nome(info)) + "\nEla tem 7 dias para comprar estoque de passes.")
    try:
        await context.bot.send_message(chat_id=int(alvo), text="✅ Sua conta VIP do site foi reativada! Você tem 7 dias para comprar estoque de passes e manter a conta ativa.")
    except Exception:
        pass


def _varrer_vip_site(aplicar):
    import time
    usos = load_usos()
    vip = usos.get("vip_site_usuarios", {}) or {}
    saldos = usos.get("passe_usuarios", {}) or {}
    agora = int(time.time() * 1000)
    DIA = 86400000
    novos, avisos, iniciados, zerados = [], [], 0, 0
    for k, info in vip.items():
        if not isinstance(info, dict) or not info.get("autorizado") or info.get("suspenso"):
            continue
        if info.get("isento"):
            if info.get("sem_estoque_desde") and aplicar:
                info.pop("sem_estoque_desde", None)
                zerados += 1
            continue
        try:
            sd = float(saldos.get(str(k), 0) or 0)
        except Exception:
            sd = 0
        if sd > 0:
            if info.get("sem_estoque_desde"):
                if aplicar:
                    info.pop("sem_estoque_desde", None)
                zerados += 1
            continue
        desde = info.get("sem_estoque_desde")
        if not desde:
            if aplicar:
                info["sem_estoque_desde"] = agora
            iniciados += 1
            continue
        try:
            dias = (agora - int(desde)) / DIA
        except Exception:
            continue
        if dias >= 7:
            if aplicar:
                info["suspenso"] = True
                info["suspenso_em"] = agora
            novos.append(k)
        elif dias >= 5:
            avisos.append((k, max(1, 7 - int(dias))))
    if aplicar and (novos or iniciados or zerados):
        usos["vip_site_usuarios"] = vip
        save_usos(usos)
    return novos, avisos, iniciados, zerados, vip


async def suspendersite(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /suspendersite <id_telegram>\nPara liberar depois: /libsite <id_telegram>")
        return
    alvo = str(context.args[0]).strip()
    dados = load_vip_site()
    info = dados.get(alvo)
    if not isinstance(info, dict):
        await update.message.reply_text("❌ ID " + alvo + " não está na lista VIP do site.")
        return
    if info.get("suspenso"):
        await update.message.reply_text("ℹ️ A conta " + alvo + " já está suspensa.")
        return
    import time as _t
    info["suspenso"] = True
    info["suspenso_em"] = int(_t.time() * 1000)
    try:
        r = save_vip_site(dados)
    except Exception as e:
        print("[SUSPENDERSITE] erro ao salvar: " + str(e))
        r = False
    if r is False:
        await update.message.reply_text("⚠️ Não consegui salvar. Tente de novo em alguns segundos.")
        return
    await update.message.reply_text("⛔ Conta suspensa: " + alvo + " — " + str(_vip_nome(info)) + "\nPara liberar: /libsite " + alvo)
    try:
        await context.bot.send_message(chat_id=int(alvo), text="⛔ Sua conta VIP do site foi suspensa. Para reativar, pague a taxa de R$ 10,00 com o suporte. Se não for reativada, a conta poderá ser excluída.")
        await update.message.reply_text("📨 VIP avisado no privado.")
    except Exception:
        await update.message.reply_text("⚠️ Não consegui avisar o VIP no privado (ele precisa abrir o bot e apertar Iniciar).")


async def varredura_diaria(context):
    import os, asyncio
    if str(os.environ.get("VIP_SUSPENSAO", "")).strip().lower() != "on":
        return
    try:
        novos, avisos, iniciados, zerados, vip = await asyncio.to_thread(_varrer_vip_site, True)
    except Exception as e:
        print("[VARREDURA] erro: " + str(e))
        return
    print("[VARREDURA] suspensos=" + str(len(novos)) + " alerta=" + str(len(avisos)) + " iniciados=" + str(iniciados) + " zerados=" + str(zerados))
    falhas = []
    for k in novos:
        try:
            await context.bot.send_message(chat_id=int(k), text="⛔ Sua conta VIP do site foi suspensa: 7 dias sem estoque de passes. Para reativar, pague a taxa de R$ 10,00 com o suporte.")
        except Exception:
            falhas.append(str(k))
    for k, d in avisos:
        try:
            await context.bot.send_message(chat_id=int(k), text="⚠️ Sua conta VIP do site será suspensa em " + str(d) + " dia(s) se continuar sem estoque de passes. Compre estoque para evitar a suspensão.")
        except Exception:
            falhas.append(str(k))
    if novos or avisos:
        linhas = ["🔎 Varredura diária VIP do site", "⛔ Suspensos hoje: " + str(len(novos)), "⚠️ Em alerta: " + str(len(avisos))]
        linhas += ["• " + str(k) + " — " + str(_vip_nome(vip[k])) + " (suspensa)" for k in novos[:20]]
        linhas += ["• " + str(k) + " — " + str(_vip_nome(vip[k])) + " (" + str(d) + " dia(s))" for k, d in avisos[:20]]
        if falhas:
            linhas.append("📵 Não consegui avisar no privado: " + ", ".join(falhas) + " (precisam abrir o bot e apertar Iniciar)")
        try:
            await context.bot.send_message(chat_id=int(DONO_ID), text="\n".join(linhas)[:4000])
        except Exception:
            pass


async def varrersite(update, context):
    import os
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    ligado = str(os.environ.get("VIP_SUSPENSAO", "")).strip().lower() == "on"
    try:
        novos, avisos, iniciados, zerados, vip = _varrer_vip_site(ligado)
    except Exception as e:
        print("[VARRERSITE] erro: " + str(e))
        await update.message.reply_text("⚠️ Erro ao varrer: " + str(e)[:150])
        return
    modo = "APLICADO" if ligado else "SIMULAÇÃO (VIP_SUSPENSAO não está on, nada foi gravado)"
    linhas = ["🔎 Varredura VIP do site — " + modo, "",
              "⛔ Suspensos agora: " + str(len(novos)),
              "⚠️ Em alerta (5 a 6 dias sem estoque): " + str(len(avisos)),
              "⏱ Contagem iniciada: " + str(iniciados),
              "✅ Contagem zerada (compraram estoque): " + str(zerados)]
    if novos:
        linhas += ["", "Suspensos:"] + ["• " + str(k) + " — " + str(_vip_nome(vip[k])) for k in novos[:25]]
    if avisos:
        linhas += ["", "Em alerta:"] + ["• " + str(k) + " — " + str(_vip_nome(vip[k])) + " (" + str(d) + " dia(s))" for k, d in avisos[:25]]
    await update.message.reply_text("\n".join(linhas)[:4000])
    if ligado:
        for k in novos:
            try:
                await context.bot.send_message(chat_id=int(k), text="⛔ Sua conta VIP do site foi suspensa: 7 dias sem estoque de passes. Para reativar, pague a taxa de R$ 10,00 com o suporte.")
            except Exception:
                pass


async def limparvipsite(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    dados = load_vip_site()
    rev = _vip_revogados(dados)
    if not rev:
        await update.message.reply_text("✅ Nenhum VIP revogado pra excluir.")
        return
    linhas = [f"• {k} — {_vip_nome(dados[k])}" for k in rev[:30]]
    mais = f"\n... e mais {len(rev) - 30}" if len(rev) > 30 else ""
    from telegram import InlineKeyboardButton as _B, InlineKeyboardMarkup as _M
    kb = _M([[_B(f"🗑 Excluir {len(rev)} de vez", callback_data="exclvip_all"), _B("❌ Cancelar", callback_data="exclvip_no")]])
    await update.message.reply_text("🗑 Estas contas VIP revogadas serao excluidas de vez:\n\n" + "\n".join(linhas) + mais + "\n\nNao da pra desfazer.", reply_markup=kb)

async def exclvip_callback(update, context):
    query = update.callback_query
    await query.answer()
    if not eh_dono(query.from_user.id):
        return
    d = query.data or ""
    if d == "exclvip_no":
        await query.edit_message_text("❌ Cancelado.")
        return
    dados = load_vip_site()
    if d == "exclvip_all":
        rev = _vip_revogados(dados)
        for k in rev:
            dados.pop(k, None)
        save_vip_site(dados)
        await query.edit_message_text(f"✅ {len(rev)} conta(s) VIP revogada(s) excluida(s) de vez.")
        return
    if d.startswith("exclvip_ok_"):
        alvo = d[len("exclvip_ok_"):]
        info = dados.get(alvo)
        if not isinstance(info, dict):
            await query.edit_message_text(f"ℹ️ O ID {alvo} ja nao esta na lista.")
            return
        if info.get("autorizado"):
            await query.edit_message_text(f"❌ O ID {alvo} foi autorizado de novo. Nada foi excluido.")
            return
        dados.pop(alvo, None)
        save_vip_site(dados)
        await query.edit_message_text(f"✅ Conta VIP {alvo} excluida de vez.")

app.add_handler(CommandHandler("excluirvipsite", excluirvipsite))
app.add_handler(CommandHandler("limparvipsite", limparvipsite))
app.add_handler(CommandHandler("varrersite", varrersite))
app.add_handler(CommandHandler("suspendersite", suspendersite))
try:
    import datetime as _dtm
    if app.job_queue:
        app.job_queue.run_daily(varredura_diaria, time=_dtm.time(hour=9, minute=5, tzinfo=_dtm.timezone(_dtm.timedelta(hours=-3))), name="varredura_vip_site")
        app.job_queue.run_daily(backup_diario, time=_dtm.time(hour=4, minute=0, tzinfo=_dtm.timezone(_dtm.timedelta(hours=-3))))
        app.job_queue.run_repeating(aviso_mensalidade, interval=21600, first=180)
    else:
        print("[VARREDURA] job_queue indisponivel; use /varrersite")
except Exception as e:
    print("[VARREDURA] nao agendou: " + str(e))
app.add_handler(CommandHandler("libsite", libsite))
from telegram.ext import CallbackQueryHandler as _CQH
app.add_handler(_CQH(exclvip_callback, pattern="^exclvip_"))

app.add_handler(CommandHandler("addmensalidade", addmensalidade))


async def offvip(update, context):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /offvip <id_telegram>")
        return
    alvo_id = context.args[0]
    dados = load_vip_site()
    if alvo_id in dados:
        dados[alvo_id]["autorizado"] = False
        save_vip_site(dados)
        await update.message.reply_text(f"✅ Acesso VIP do ID {alvo_id} desativado.")
    else:
        await update.message.reply_text(f"❌ ID {alvo_id} não encontrado.")

app.add_handler(CommandHandler("offvip", offvip))

def load_precos_vip():
    usos = load_usos()
    return usos.get("precos_vip", {})

def save_precos_vip(dados):
    usos = load_usos()
    usos["precos_vip"] = dados
    save_usos(usos)

async def valorpassesite(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID):
        await update.message.reply_text("\u274c Apenas o dono pode usar este comando.")
        return
    if not context.args:
        precos = load_precos_vip()
        atual = precos.get("passe")
        if atual is not None:
            await update.message.reply_text(f"Valor VIP atual do Passe: R$ {atual:.2f}".replace(".", ","))
        else:
            await update.message.reply_text("Nenhum valor VIP definido para o Passe ainda.\n\nUso: /valorpassesite <valor>\nEx: /valorpassesite 4.20")
        return
    valor_str = context.args[0].replace(",", ".")
    try:
        valor = float(valor_str)
    except ValueError:
        await update.message.reply_text("\u274c Valor invalido. Use numeros, ex: /valorpassesite 4.20")
        return
    if valor <= 0:
        await update.message.reply_text("\u274c O valor precisa ser maior que zero.")
        return
    precos = load_precos_vip()
    precos["passe"] = round(valor, 2)
    save_precos_vip(precos)
    valor_fmt = f"{valor:.2f}".replace(".", ",")
    await update.message.reply_text(f"\u2705 Valor VIP do Passe atualizado para R$ {valor_fmt}")

app.add_handler(CommandHandler("valorpassesite", valorpassesite))

FREEFIRE_API_KEY = (os.getenv("LIKE200_KEY") or "").strip().strip("\"'").strip()
print(f"[LIKE200] key len={len(FREEFIRE_API_KEY)} inicio={FREEFIRE_API_KEY[:3]}")

def enviar_like(uid, region="BR"):
    url = "https://Like200.soyxapasse.com.br/api/v1/enviar"
    params = {"key": FREEFIRE_API_KEY, "uid": uid, "region": region}
    try:
        response = requests.get(url, params=params, timeout=60)
        print(f"[LIKE200] uid={uid} status={response.status_code} body={response.text[:600]}")
        return response.json()
    except Exception as e:
        return {"erro": str(e)}


def _curtidas_perfil(uid, region="BR"):
    import re as _re
    try:
        r = requests.get("https://freefireapis.lat/GetPlayer", params={"uid": uid, "region": region, "formatar": "true", "forceRefresh": "true"}, timeout=25)
        b = ((r.json() or {}).get("result") or {}).get("basicInfo") or {}
        n = _re.sub(r"\D", "", str(b.get("liked", "")))
        return (int(n) if n else None), b.get("nickname")
    except Exception as e:
        print(f"[LIKE] leitura de curtidas falhou: {e}")
        return None, None


async def like_command(update, context):
    if not eh_dono(update.message.from_user.id):
        valido, restantes, motivo = checar_vip(str(update.message.from_user.id))
        if not valido:
            if motivo == "limite":
                await update.message.reply_text("🚫 Limite diario atingido!\n\nVoce ja usou todos os seus IDs disponiveis hoje. Volte amanha para usar novamente.")
                return
            else:
                await update.message.reply_text("❌ Seu VIP expirou ou voce nao tem VIP ativo!\n\nEntre em contato com o dono para renovar.\n📱 (82) 98863-1900 WhatsApp")
                return
    if not context.args:
        await update.message.reply_text("Uso: /like <ID_DO_JOGADOR>")
        return
    uid = context.args[0]
    region = context.args[1] if len(context.args) > 1 else "BR"
    chat_atual = update.effective_chat
    if chat_atual and chat_atual.type != "private" and chat_atual.id != GRUPO_PRINCIPAL:
        if not checar_limite_grupo_diario(chat_atual.id):
            await update.message.reply_text("🚫 Limite diário de IDs deste grupo foi atingido! Tente novamente amanhã.")
            return
    await update.message.reply_text("⏳ Enviando likes...")
    import asyncio as _aio
    _antes, _nick = await _aio.to_thread(_curtidas_perfil, uid, region)
    resultado = enviar_like(uid, region)
    if resultado.get("erro") == "ja_enviado" and _antes is not None:
        for _t in range(2):
            await _aio.sleep(8)
            _depois, _nick2 = await _aio.to_thread(_curtidas_perfil, uid, region)
            if _depois is not None and _depois > _antes:
                print(f"[LIKE] ja_enviado da API, mas curtidas subiram {_antes} -> {_depois} (uid {uid})")
                resultado = {"sucesso": True, "nickname": _nick2 or _nick or uid, "uid": uid, "regiao": region, "likes_antes": _antes, "likes_enviados": _depois - _antes, "likes_depois": _depois}
                break

    if resultado.get("sucesso"):
        contar_uso(update.message.from_user.id)
        msg = (
            f"╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮\n"
            f"│  ✅️ LIKES ENVIADOS  COM SUCESSO 👍\n"
            f"╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯\n\n"
            f"│  👤 Jogador: {resultado['nickname']}\n"
            f"│  🆔 UID: {resultado['uid']}\n"
            f"│ 🌎 Região: {resultado['regiao']}\n"
            f"│  📈 Likes antes: {resultado['likes_antes']}\n"
            f"│  🚀 Enviados agora: {resultado['likes_enviados']}\n"
            f"│ ✅ Likes  Depois: {resultado['likes_depois']}\n\n"
            f"🔱 Dono: ༒REBELDE༒VENDAS"
        )
        try:
            await update.message.reply_text(msg, parse_mode="Markdown")
        except Exception as e:
            print(f"[LIKE] Erro ao enviar confirmacao com Markdown: {e}")
            texto_seguro = msg.replace("*", "").replace("_", "").replace("`", "").replace("[", "").replace("]", "")
            await update.message.reply_text(texto_seguro)
        return

    erro = resultado.get("erro", "desconhecido")
    mensagens_erro = {
        "limite_diario": "⛔ Limite diário de likes atingido. Tenta amanhã!",
        "id_nao_encontrado": "❌ Esse ID de jogador não existe.",
        "ja_enviado": "⚠️ Esse ID já recebeu likes hoje. Tenta mais tarde.",
        "em_processamento": "⏳ Esse ID já está sendo processado. Aguarda um pouco.",
        "uid_invalido": "❌ ID inválido. Manda só números.",
        "sem_chave": "🔑 Erro de configuração (API key ausente). Avisa o admin.",
        "chave_invalida": "🔑 Erro de configuração (API key inválida). Avisa o admin.",
        "sem_plano": "❌ Sem plano ativo na API de likes. Avisa o admin.",
        "servidor_lotado": "🔄 Servidor de likes ocupado. Tenta de novo em instantes.",
        "falha": "⚠️ Falha temporária no envio. Tenta de novo.",
        "timeout": "⏱️ O envio demorou demais. Tenta de novo.",
    }
    texto = mensagens_erro.get(erro, f"❌ Erro: {resultado.get('mensagem', erro)}")
    await update.message.reply_text(texto)

app.add_handler(CommandHandler("like", like_command))
app.add_handler(CommandHandler("menu", menu))
app.add_handler(CallbackQueryHandler(menu_callback, pattern="^(menu_|cmd_)"))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, anti_link))

def enviar_like2k(uid, amount):
    try:
        api_key = os.getenv("LIKE2K_API_KEY")
        if not api_key:
            return {"sucesso": False, "erro": "sem_chave"}
        headers = {"X-Api-Key": api_key, "Content-Type": "application/json"}
        base_url = "https://Like2k.soyxapasse.com.br"

        info_resp = requests.get(f"{base_url}/api/v1/uid/{uid}", headers=headers, timeout=15)
        if info_resp.status_code in (401, 403):
            return {"sucesso": False, "erro": "chave_invalida"}
        if info_resp.status_code == 404:
            return {"sucesso": False, "erro": "id_nao_encontrado"}
        if info_resp.status_code != 200:
            return {"sucesso": False, "erro": "falha"}
        info = info_resp.json()

        order_resp = requests.post(
            f"{base_url}/api/v1/orders",
            headers=headers,
            json={"target_uid": str(uid), "amount": int(amount)},
            timeout=20,
        )
        if order_resp.status_code in (401, 403):
            return {"sucesso": False, "erro": "chave_invalida"}
        if order_resp.status_code == 429:
            return {"sucesso": False, "erro": "limite_diario"}
        if order_resp.status_code not in (200, 201):
            return {"sucesso": False, "erro": "falha"}
        order = order_resp.json()

        return {
            "sucesso": True,
            "nickname": info.get("nick", "Desconhecido"),
            "uid": info.get("uid", uid),
            "regiao": info.get("regiao", "BR"),
            "likes_antes": info.get("likes", 0),
            "requested_amount": order.get("requested_amount", amount),
            "sent_amount": order.get("sent_amount", 0),
            "remaining_amount": order.get("remaining_amount", 0),
            "status": order.get("status", "desconhecido"),
        }
    except requests.exceptions.Timeout:
        return {"sucesso": False, "erro": "timeout"}
    except Exception:
        return {"sucesso": False, "erro": "falha"}


async def like2k_command(update, context):
    user_id = update.message.from_user.id
    dados_user = None
    if not eh_dono(user_id):
        usos = load_usos()
        like2k_usuarios = usos.get("like2k_usuarios", {})
        dados_user = like2k_usuarios.get(str(user_id))
        if not dados_user:
            await update.message.reply_text("\u274c Voce nao tem autorizacao para usar o /like2k. Fale com o dono.")
            return

    if len(context.args) < 2:
        await update.message.reply_text("Uso: /like2k <UID> <QUANTIDADE>")
        return
    uid = context.args[0]
    try:
        amount = int(context.args[1])
    except ValueError:
        await update.message.reply_text("\u274c Quantidade invalida. Manda so numeros.")
        return

    if not eh_dono(user_id):
        restante = dados_user.get("limite", 0) - dados_user.get("usado", 0)
        if amount > restante:
            await update.message.reply_text(f"\u274c Voce so tem {restante} likes2k disponiveis no seu saldo.")
            return

    await update.message.reply_text("\u23f3 Enviando likes2k...")
    resultado = enviar_like2k(uid, amount)

    if resultado.get("sucesso"):
        if not eh_dono(user_id):
            usos = load_usos()
            usos.setdefault("like2k_usuarios", {})
            usos["like2k_usuarios"].setdefault(str(user_id), {"limite": 0, "usado": 0})
            usos["like2k_usuarios"][str(user_id)]["usado"] += amount
            save_usos(usos)
        msg = (
            f"\u2705 *PEDIDO LIKE2K CRIADO*\n\n"
            f"\U0001F464 Jogador: {resultado['nickname']}\n"
            f"\U0001F194 UID: {resultado['uid']}\n"
            f"\U0001F30D Regiao: {resultado['regiao']}\n"
            f"\U0001F4C8 Likes antes: {resultado['likes_antes']}\n"
            f"\U0001F4E6 Quantidade pedida: {resultado['requested_amount']}\n"
            f"\U0001F680 Enviados agora: {resultado['sent_amount']}\n"
            f"\u23f3 Restante na fila: {resultado['remaining_amount']}\n"
            f"\U0001F4CB Status: {resultado['status']}\n\n"
            f"\U0001F531 Dono: \u271dREBELDE\u271dVENDAS"
        )
        await update.message.reply_text(msg, parse_mode="Markdown")
        return

    erro = resultado.get("erro", "desconhecido")
    mensagens_erro_like2k = {
        "id_nao_encontrado": "\u274c Esse ID de jogador nao existe.",
        "chave_invalida": "\U0001F511 Erro de configuracao (API key invalida). Avisa o admin.",
        "sem_chave": "\U0001F511 Erro de configuracao (API key ausente). Avisa o admin.",
        "limite_diario": "\u26d4 Limite diario da API atingido. Tenta amanha.",
        "timeout": "\u23f1\ufe0f O envio demorou demais. Tenta de novo.",
        "falha": "\u26a0\ufe0f Falha temporaria no envio. Tenta de novo.",
    }
    texto = mensagens_erro_like2k.get(erro, f"\u274c Erro: {erro}")
    await update.message.reply_text(texto)


async def addlike2k_command(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("\u274c Apenas o dono pode usar este comando.")
        return
    if len(context.args) < 2:
        await update.message.reply_text("Uso: /addlike2k <ID_TELEGRAM> <QUANTIDADE>")
        return
    try:
        alvo_id = str(int(context.args[0]))
        quantidade = int(context.args[1])
    except ValueError:
        await update.message.reply_text("\u274c ID e quantidade devem ser numeros.")
        return
    usos = load_usos()
    usos.setdefault("like2k_usuarios", {})
    atual = usos["like2k_usuarios"].get(alvo_id, {"limite": 0, "usado": 0})
    atual["limite"] = atual.get("limite", 0) + quantidade
    usos["like2k_usuarios"][alvo_id] = atual
    save_usos(usos)
    await update.message.reply_text(
        f"\u2705 Liberado! ID {alvo_id} agora pode usar ate {atual['limite']} likes2k (usado: {atual['usado']})."
    )


async def removerlike2k_command(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("\u274c Apenas o dono pode usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /removerlike2k <ID_TELEGRAM>")
        return
    alvo_id = str(context.args[0])
    usos = load_usos()
    like2k_usuarios = usos.get("like2k_usuarios", {})
    if alvo_id in like2k_usuarios:
        del like2k_usuarios[alvo_id]
        usos["like2k_usuarios"] = like2k_usuarios
        save_usos(usos)
        await update.message.reply_text(f"\u2705 Acesso ao /like2k removido do ID {alvo_id}.")
    else:
        await update.message.reply_text("\u274c Esse ID nao tem acesso ao /like2k.")


app.add_handler(CommandHandler("like2k", like2k_command))
app.add_handler(CommandHandler("addlike2k", addlike2k_command))
app.add_handler(CommandHandler("removerlike2k", removerlike2k_command))

mutados_lista = {}

async def unban(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    msg = update.message
    member = await context.bot.get_chat_member(msg.chat_id, msg.from_user.id)
    if member.status not in ['administrator', 'creator']:
        await msg.reply_text("❌ Apenas administradores podem usar este comando.")
        return
    if not context.args:
        await msg.reply_text("Uso: /unban <ID do usuario>")
        return
    try:
        user_id = int(context.args[0])
        await context.bot.unban_chat_member(msg.chat_id, user_id, only_if_banned=True)
        await msg.reply_text(f"✅ Usuario {user_id} foi desbanido.")
    except Exception as e:
        await msg.reply_text(f"❌ Erro: {e}")

async def link_cmd(update, context):
    msg = update.message
    member = await context.bot.get_chat_member(msg.chat_id, msg.from_user.id)
    if member.status not in ['administrator', 'creator']:
        await msg.reply_text("❌ Apenas administradores podem usar este comando.")
        return
    try:
        invite_link = await context.bot.export_chat_invite_link(msg.chat_id)
        await msg.reply_text(f"🔗 Link do grupo:\n{invite_link}")
    except Exception as e:
        await msg.reply_text(f"❌ Erro: {e}")

async def title_cmd(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    msg = update.message
    member = await context.bot.get_chat_member(msg.chat_id, msg.from_user.id)
    if member.status not in ['administrator', 'creator']:
        await msg.reply_text("❌ Apenas administradores podem usar este comando.")
        return
    if not context.args:
        await msg.reply_text("Uso: /title <novo titulo>")
        return
    novo_titulo = " ".join(context.args)
    try:
        await context.bot.set_chat_title(msg.chat_id, novo_titulo)
        await msg.reply_text("✅ Titulo do grupo alterado.")
    except Exception as e:
        await msg.reply_text(f"❌ Erro: {e}")

async def desc_cmd(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    msg = update.message
    member = await context.bot.get_chat_member(msg.chat_id, msg.from_user.id)
    if member.status not in ['administrator', 'creator']:
        await msg.reply_text("❌ Apenas administradores podem usar este comando.")
        return
    if not context.args:
        await msg.reply_text("Uso: /desc <nova descricao>")
        return
    nova_desc = " ".join(context.args)
    try:
        await context.bot.set_chat_description(msg.chat_id, nova_desc)
        await msg.reply_text("✅ Descricao do grupo alterada.")
    except Exception as e:
        await msg.reply_text(f"❌ Erro: {e}")

async def pin_cmd(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    msg = update.message
    member = await context.bot.get_chat_member(msg.chat_id, msg.from_user.id)
    if member.status not in ['administrator', 'creator']:
        await msg.reply_text("❌ Apenas administradores podem usar este comando.")
        return
    if not msg.reply_to_message:
        await msg.reply_text("Responda a mensagem que deseja fixar com /pin")
        return
    try:
        await context.bot.pin_chat_message(msg.chat_id, msg.reply_to_message.message_id)
        await msg.reply_text("📌 Mensagem fixada.")
    except Exception as e:
        await msg.reply_text(f"❌ Erro: {e}")

async def unpin_cmd(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    msg = update.message
    member = await context.bot.get_chat_member(msg.chat_id, msg.from_user.id)
    if member.status not in ['administrator', 'creator']:
        await msg.reply_text("❌ Apenas administradores podem usar este comando.")
        return
    if not msg.reply_to_message:
        await msg.reply_text("Responda a mensagem que deseja desafixar com /unpin")
        return
    try:
        await context.bot.unpin_chat_message(msg.chat_id, msg.reply_to_message.message_id)
        await msg.reply_text("📌 Mensagem desafixada.")
    except Exception as e:
        await msg.reply_text(f"❌ Erro: {e}")

async def mute_cmd(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    msg = update.message
    member = await context.bot.get_chat_member(msg.chat_id, msg.from_user.id)
    if member.status not in ['administrator', 'creator']:
        await msg.reply_text("❌ Apenas administradores podem usar este comando.")
        return
    if not msg.reply_to_message:
        await msg.reply_text("Responda a mensagem do usuario que deseja silenciar com /mute")
        return
    alvo = msg.reply_to_message.from_user
    try:
        perms = ChatPermissions(can_send_messages=False)
        await context.bot.restrict_chat_member(msg.chat_id, alvo.id, perms)
        mutados_lista[alvo.id] = alvo.username or alvo.first_name
        await msg.reply_text(f"🔇 Usuario {alvo.username or alvo.first_name} foi silenciado.")
    except Exception as e:
        await msg.reply_text(f"❌ Erro: {e}")

async def unmute_cmd(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    msg = update.message
    member = await context.bot.get_chat_member(msg.chat_id, msg.from_user.id)
    if member.status not in ['administrator', 'creator']:
        await msg.reply_text("❌ Apenas administradores podem usar este comando.")
        return
    if not msg.reply_to_message:
        await msg.reply_text("Responda a mensagem do usuario que deseja dessilenciar com /unmute")
        return
    alvo = msg.reply_to_message.from_user
    try:
        perms = ChatPermissions(
            can_send_messages=True,
            can_send_audios=True,
            can_send_documents=True,
            can_send_photos=True,
            can_send_videos=True,
            can_send_video_notes=True,
            can_send_voice_notes=True,
            can_send_polls=True,
            can_send_other_messages=True,
            can_add_web_page_previews=True,
        )
        await context.bot.restrict_chat_member(msg.chat_id, alvo.id, perms)
        mutados_lista.pop(alvo.id, None)
        await msg.reply_text(f"🔊 Usuario {alvo.username or alvo.first_name} foi dessilenciado.")
    except Exception as e:
        await msg.reply_text(f"❌ Erro: {e}")

async def listamute_cmd(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    msg = update.message
    if not mutados_lista:
        await msg.reply_text("Nenhum usuario silenciado no momento.")
        return
    texto = "🔇 Usuarios silenciados:\n\n"
    for uid, nome in mutados_lista.items():
        texto += f"• {nome} (ID: {uid})\n"
    await msg.reply_text(texto)

async def apagar_cmd(update, context):
    msg = update.message
    member = await context.bot.get_chat_member(msg.chat_id, msg.from_user.id)
    if member.status not in ['administrator', 'creator']:
        await msg.reply_text("❌ Apenas administradores podem usar este comando.")
        return
    if not msg.reply_to_message:
        await msg.reply_text("Responda a mensagem que deseja apagar com /D")
        return
    try:
        await msg.reply_to_message.delete()
        await msg.delete()
    except Exception as e:
        pass


app.add_handler(CommandHandler("unban", unban))
app.add_handler(CommandHandler("link", link_cmd))
app.add_handler(CommandHandler("title", title_cmd))
app.add_handler(CommandHandler("desc", desc_cmd))
app.add_handler(CommandHandler("pin", pin_cmd))
app.add_handler(CommandHandler("unpin", unpin_cmd))
app.add_handler(CommandHandler("mute", mute_cmd))
app.add_handler(CommandHandler("unmute", unmute_cmd))
app.add_handler(CommandHandler("listamute", listamute_cmd))
app.add_handler(CommandHandler("D", apagar_cmd))


async def usohoje(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    from datetime import datetime as _dt
    usos = load_usos()
    uid = str(update.message.from_user.id)
    hoje = _dt.now().strftime("%Y-%m-%d")
    qtd = usos.get(uid, {}).get("qtd", 0) if usos.get(uid, {}).get("data") == hoje else 0
    restam = max(LIMITE_DIARIO - qtd, 0)
    await update.message.reply_text(f"📊 Uso hoje: {qtd}/{LIMITE_DIARIO} (restam {restam})")

app.add_handler(CommandHandler("usohoje", usohoje))

async def vendas(update, context):
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("Apenas o dono pode usar este comando.")
        return
    usos = load_usos()
    total_vendas = len(usos.get("pagamentos_processados", []))
    total_ativos = len(usos.get("auto_data", {}))
    await update.message.reply_text(f"Total de vendas confirmadas: {total_vendas}\nUIDs com autolike ativo: {total_ativos}")

app.add_handler(CommandHandler("vendas", vendas))

app.add_handler(CommandHandler("autolike", start_autolike))
app.add_handler(CommandHandler("stopauto", stop_autolike))
app.add_handler(CommandHandler("autodisparar", autodisparar_cmd))
app.add_handler(CommandHandler("addautolike", addautolike))
app.add_handler(CommandHandler("removeautolike", removeautolike))

async def chatautolike(update, context):
    global uids_auto
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("❌ Apenas o dono pode usar este comando.")
        return
    dados = load_auto()
    chat_id = update.effective_chat.id
    n = 0
    for uid, info in dados.items():
        if isinstance(info, dict) and not info.get("expirado"):
            info["chat_id"] = chat_id
            n += 1
    save_auto(dados)
    uids_auto = dados
    await update.message.reply_text(f"✅ {n} autolikes agora mandam o comprovante para este chat.")

app.add_handler(CommandHandler("chatautolike", chatautolike))


import uuid
PASSE_BASE_URL = "https://passe.soyxapasse.com.br"
TRAJES_VALIDOS = ["branco", "preto", "diabinha", "anjinha", "astronauta", "spacefarer", "velho_rabujento"]


def preco_venda(preco_original):
    if preco_original == 10:
        return 15
    if preco_original == 12:
        return 18
    return preco_original


def preco_traje(modelo):
    if modelo in ("preto", "branco"):
        return 25
    return 20


def nome_traje(modelo):
    if modelo == "preto":
        return "Ninja-preto"
    if modelo == "branco":
        return "Ninja-branco"
    return modelo


# ===================== /saldo =====================
async def saldo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID) and uid not in PASSE_USUARIOS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    try:
        resp = requests.get(f"{PASSE_BASE_URL}/api/v1/check-balance",
                             params={"token": PASSE_API_TOKEN}, timeout=15)
        texto = resp.text.strip()
        if texto.startswith("ERRO="):
            await update.message.reply_text(f"❌ {texto.replace('ERRO=', '')}")
            return
        dados = {}
        for par in texto.split():
            if "=" in par:
                chave, valor = par.split("=", 1)
                dados[chave] = valor
        if not dados:
            await update.message.reply_text("❌ API: " + texto[:200] + f"\n[token {len(PASSE_API_TOKEN or chr(0))-1} chars, senha {len(PASSE_API_SENHA)} chars]")
            return
        evento = "🔥 ATIVO (preços promocionais)" if dados.get("evento") == "1" else "Não"
        msg = (
            f"💰 *SALDO*\n"
            f"━━━━━━━━━━━━\n"
            f"💵 Saldo: R${dados.get('saldo', '?')}\n"
            f"🎫 Passes: {dados.get('passes', '?')} (R${dados.get('preco_passe', '?')} cada)\n"
            f"🧑 Personagens: {dados.get('personagens', '?')} (R${dados.get('preco_personagem', '?')} cada)\n"
            f"🥷 Ninja: {dados.get('ninja', '?')} (R${dados.get('preco_ninja', '?')} cada)\n"
            f"🎟️ Codiguins: {dados.get('codiguins', '?')} (R${dados.get('preco_codiguin', '?')} cada)\n"
            f"🎉 Evento de recarga: {evento}"
        )
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")


# ===================== /estoque =====================
async def estoque(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID) and uid not in PASSE_USUARIOS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    try:
        resp = requests.get(f"{PASSE_BASE_URL}/api/v1/stock", timeout=15)
        data = resp.json()
        pers = data.get("personagens", {})
        ninja = data.get("ninja", {})
        emotes = data.get("emotes", {})
        msg = (
            f"\U0001F4E6 *ESTOQUE*\n"
            f"\u2015\u2015\u2015\u2015\u2015\u2015\u2015\u2015\u2015\u2015\u2015\u2015\u2015\n"
            f"\U0001F39F Passe Booyah: {data.get('total_passes', '?')} disponiveis\n"
            f"\U0001F9D2 Personagens: {pers.get('envios_disponiveis', '?')} disponiveis\n"
            f"\U0001F455 Trajes: {ninja.get('envios_disponiveis', '?')} disponiveis\n"
            f"\U0001F3AD Emotes: {emotes.get('envios_disponiveis', '?')} disponiveis"
        )
        await update.message.reply_text(msg, parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")


# ===================== /personagem <uid> =====================
async def personagem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID) and uid not in PASSE_USUARIOS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /personagem <uid>")
        return
    player_id = context.args[0]
    keyboard = [[
        InlineKeyboardButton("✅ Confirmar", callback_data=f"personagem_confirm_{player_id}"),
        InlineKeyboardButton("❌ Cancelar", callback_data="personagem_cancel")
    ]]
    await update.message.reply_text(
        f"🧑 Confirma o envio de *50 personagens* para o UID `{player_id}`?\n"
        f"⚠️ Nível mínimo do jogador: 10. Entrega pode demorar (até 6 min).",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )


async def personagem_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    print(f"[CB] personagem_callback data={query.data}")
    if query.data == "personagem_cancel":
        await query.edit_message_text("❌ Cancelado.")
        return
    if query.data.startswith("personagem_confirm_"):
        player_id = query.data.replace("personagem_confirm_", "")
        await query.edit_message_text("📦 Enviando personagens, aguarde (pode levar minutos)...")
        try:
            resp = requests.post(
                f"{PASSE_BASE_URL}/api/v1/order-personagem",
                headers={"Content-Type": "application/json"},
                json={"token": PASSE_API_TOKEN, "player_id": player_id},
                timeout=360
            )
            try:
                data = resp.json()
            except ValueError:
                await query.edit_message_text(f"⚠️ Resposta inválida da API (HTTP {resp.status_code}). O pedido PODE ter sido processado. NÃO reenvie: confira o extrato da API antes de tentar de novo.")  # _resp_invalida
                return
            if resp.status_code == 207 and data.get("incerto"):
                await query.edit_message_text("⚠️ Resultado incerto — NÃO reenvie. Verifique manualmente antes de tentar de novo.")
                return
            if data.get("success"):
                _jog = data.get("jogador") if isinstance(data.get("jogador"), dict) else {}
                _nick = _jog.get("nickname") or _jog.get("nick")
                _nivel = _jog.get("level")
                _regiao = _jog.get("regiao") or _jog.get("region")
                if not (_nick and _nivel is not None and _regiao):
                    try:
                        _rc = await asyncio.to_thread(lambda: requests.get(f"{PASSE_BASE_URL}/api/v1/consultar/{player_id}", params={"token": PASSE_API_TOKEN}, timeout=20).json())
                        if isinstance(_rc, dict) and _rc.get("success"):
                            _nick = _nick or _rc.get("nickname")
                            _nivel = _nivel if _nivel is not None else _rc.get("level")
                            _regiao = _regiao or _rc.get("regiao")
                    except Exception:
                        pass
                msg = (
                    f"✅ Personagens enviados!\n"
                    f"━━━━━━━━━━━━\n"
                    f"👤 Nick: {_nick or '?'}\n"
                    f"🆔 UID: {player_id}\n"
                    f"📈 Level: {_nivel if _nivel is not None else '?'}\n"
                    f"🌍 Região: {_regiao or '?'}\n"
                    f"🧑 Enviados agora: {data.get('personagens_enviados', '?')}\n"
                    f"📊 Total entregue: {data.get('total_personagens', '?')}"
                )
            else:
                nivel = data.get("nivel")
                nivel_min = data.get("nivel_minimo")
                extra = f" (nível {nivel}, mínimo {nivel_min})" if nivel is not None else ""
                msg = f"❌ {data.get('message', 'Erro ao enviar personagens.')}{extra}"
            await query.edit_message_text(msg)
        except Exception as e:
            await query.edit_message_text(f"❌ Erro: {str(e)}")


# ===================== /traje <uid> <modelo> =====================
async def traje(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID) and uid not in PASSE_USUARIOS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    if len(context.args) < 1:
        await update.message.reply_text(
            "Uso: /traje <uid> [modelo]\n\n"
            "Modelos: " + ", ".join(TRAJES_VALIDOS)
        )
        return
    player_id = context.args[0]
    if len(context.args) >= 2:
        modelo = context.args[1].lower()
        if modelo not in TRAJES_VALIDOS:
            await update.message.reply_text(f"❌ Modelo inválido. Opções: {', '.join(TRAJES_VALIDOS)}")
            return
        keyboard = [[
            InlineKeyboardButton("✅ Confirmar", callback_data=f"traje_confirm_{modelo}_{player_id}"),
            InlineKeyboardButton("❌ Cancelar", callback_data="traje_cancel")
        ]]
        await update.message.reply_text(
            f"👕 Confirma o envio do traje *{nome_traje(modelo)}* (R${preco_traje(modelo)},00) para `{player_id}`?",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    else:
        keyboard = [[InlineKeyboardButton(f"{nome_traje(m)} - R${preco_traje(m)},00", callback_data=f"trajemenu_{m}_{player_id}")] for m in TRAJES_VALIDOS]
        await update.message.reply_text("👕 Escolha o modelo:", reply_markup=InlineKeyboardMarkup(keyboard))


async def traje_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "traje_cancel":
        await query.edit_message_text("❌ Cancelado.")
        return
    if query.data.startswith("trajemenu_"):
        resto = query.data.replace("trajemenu_", "")
        modelo, player_id = resto.split("_", 1)
        keyboard = [[
            InlineKeyboardButton("✅ Confirmar", callback_data=f"traje_confirm_{modelo}_{player_id}"),
            InlineKeyboardButton("❌ Cancelar", callback_data="traje_cancel")
        ]]
        await query.edit_message_text(
            f"👕 Confirma o envio do traje *{nome_traje(modelo)}* (R${preco_traje(modelo)},00) para `{player_id}`?",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
        return
    if query.data.startswith("traje_confirm_"):
        resto = query.data.replace("traje_confirm_", "")
        modelo, player_id = resto.split("_", 1)
        await query.edit_message_text("📦 Enviando traje, aguarde...")
        try:
            resp = requests.post(
                f"{PASSE_BASE_URL}/api/v1/order-traje",
                headers={"Content-Type": "application/json"},
                json={"token": PASSE_API_TOKEN, "player_id": player_id, "modelo": modelo},
                timeout=30
            )
            try:
                data = resp.json()
            except ValueError:
                await query.edit_message_text(f"⚠️ Resposta inválida da API (HTTP {resp.status_code}). O pedido PODE ter sido processado. NÃO reenvie: confira o extrato da API antes de tentar de novo.")  # _resp_invalida
                return
            try:
                resp_info = requests.get(f"{PASSE_BASE_URL}/api/v1/consultar/{player_id}", params={"token": PASSE_API_TOKEN}, timeout=15)
                data_info = resp_info.json()
            except Exception:
                data_info = {}
            nick_comprovante = data_info.get("nickname", "?")
            level_comprovante = data_info.get("level", "?")
            data_comprovante = (datetime.utcnow() - timedelta(hours=3)).strftime("%d/%m/%Y %H:%M")
            if data.get("success"):
                msg = (
                    f"╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮\n"
                    f"│  ✅️ TRAJE ENVIADO COM SUCESSO  !\n"
                    f"╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"📦 Produto: Traje !\n"
                    f"✅️ {data.get('modelo_nome') or nome_traje(modelo)}\n"
                    f"👤 Jogador: {nick_comprovante}\n"
                    f"🆔 UID: {player_id}\n"
                    f"⭐ Nível: {level_comprovante}\n"
                    f"📅 Data: {data_comprovante}\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"🏅 OBRIGADO PELA COMPRA!\n"
                    f"༒REBELDE༒ VENDAS"
                )
            else:
                msg = f"❌ {data.get('message', 'Erro ao enviar traje.')}"
            await query.edit_message_text(msg)
        except Exception as e:
            await query.edit_message_text(f"❌ Erro: {str(e)}")


# ===================== /emote <uid> =====================
async def emote(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID) and uid not in PASSE_USUARIOS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    if not context.args:
        await update.message.reply_text("Uso: /emote <uid>")
        return
    player_id = context.args[0]
    try:
        resp = requests.get(f"{PASSE_BASE_URL}/api/v1/emotes", timeout=15)
        data = resp.json()
        emotes = data.get("emotes", [])
        if not emotes:
            await update.message.reply_text("❌ Nenhum emote disponível na vitrine agora.")
            return
        keyboard = [
            [InlineKeyboardButton(f"{e['nome']} - R${preco_venda(e['preco']):.2f}", callback_data=f"emote_pick|{e['slug']}|{player_id}|{preco_venda(e['preco'])}")]
            for e in emotes
        ]
        await update.message.reply_text("🎭 Escolha o emote:", reply_markup=InlineKeyboardMarkup(keyboard))
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")


async def emote_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "emote_cancel":
        await query.edit_message_text("❌ Cancelado.")
        return
    if query.data.startswith("emote_pick|"):
        _, slug, player_id, venda = query.data.split("|")
        keyboard = [[
            InlineKeyboardButton("✅ Confirmar", callback_data=f"emote_confirm|{slug}|{player_id}|{venda}"),
            InlineKeyboardButton("❌ Cancelar", callback_data="emote_cancel")
        ]]
        await query.edit_message_text(
            f"🎭 Confirma o envio do emote *{slug}* (R${venda}) para `{player_id}`?",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
        return
    if query.data.startswith("emote_confirm|"):
        _, slug, player_id, venda = query.data.split("|")
        await query.edit_message_text("📦 Enviando emote, aguarde...")
        try:
            resp = requests.post(
                f"{PASSE_BASE_URL}/api/v1/order-emote",
                headers={"Content-Type": "application/json"},
                json={"token": PASSE_API_TOKEN, "player_id": player_id, "emote": slug},
                timeout=30
            )
            try:
                data = resp.json()
            except ValueError:
                await query.edit_message_text(f"⚠️ Resposta inválida da API (HTTP {resp.status_code}). O pedido PODE ter sido processado. NÃO reenvie: confira o extrato da API antes de tentar de novo.")  # _resp_invalida
                return
            try:
                resp_info = requests.get(f"{PASSE_BASE_URL}/api/v1/consultar/{player_id}", params={"token": PASSE_API_TOKEN}, timeout=15)
                data_info = resp_info.json()
            except Exception:
                data_info = {}
            nick_comprovante = data_info.get("nickname", "?")
            level_comprovante = data_info.get("level", "?")
            data_comprovante = (datetime.utcnow() - timedelta(hours=3)).strftime("%d/%m/%Y %H:%M")
            if resp.status_code == 207:
                await query.edit_message_text("⚠️ Resultado incerto — NÃO reenvie. Confira manualmente antes de tentar de novo.")
                return
            if data.get("success"):
                msg = (
                    f"╭━━━━━━━━━━━━━━━━━━━━━━━━━━━━╮\n"
                    f"│  ✅️ EMOTE ENVIADO COM SUCESSO  !\n"
                    f"╰━━━━━━━━━━━━━━━━━━━━━━━━━━━━╯\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"📦 Produto: Emote !\n"
                    f"✅️ {data.get('emote_nome', slug)}\n"
                    f"👤 Jogador: {nick_comprovante}\n"
                    f"🆔 UID: {player_id}\n"
                    f"⭐ Nível: {level_comprovante}\n"
                    f"📅 Data: {data_comprovante}\n"
                    f"━━━━━━━━━━━━━━━\n"
                    f"🏅 OBRIGADO PELA COMPRA!\n"
                    f"༒REBELDE༒ VENDAS"
                )
            else:
                msg = f"❌ {data.get('message', 'Erro ao enviar emote.')}"
            await query.edit_message_text(msg)
        except Exception as e:
            await query.edit_message_text(f"❌ Erro: {str(e)}")


# ===================== /codiguin [produto] =====================
async def codiguin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = str(update.message.from_user.id)
    if uid != str(DONO_ID) and uid not in PASSE_USUARIOS:
        await update.message.reply_text("❌ Você não tem permissão para usar este comando.")
        return
    produto = context.args[0] if context.args else "snickers"
    try:
        resp = requests.get(f"{PASSE_BASE_URL}/api/v1/codiguins", timeout=15)
        data = resp.json()
        opcoes = {c["produto"]: c for c in data.get("codiguins", [])}
        if produto not in opcoes:
            disponiveis = ", ".join(opcoes.keys())
            await update.message.reply_text(f"❌ Produto inválido. Disponíveis: {disponiveis}")
            return
        info = opcoes[produto]
        if not info.get("disponivel"):
            await update.message.reply_text(f"❌ Estoque esgotado para {produto}.")
            return
        keyboard = [[
            InlineKeyboardButton("✅ Confirmar", callback_data=f"codiguin_confirm_{produto}"),
            InlineKeyboardButton("❌ Cancelar", callback_data="codiguin_cancel")
        ]]
        await update.message.reply_text(
            f"🎟️ Confirma a compra de *{info.get('nome', produto)}* por R${info.get('preco', '?')}?\n"
            f"Restam {info.get('disponiveis', '?')} código(s).",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")


async def codiguin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "codiguin_cancel":
        await query.edit_message_text("❌ Cancelado.")
        return
    if query.data.startswith("codiguin_confirm_"):
        produto = query.data.replace("codiguin_confirm_", "")
        await query.edit_message_text("📦 Gerando código, aguarde...")
        request_id = str(uuid.uuid4())
        try:
            resp = requests.post(
                f"{PASSE_BASE_URL}/api/v1/order-codiguin",
                headers={"Content-Type": "application/json", "X-Request-Id": request_id},
                json={"token": PASSE_API_TOKEN, "produto": produto},
                timeout=30
            )
            data = resp.json()
            if data.get("success"):
                repetido = " (repetido — mesma compra anterior)" if data.get("repetido") else ""
                msg = (
                    f"✅ Código gerado!{repetido}\n"
                    f"━━━━━━━━━━━━\n"
                    f"🎟️ Produto: {data.get('produto_nome', produto)}\n"
                    f"🔑 Código: `{data.get('codigo', '?')}`\n"
                    f"💵 Debitado: R${data.get('valor_debitado', '?')}\n"
                    f"💰 Saldo atual: R${data.get('saldo_atual', '?')}\n"
                    f"📦 Estoque restante: {data.get('estoque_restante', '?')}"
                )
            else:
                msg = f"❌ {data.get('message', 'Erro ao gerar código.')}"
            await query.edit_message_text(msg, parse_mode="Markdown")
        except Exception as e:
            await query.edit_message_text(f"❌ Erro: {str(e)}")


CUSTOS_SOYXA = {"passe": 2.80, "passe_lote": 2.80, "personagem": 1.40, "traje": 13.00, "emote": 10.0}
MENSALIDADE_SOYXA = 10.0
SALDO_MINIMO_SOYXA = 20.0
_NOMES_CONT = {"likes": "👍 Likes", "passe": "🎫 Passe", "passe_lote": "🎫 Passe VIP", "personagem": "🧑 Personagem", "traje": "🥷 Traje", "emote": "🎭 Emote", "diamante": "💎 Diamantes", "mensalidade_vip": "📆 Mensalidade VIP", "reativacao_vip": "🔓 Reativação VIP"}

def _brl(x):
    return "R$" + f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def _contador_dados():
    usos = load_usos()
    vendas = [v for v in (usos.get("comprovantes") or {}).values()]
    try:
        r = _req.get(f"https://api.github.com/gists/{_gist()}", headers=_gh(), timeout=20).json()
        arq = r["files"].get("usos_passe.json")
        passe = _json.loads(arq["content"]) if arq else {}
        vendas += [v for v in (passe.get("comprovantes") or {}).values()]
    except Exception as e:
        print("[CONTADOR] passe:", type(e).__name__)
    return usos, vendas

def _contador_mes(vendas, mes, ano, custos_emote=None):
    custos_emote = custos_emote or {}
    por = {}
    for v in vendas:
        if not isinstance(v, dict):
            continue
        try:
            d = datetime.fromisoformat(str(v.get("criado_em")).replace("Z", "+00:00")).replace(tzinfo=None) - timedelta(hours=3)
            valor = float(v.get("valor") or 0)
        except Exception:
            continue
        if d.month != mes or d.year != ano:
            continue
        tipo = str(v.get("tipo") or "outro")
        res = v.get("resultado")
        ok = isinstance(res, dict) and bool(res.get("sucesso"))
        qtd = 1
        if tipo == "passe_lote":
            try:
                qtd = int(v.get("quantidade") or max(1, round(valor / 4.20)))
            except Exception:
                qtd = 1
        base = CUSTOS_SOYXA.get(tipo, 0.0)
        if tipo == "diamante":
            try:
                base = float(_CUSTO_DIAMANTES.get(int(v.get("quantidade") or 0), 0.0))
            except Exception:
                base = 0.0
        if tipo == "emote":
            sl = str(v.get("slug") or "")
            if sl and sl in custos_emote:
                base = float(custos_emote[sl])
            elif valor >= 18:
                base = 13.0
        custo = base * qtd if ok else 0.0
        a = por.setdefault(tipo, [0, 0.0, 0.0])
        a[0] += qtd if tipo == "passe_lote" else 1
        a[1] += valor
        a[2] += custo
    return por

def _custos_emotes():
    try:
        d = requests.get(f"{PASSE_BASE_URL}/api/v1/emotes", timeout=15).json()
        return {str(e.get("slug")): float(e.get("preco")) for e in d.get("emotes", []) if e.get("slug") and e.get("preco") is not None}
    except Exception as ex:
        print("[CONTADOR] emotes:", type(ex).__name__)
        return {}

def _saldo_soyxa():
    try:
        t = requests.get(f"{PASSE_BASE_URL}/api/v1/check-balance", params={"token": PASSE_API_TOKEN}, timeout=15).text.strip()
        d = dict(p.split("=", 1) for p in t.split() if "=" in p)
        return float(d.get("saldo"))
    except Exception:
        return None

async def contador_cmd(update, context):  # _CONTADOR
    import re as _re
    if not eh_dono(update.message.from_user.id):
        await update.message.reply_text("⚠️ Apenas o dono pode usar esse comando.")
        return
    agora = datetime.utcnow() - timedelta(hours=3)
    mes, ano = agora.month, agora.year
    args = context.args or []
    if args and args[0].lower() in ("recarga", "gasto", "desfazer"):
        acao = args[0].lower()
        usos = await asyncio.to_thread(load_usos)
        lanc = usos.setdefault("financeiro", {}).setdefault("lancamentos", [])
        if acao == "desfazer":
            if not lanc:
                await update.message.reply_text("Nada pra desfazer.")
                return
            u = lanc.pop()
            msg = "↩️ Removido: " + u.get("tipo", "") + " " + _brl(u.get("valor", 0)) + " " + u.get("desc", "")
        else:
            try:
                valor = float(args[1].replace(",", "."))
                if valor <= 0:
                    raise ValueError
            except Exception:
                await update.message.reply_text("Uso: /contador recarga 40  ou  /contador gasto 15 descrição")
                return
            lanc.append({"data": agora.strftime("%Y-%m-%d"), "tipo": acao, "valor": valor, "desc": " ".join(args[2:])[:60]})
            msg = "✅ Registrado: " + acao + " " + _brl(valor)
        ok = await asyncio.to_thread(save_usos, usos)
        await update.message.reply_text(msg if ok else "⚠️ Não consegui salvar, tenta de novo.")
        return
    if args:
        m = _re.fullmatch(r"(\d{1,2})/(\d{4})", args[0])
        if not m or not (1 <= int(m.group(1)) <= 12):
            await update.message.reply_text("Uso: /contador  ou  /contador 11/2026")
            return
        mes, ano = int(m.group(1)), int(m.group(2))
    usos, vendas = await asyncio.to_thread(_contador_dados)
    saldo = await asyncio.to_thread(_saldo_soyxa)
    custos_emote = await asyncio.to_thread(_custos_emotes)
    por = _contador_mes(vendas, mes, ano, custos_emote)
    linhas = ["📊 CONTADOR " + str(mes).zfill(2) + "/" + str(ano), "━━━━━━━━━━━━"]
    ent = cus = 0.0
    if not por:
        linhas.append("Nenhuma venda registrada nesse mês.")
    for tipo, (n, rec, cust) in sorted(por.items(), key=lambda x: -x[1][1]):
        ent += rec
        cus += cust
        linhas.append(_NOMES_CONT.get(tipo, tipo) + ": " + str(n) + "x | " + _brl(rec) + " | lucro " + _brl(rec - cust))
    pref = ano * 100 + mes
    gastos = 0.0
    recargas = 0.0
    det = []
    for l in (usos.get("financeiro") or {}).get("lancamentos", []):
        try:
            if int(l["data"][:4]) * 100 + int(l["data"][5:7]) != pref:
                continue
            if l.get("tipo") == "recarga":
                recargas += float(l["valor"])
            else:
                gastos += float(l["valor"])
                det.append("   • " + _brl(float(l["valor"])) + " " + l.get("desc", ""))
        except Exception:
            continue
    liquido = ent - cus - MENSALIDADE_SOYXA - gastos
    linhas += ["", "💵 Entradas: " + _brl(ent), "📦 Custo dos produtos: " + _brl(cus), "🧾 Lucro dos produtos: " + _brl(ent - cus), "➖ Mensalidade Soyxa: " + _brl(MENSALIDADE_SOYXA)]
    if gastos:
        linhas.append("➖ Outros gastos: " + _brl(gastos))
        linhas += det
    linhas.append("✅ LUCRO LÍQUIDO: " + _brl(liquido))
    if recargas:
        linhas.append("🔄 Recargas no mês (viram saldo): " + _brl(recargas))
    if saldo is not None:
        linhas.append("💰 Saldo Soyxa agora: " + _brl(saldo))
        if saldo < SALDO_MINIMO_SOYXA + 5:
            linhas.append("⚠️ Perto do mínimo de R$20. 7 dias abaixo disso = conta suspensa!")
    await update.message.reply_text("\n".join(linhas))

app.add_handler(CommandHandler("contador", contador_cmd))

def _pb_links(item):
    import re as _r
    m = _r.search(r"/v/([A-Za-z0-9_-]+)", str(item.get("url") or ""))
    if not m:
        return None
    pid = m.group(1)
    h = requests.get(PUSSYBOX_BASE + str(item.get("url")), headers={"User-Agent": "Mozilla/5.0"}, timeout=30).text
    e = _r.escape(pid)
    def _n(x):
        mm = _r.search(r"-(\d+)\.", x)
        return int(mm.group(1)) if mm else 0
    midia = sorted(set(_r.findall(r"/media/" + e + r"(?:-\d+)?\.(?:jpg|jpeg|png|webp|mp4|mov|webm)", h)), key=_n)
    aud = _r.findall(r"/media/" + e + r"(?:-\d+)?\.(?:m4a|mp3)", h)
    zm = _r.search(r'"zip":\{"url":"([^"]+)"', h)
    try:
        qtd = int(((item.get("post") or {}).get("media")) or 1)
    except Exception:
        qtd = 1
    principal = [x for x in midia if _n(x) == 0]
    numeradas = [x for x in midia if _n(x) > 0]
    if qtd <= 1 and principal:
        fotos = principal[:1]
    else:
        fotos = (numeradas or principal)[:max(qtd, 1)]
    return {"pid": pid, "fotos": fotos, "audio": aud[0] if aud else None, "zip": zm.group(1).replace("\\/", "/") if zm else None}

def _pb_baixar(caminho, pasta):
    import os
    nome = os.path.basename(caminho.split("?")[0]) or "arquivo"
    path = os.path.join(pasta, nome)
    try:
        r = requests.get(PUSSYBOX_BASE + caminho, headers={"User-Agent": "Mozilla/5.0"}, stream=True, timeout=(15, 120))
        if r.status_code != 200:
            return None, "PussyBox HTTP " + str(r.status_code)
        if int(r.headers.get("Content-Length") or 0) > 49 * 1024 * 1024:
            return None, "arquivo maior que 50 MB (limite do Telegram)"
        total = 0
        with open(path, "wb") as f:
            for ch in r.iter_content(262144):
                total += len(ch)
                if total > 49 * 1024 * 1024:
                    return None, "arquivo maior que 50 MB (limite do Telegram)"
                f.write(ch)
        return path, None
    except Exception as ex:
        return None, type(ex).__name__

async def _pb_botoes(update, context, st, item, texto):
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup
    info = await asyncio.to_thread(_pb_links, item)
    if not info:
        return False
    pid = info["pid"]
    context.bot_data.setdefault("pb", {})[pid] = info
    linha = []
    if info["fotos"]:
        linha.append(InlineKeyboardButton("📸 Foto/Vídeo", callback_data="pb:f:" + pid))
    if info["audio"]:
        linha.append(InlineKeyboardButton("🎵 Áudio", callback_data="pb:a:" + pid))
    if info["zip"]:
        linha.append(InlineKeyboardButton("📦 ZIP", callback_data="pb:z:" + pid))
    if not linha:
        return False
    await st.edit_text(texto + "\n\nEscolha o que baixar (vale por ~20 min):", reply_markup=InlineKeyboardMarkup([linha]))
    return True

async def pb_callback(update, context):
    import os, tempfile, shutil
    q = update.callback_query
    uid_t = str(q.from_user.id)
    if uid_t != str(DONO_ID) and uid_t not in PASSE_USUARIOS:
        await q.answer("Sem permissão.", show_alert=True)
        return
    try:
        _, kind, pid = q.data.split(":", 2)
    except Exception:
        await q.answer()
        return
    info = (context.bot_data.get("pb") or {}).get(pid)
    if not info:
        await q.answer("Expirou. Mande o link de novo.", show_alert=True)
        return
    await q.answer("Baixando...")
    if kind == "f":
        caminhos = info["fotos"]
    elif kind == "a":
        caminhos = [info["audio"]] if info["audio"] else []
    else:
        caminhos = [info["zip"]] if info["zip"] else []
    chat_id = q.message.chat_id
    d = tempfile.mkdtemp()
    try:
        for c in caminhos[:10]:
            path, erro = await asyncio.to_thread(_pb_baixar, c, d)
            if not path:
                await context.bot.send_message(chat_id, "❌ " + str(erro)[:200])
                continue
            ext = os.path.splitext(path)[1].lower()
            with open(path, "rb") as f:
                if ext in (".jpg", ".jpeg", ".png", ".webp") and os.path.getsize(path) <= 10 * 1024 * 1024:
                    await context.bot.send_photo(chat_id, f)
                elif ext in (".mp4", ".mov", ".webm"):
                    await context.bot.send_video(chat_id, f, supports_streaming=True)
                elif ext in (".m4a", ".mp3"):
                    await context.bot.send_audio(chat_id, f)
                else:
                    await context.bot.send_document(chat_id, f)
    except Exception as ex:
        print("[PB] callback falhou: " + str(ex))
        await context.bot.send_message(chat_id, "❌ Falha ao enviar: " + str(ex)[:200])
    finally:
        shutil.rmtree(d, ignore_errors=True)

from telegram.ext import CallbackQueryHandler as _CQH
app.add_handler(_CQH(pb_callback, pattern=r"^pb:"), group=-1)

app.add_handler(CommandHandler("saldo", saldo))
app.add_handler(CommandHandler("estoque", estoque))
app.add_handler(CommandHandler("personagem", personagem))
app.add_handler(CallbackQueryHandler(personagem_callback, pattern="^personagem_"))
app.add_handler(CommandHandler("traje", traje))
app.add_handler(CallbackQueryHandler(traje_callback, pattern="^traje|^trajemenu_"))
app.add_handler(CommandHandler("emote", emote))
app.add_handler(CallbackQueryHandler(emote_callback, pattern="^emote_"))
app.add_handler(CommandHandler("codiguin", codiguin))
app.add_handler(CallbackQueryHandler(codiguin_callback, pattern="^codiguin_"))



async def webhookinfo_cmd(update, context):
    import os
    tok = os.environ.get("BOT_TOKEN", "")
    r = _req.get(f"https://api.telegram.org/bot{tok}/getWebhookInfo", timeout=20)
    await update.message.reply_text(f"```\n{r.text}\n```", parse_mode="Markdown")

app.add_handler(CommandHandler('banff', banff))
app.add_handler(CommandHandler("webhookinfo", webhookinfo_cmd))

app.add_handler(CommandHandler("manutencao", manutencao))
app.run_polling(drop_pending_updates=True, allowed_updates=Update.ALL_TYPES, close_loop=False)


