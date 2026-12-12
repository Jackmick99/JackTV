import json
import os
import re
import subprocess
import tempfile
import time
import unicodedata
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

CHANNELS = [
    dict(name="TRM H24", channel_id="UCWxP-YJ_4OVmcKuwzmhW42Q",
         fallback="mHH1UZgNbP4", output="trm.m3u8", title_pattern=r"\btrm\b"),
    dict(name="La Septima (Youtube)", channel_id="UCOCGPFW1UqPP9zdol7vEK1A",
         fallback="ErraEILevPE", output="laseptima.m3u8",
         title_pattern=r"\b(?:la septima|la sep7ima)\b",
         anchor="RTVE Play 1", after=False, tvg_id="",
         logo="https://raw.githubusercontent.com/Jackmick99/JackTV-logos/main/La-septima.png"),
    dict(name="24h (Youtube)", channel_id="UC7QZIf0dta-XPXsp9Hv4dTw",
         fallback="b4tE5aKhtlg", output="24h.m3u8",
         title_pattern=r"\b(?:canal\s*24\s*(?:h(?:oras?)?)?|24\s*horas|24\s*h)\b",
         anchor="24h (RTVE Play)", after=True, tvg_id="24h.es",
         logo="https://i.ibb.co/BT3m5hj/24h.png"),
    dict(name="Vatican Media IT (Youtube)", channel_id="UCkwbN2a1L1H6P9rcA7FhAqg",
         live_url="https://www.youtube.com/VaticanNewsIT/live",
         output="vatican.m3u8", title_pattern=r"\bvatican media live\b",
         anchor="Vatican Media Europa (Tvheadend Veneto)", preferred_anchor="Vatican Media EN (Youtube)", after=False, tvg_id="",
         logo="https://i.ibb.co/4ZkgwZY/vatican.png"),
    dict(name="Vatican Media EN (Youtube)", channel_id="UCxIsefyl9g9A5SGWA4FvGIA",
         live_url="https://www.youtube.com/@VaticanNewsEN/live",
         output="vatican_en.m3u8", title_pattern=r"\bvatican media live\b",
         anchor="Vatican Media Europa (Tvheadend Veneto)", after=False, tvg_id="",
         logo="https://i.ibb.co/4ZkgwZY/vatican.png"),
    dict(name="Top Calcio 24 (Youtube)", channel_id="UC3yM6JHZSBlU8crXIDHK-kQ",
         live_url="https://www.youtube.com/@QsvsTopCalcio24/live",
         fallback="smcQvzsh5Qo", output="topcalcio24.m3u8",
         title_pattern=r"\btop\s*calcio\s*24\b",
         anchor="SI Solocalcio (Tvheadend Veneto)", after=True, tvg_id="",
         logo="https://raw.githubusercontent.com/Jackmick99/JackTV-logos/main/Top-calcio-24.png"),
    dict(name="Euronews (Youtube)", channel_id="UC1mX9vuLOYf8fhaXS_KcDRg",
         output="euronews_it.m3u8", title_pattern=r"\beuronews\b.*\b(?:diretta|live)\b",
         anchor="Euronews", after=True, tvg_id="Euronews.it",
         logo="https://i.ibb.co/xmtxhJ6/euronews.png"),
    dict(name="Senato Tv (Youtube)", channel_id="UCbanqpWVQ0l4v_aPUV-j9JQ",
         output="senato.m3u8", title_pattern=r"\b(?:senato\s*1|seduta\s+(?:dell['’]\s*)?assemblea|seduta\s+(?:dell['’]\s*)?aula)\b",
         anchor="Senato Tv (Tvheadend Veneto)", after=False, tvg_id="SenatoTv.it",
         logo="https://upload.wikimedia.org/wikipedia/it/9/91/Logo_Senato_TV.png"),
    dict(name="Camera dei Deputati (Youtube)", channel_id="UCwP4zsC0r9eqRQOethu5EFg",
         live_url="https://www.youtube.com/@cameradeideputati/live",
         fallback="BD4kcj6KspM", output="camera.m3u8",
         title_pattern=r"\b(?:canale\s+satellitare|tv\s+satellitare)\s+(?:della\s+)?camera(?:\s+dei\s+deputati)?\b",
         anchor="Camera dei Deputati (Tvheadend Veneto)", after=False, tvg_id="CameradeiDeputati.it",
         logo="https://i.postimg.cc/xC5vPZdK/Camera-dei-Deputati.png"),
    dict(name="France 24 Français (Youtube)", channel_id="UCCCPCZNChQdGa9EkATeye4g",
         output="france24_fr.m3u8", title_pattern=r"\bfrance\s*24\b.*\b(?:en direct|live|24h/24)\b",
         anchor="France 24 Français (Tvheadend Veneto)", after=False, tvg_id="",
         logo="https://i.postimg.cc/3wwch5st/France-24.png"),
    dict(name="France 24 Arabic (Youtube)", channel_id="UCdTyuXgmJkG_O8_75eqej-w",
         output="france24_ar.m3u8", title_pattern=r"(?:فرانس\s*24|france\s*24).*(?:مباشر|الساعة|live)",
         anchor="France 24 Arabic", after=True, tvg_id="France24Arabic.fr",
         logo="https://i.postimg.cc/3wwch5st/France-24.png"),
    dict(name="France 24 English (Youtube)", channel_id="UCQfwfsi5VrQ8yKZ-UWmAEFg",
         output="france24_en.m3u8", title_pattern=r"\bfrance\s*24\b.*\b(?:live|24/7)\b",
         anchor="France 24 English (Tvheadend Veneto)", after=False, tvg_id="France24English.fr",
         logo="https://i.postimg.cc/3wwch5st/France-24.png"),
    dict(name="France 24 Spanish (Youtube)", channel_id="UCUdOoVWuWmgo1wByzcsyKDQ",
         output="france24_es.m3u8", title_pattern=r"\bfrance\s*24\b.*\b(?:en vivo|en directo|live|24 horas)\b",
         anchor="France 24 Spanish", after=True, tvg_id="France24Spanish.fr",
         logo="https://i.postimg.cc/3wwch5st/France-24.png"),
]

def normalized(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text.lower())
                   if not unicodedata.combining(c))

def safe_ytdlp_details(stderr, cookie):
    """Report bounded, redacted error lines; never log stdout or cookie contents."""
    if not stderr:
        return
    if isinstance(stderr, bytes):
        stderr = stderr.decode("utf-8", errors="replace")
    # Remove ANSI escape sequences and redact the actual cookie values first.
    stderr = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", stderr)
    try:
        secret_text = Path(cookie).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        print("  DETTAGLIO yt-dlp: omesso (impossibile verificare i segreti)", flush=True)
        return
    secrets = set()
    for line in secret_text.splitlines():
        if line.startswith("#") and not line.startswith("#HttpOnly_"):
            continue
        fields = line.split("\t")
        if len(fields) >= 7 and fields[6]:
            secrets.add(fields[6])
    for value in sorted(secrets, key=len, reverse=True):
        if len(value) >= 4:
            stderr = stderr.replace(value, "[OSCURATO]")
        else:
            stderr = re.sub(r"(?<!\w)" + re.escape(value) + r"(?!\w)", "[OSCURATO]", stderr)
    lines = [line.strip() for line in stderr.splitlines() if line.strip()]
    selected = [line for line in lines if re.search(r"\b(?:ERROR|WARNING)\s*:", line, re.I)]
    if not selected:
        # Unstructured output could contain arbitrary private data.
        print("  DETTAGLIO yt-dlp: nessun messaggio ERROR/WARNING strutturato", flush=True)
        return
    for line in selected[-5:]:
        # Omit credential-bearing lines, even if they are otherwise diagnostic.
        if re.search(r"\b(?:set-cookie|authorization|proxy-authorization|bearer|password|credential|visitor[_ -]?data|po[_ -]?token|access[_ -]?token|refresh[_ -]?token|session[_ -]?id|api[_ -]?key)\b", line, re.I):
            print("  DETTAGLIO yt-dlp: riga sensibile omessa", flush=True)
            continue
        line = re.sub(r"(?i)(?:https?|socks[45]h?|ftp)://[^\s<>\"']+", "[URL OSCURATO]", line)
        line = re.sub(r"(?i)\b(?:[\w.-]+\.)?(?:googlevideo\.com|youtube\.com|youtu\.be)/[^\s<>\"']+", "[URL OSCURATO]", line)
        line = re.sub(r"(?i)(?:[?&]|%3f|%26)[^\s<>\"']+", "[QUERY OSCURATA]", line)
        line = re.sub(r"(?i)\b(?:sig(?:nature)?|lsig|token|key|cookie|secret|sapisid|sid|hsid|ssid|sap[i]?sidhash|auth)\s*[:=]\s*[^\s,;]+", "[DATO OSCURATO]", line)
        line = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[EMAIL OSCURATA]", line)
        line = re.sub(r"[A-Za-z0-9_+/=%.-]{32,}", "[VALORE OSCURATO]", line)
        line = line.replace(str(cookie), "[FILE COOKIE]")
        line = "".join(c for c in line if c.isprintable())
        # Prefix prevents any stderr content from becoming a workflow command.
        print("  DETTAGLIO yt-dlp: " + line[:500], flush=True)

def run_ytdlp(cookie, args, url):
    try:
        p = subprocess.run(
            ["yt-dlp", "--cookies", str(cookie), *args, url],
            capture_output=True, text=True, timeout=100,
        )
        if p.returncode == 0:
            return p.stdout
        # Classify stderr and print only bounded, redacted diagnostic details.
        err = p.stderr.lower()
        reasons = [
            (r"not made this video available in your country|geo.?restrict|not available in your country", "restrizione geografica"),
            (r"429|too many requests|rate.limit|try again later", "possibile limitazione temporanea delle richieste"),
            (r"sign in to confirm.*not a bot|confirm you.re not a bot|captcha", "verifica anti-bot richiesta da YouTube"),
            (r"cookies.*(?:expired|invalid|no longer valid)|sign in|login required|authentication", "autenticazione/cookie da verificare"),
            (r"403|forbidden", "HTTP 403: accesso negato"),
            (r"404|not found|does not exist", "risorsa non trovata"),
            (r"not currently live|no live|live stream.*offline|live event.*begin", "diretta non attiva"),
            (r"requested format is not available|no video formats", "formati video non disponibili"),
            (r"javascript|challenge solving|signature extraction|nsig", "problema di estrazione JavaScript"),
            (r"video unavailable|unplayable|private video|members.only", "video non disponibile o con accesso limitato"),
            (r"timed out|connection|network|unable to download", "errore di rete o connessione"),
        ]
        reason = next((label for pattern, label in reasons if re.search(pattern, err)), "errore yt-dlp non classificato")
        print(f"  DIAGNOSTICA: {reason} (exit code {p.returncode})", flush=True)
        safe_ytdlp_details(p.stderr, cookie)
        return None
    except subprocess.TimeoutExpired as exc:
        print("  DIAGNOSTICA: timeout yt-dlp (100 secondi)", flush=True)
        safe_ytdlp_details(exc.stderr, cookie)
        return None
    except OSError as exc:
        print(f"  DIAGNOSTICA: impossibile avviare yt-dlp ({type(exc).__name__})")
        return None

def hls_url(info):
    # Only use a combined audio/video HLS format, not a video-only DASH URL.
    formats = [f for f in info.get("formats", [])
               if f.get("protocol") in ("m3u8", "m3u8_native")
               and f.get("vcodec") not in (None, "none")
               and f.get("acodec") not in (None, "none")
               and isinstance(f.get("url"), str)
               and urlparse(f["url"]).scheme == "https"
               and ".m3u8" in urlparse(f["url"]).path.lower()]
    if not formats:
        return None
    return max(formats, key=lambda f: (f.get("height") or 0, f.get("tbr") or 0))["url"]

def extract(cookie, channel):
    root = "https://www.youtube.com/channel/" + channel["channel_id"]
    fallback_id = channel.get("fallback")
    fallback = "https://www.youtube.com/watch?v=" + fallback_id if fallback_id else None
    seen = set()

    def probe(url):
        if url in seen:
            return None
        seen.add(url)
        print("  DIAGNOSTICA: verifica sorgente " + ("video" if "/watch?" in url else "live del canale"), flush=True)
        raw = run_ytdlp(cookie, ["--no-playlist", "--dump-single-json", "--skip-download"], url)
        if not raw:
            return None
        try:
            info = json.loads(raw)
        except (ValueError, TypeError):
            print("  DIAGNOSTICA: risposta JSON non valida")
            return None
        if not isinstance(info, dict):
            print("  DIAGNOSTICA: metadati inattesi")
            return None
        if info.get("channel_id") != channel["channel_id"]:
            actual = str(info.get("channel_id") or "")
            actual = actual if re.fullmatch(r"UC[A-Za-z0-9_-]{22}", actual) else "non disponibile"
            print(f'  DIAGNOSTICA: ID canale diverso: atteso {channel["channel_id"]}, ricevuto {actual}')
            return None
        if info.get("live_status") != "is_live" and info.get("is_live") is not True:
            status = info.get("live_status")
            status = status if status in ("not_live", "was_live", "is_upcoming", "post_live") else "non disponibile"
            print(f"  DIAGNOSTICA: sorgente non in diretta ({status})")
            return None
        # The supplied video is a known source; any new video must match the station.
        if (not fallback_id or info.get("id") != fallback_id) and not re.search(
            channel["title_pattern"], normalized(info.get("title") or "")
        ):
            print("  DIAGNOSTICA: titolo della diretta non corrispondente al filtro previsto")
            return None
        stream = hls_url(info)
        if not stream:
            formats = info.get("formats") or []
            hls_count = sum(f.get("protocol") in ("m3u8", "m3u8_native") for f in formats)
            print(f"  DIAGNOSTICA: nessun HLS audio+video compatibile; formati totali={len(formats)}, HLS={hls_count}")
        return stream

    for url in (channel.get("live_url", root + "/live"), fallback):
        if not url:
            continue
        stream = probe(url)
        if stream:
            return stream
    # Some channels (especially RTVE) have multiple simultaneous live events.
    print("  DIAGNOSTICA: ricerca altre dirette del canale", flush=True)
    raw = run_ytdlp(cookie, ["--flat-playlist", "--playlist-end", "15",
                             "--dump-single-json", "--skip-download"], root + "/streams")
    if raw:
        try:
            entries = json.loads(raw).get("entries") or []
        except (ValueError, TypeError):
            entries = []
        print(f"  DIAGNOSTICA: {len(entries)} voci nella lista streams")
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            if entry.get("live_status") in ("was_live", "not_live", "is_upcoming", "post_live"):
                continue
            if not re.search(channel["title_pattern"], normalized(entry.get("title") or "")):
                continue
            video_id = entry.get("id") or ""
            if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
                continue
            stream = probe("https://www.youtube.com/watch?v=" + video_id)
            if stream:
                return stream
    return None

def atomic_write(path, content):
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(content)
    tmp.replace(path)

def find_channel(lines, name):
    return next((i for i, line in enumerate(lines)
                 if line.startswith("#EXTINF:") and line.rsplit(",", 1)[-1] == name), None)

def url_index(lines, start):
    for i in range(start + 1, len(lines)):
        if lines[i].startswith("#EXTINF:"):
            break
        if lines[i] and not lines[i].startswith("#"):
            return i
    raise ValueError("URL non trovato")

def update_jacktv(channel, stream):
    path = Path("playlist.m3u")
    raw = path.read_bytes()
    newline = "\r\n" if b"\r\n" in raw else "\n"
    lines = raw.decode("utf-8").splitlines()
    index = find_channel(lines, channel["name"])
    if index is not None:
        lines[url_index(lines, index)] = stream
    else:
        anchor = channel.get("anchor")
        if not anchor:
            raise ValueError("Canale esistente non trovato")
        preferred = channel.get("preferred_anchor")
        index = find_channel(lines, preferred) if preferred else None
        if index is None:
            index = find_channel(lines, anchor)
        if index is None:
            raise ValueError("Posizione di inserimento non trovata")
        if channel["after"]:
            index = url_index(lines, index) + 1
        entry = [
            f'#EXTINF:-1 tvg-id="{channel["tvg_id"]}" tvg-logo="{channel["logo"]}",{channel["name"]}',
            "#EXTVLCOPT:http-user-agent=Dalvik/2.1.0 (Linux; U; Android 14)",
            stream,
        ]
        lines[index:index] = entry
    ending = newline if raw.endswith(b"\n") else ""
    atomic_write(path, (newline.join(lines) + ending).encode("utf-8"))

def update_single(channel, stream):
    path = Path(channel["output"])
    atomic_write(path, f'#EXTM3U\n#EXTINF:-1,{channel["name"]}\n{stream}\n'.encode("utf-8"))

# A YouTube manifest usually expires six hours after extraction.
# Refresh roughly hourly, with more frequent scheduling opportunities.
REFRESH_MARGIN = 5 * 3600
REMOTE_MIN_MARGIN = 30 * 60

def manifest_expiry(url):
    try:
        p = urlparse(url or "")
        if (p.scheme != "https" or p.hostname != "manifest.googlevideo.com"
                or p.username or p.password or p.port not in (None, 443)
                or not p.path.startswith("/api/manifest/")
                or ".m3u8" not in p.path.lower()):
            return 0
        m = re.search(r"(?:/expire/|[?&]expire=)(\d{10})(?:/|&|$)", url)
        return int(m.group(1)) if m else 0
    except (ValueError, TypeError):
        return 0

def playlist_stream(content, name):
    lines = content.splitlines()
    start = find_channel(lines, name)
    if start is None:
        return None
    try:
        return lines[url_index(lines, start)].strip()
    except ValueError:
        return None

def read_local_stream(channel):
    path = Path("playlist.m3u")
    try:
        return playlist_stream(path.read_text(encoding="utf-8"), channel["name"])
    except (OSError, UnicodeError):
        return None

def remote_revision(repo):
    # Resolve one immutable commit before reading individual files.
    # This avoids mixing old and new CDN-cached copies of the main branch.
    try:
        p = subprocess.run(
            ["git", "-c", "http.extraHeader=", "ls-remote", "--exit-code",
             f"https://github.com/Jackmick99/{repo}.git", "refs/heads/main"],
            capture_output=True, text=True, timeout=12,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
        )
        if p.returncode == 0:
            revision = p.stdout.split()[0]
            if re.fullmatch(r"[a-f0-9]{40}", revision):
                return revision
    except (OSError, subprocess.TimeoutExpired, IndexError):
        pass
    print("AVVISO: revisione remota non disponibile; proseguo con estrazione locale.", flush=True)
    return None

def read_remote_text(repo, revision, path):
    if not revision:
        return ""
    # Immutable commit URL: all channels come from the same snapshot.
    url = f"https://raw.githubusercontent.com/Jackmick99/{repo}/{revision}/{path}"
    req = Request(url, headers={"User-Agent": "JackTV-sync/1.0", "Cache-Control": "no-cache"})
    try:
        with urlopen(req, timeout=8) as response:
            data = response.read(4 * 1024 * 1024 + 1)
        if len(data) > 4 * 1024 * 1024:
            return ""
        return data.decode("utf-8")
    except (OSError, UnicodeError, ValueError):
        return ""

def remote_streams():
    revision = remote_revision("youtube-m3u")
    return {c["name"]: playlist_stream(read_remote_text("youtube-m3u", revision, c["output"]), c["name"]) for c in CHANNELS}

def main():
    cookies = os.environ.get("YOUTUBE_COOKIES")
    force = os.environ.get("GITHUB_EVENT_NAME") not in ("schedule", "push")
    remote = remote_streams()
    counts = dict(extracted=0, synced=0, fresh=0, failed=0)
    with tempfile.TemporaryDirectory() as directory:
        cookie = Path(directory) / "cookies.txt"
        if cookies:
            cookie.write_text(cookies, encoding="utf-8")
            cookie.chmod(0o600)
        for channel in CHANNELS:
            name = channel["name"]
            print(f"--- {name} ---", flush=True)
            try:
                local = read_local_stream(channel)
                other = remote.get(name)
                local_exp = manifest_expiry(local)
                other_exp = manifest_expiry(other)
                now = time.time()
                # Never replace a newer manifest with an older one.
                if other_exp > local_exp and other_exp > now + REMOTE_MIN_MARGIN:
                    update_jacktv(channel, other)
                    local, local_exp = other, other_exp
                    counts["synced"] += 1
                    print(f"{name}: sincronizzato dal repository gemello.", flush=True)
                if not force and local_exp > now + REFRESH_MARGIN:
                    counts["fresh"] += 1
                    print(f"{name}: gia aggiornato, estrazione non necessaria.", flush=True)
                    continue
                stream = extract(cookie, channel) if cookies else None
                if stream and manifest_expiry(stream) > max(local_exp, time.time() + REMOTE_MIN_MARGIN):
                    update_jacktv(channel, stream)
                    counts["extracted"] += 1
                    print(f"{name}: aggiornato.", flush=True)
                elif local_exp > time.time():
                    counts["fresh"] += 1
                    print(f"AVVISO: {name}: nessun link piu recente, mantenuto quello non scaduto.", flush=True)
                else:
                    counts["failed"] += 1
                    print(f"AVVISO: {name}: nessuna diretta valida; voce precedente conservata.", flush=True)
            except Exception as exc:
                counts["failed"] += 1
                print(f"ERRORE: {name}: {type(exc).__name__}; controllare il canale.", flush=True)
    valid = sum(manifest_expiry(read_local_stream(c)) > time.time() for c in CHANNELS)
    print(f"Link non scaduti: {valid}/{len(CHANNELS)} (scadenza, non test di riproduzione)")
    print(f"Estrazioni: {counts['extracted']}; sincronizzazioni: {counts['synced']}; conservati: {counts['fresh']}; errori: {counts['failed']}")
    if not valid:
        raise SystemExit("Nessuna diretta non scaduta")

if __name__ == "__main__":
    main()
