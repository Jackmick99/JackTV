import json
import os
import re
import subprocess
import tempfile
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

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
]

def normalized(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text.lower())
                   if not unicodedata.combining(c))

def run_ytdlp(cookie, args, url):
    try:
        p = subprocess.run(
            ["yt-dlp", "--no-warnings", "--cookies", str(cookie), *args, url],
            capture_output=True, text=True, timeout=100,
        )
        return p.stdout if p.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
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
        raw = run_ytdlp(cookie, ["--no-playlist", "--dump-single-json", "--skip-download"], url)
        if not raw:
            return None
        try:
            info = json.loads(raw)
        except (ValueError, TypeError):
            return None
        if info.get("channel_id") != channel["channel_id"]:
            return None
        if info.get("live_status") != "is_live" and info.get("is_live") is not True:
            return None
        # The supplied video is a known source; any new video must match the station.
        if (not fallback_id or info.get("id") != fallback_id) and not re.search(
            channel["title_pattern"], normalized(info.get("title") or "")
        ):
            return None
        return hls_url(info)

    for url in (channel.get("live_url", root + "/live"), fallback):
        if not url:
            continue
        stream = probe(url)
        if stream:
            return stream
    # Some channels (especially RTVE) have multiple simultaneous live events.
    raw = run_ytdlp(cookie, ["--flat-playlist", "--playlist-end", "15",
                             "--dump-single-json", "--skip-download"], root + "/streams")
    if raw:
        try:
            entries = json.loads(raw).get("entries") or []
        except (ValueError, TypeError):
            entries = []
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

def main():
    cookies = os.environ.get("YOUTUBE_COOKIES")
    if not cookies:
        raise SystemExit("Secret YOUTUBE_COOKIES non trovato")
    successes = 0
    with tempfile.TemporaryDirectory() as directory:
        cookie = Path(directory) / "cookies.txt"
        cookie.write_text(cookies, encoding="utf-8")
        cookie.chmod(0o600)
        for channel in CHANNELS:
            try:
                stream = extract(cookie, channel)
                if not stream:
                    print(f'AVVISO: {channel["name"]}: nessuna diretta HLS valida; voce precedente conservata.')
                    continue
                update_jacktv(channel, stream)
                successes += 1
                print(f'{channel["name"]}: aggiornato.')
            except Exception as exc:
                print(f'ERRORE: {channel["name"]}: {type(exc).__name__}; voce precedente conservata.')
    print(f"Canali aggiornati: {successes}/{len(CHANNELS)}")
    if not successes:
        raise SystemExit("Nessuna diretta valida")

if __name__ == "__main__":
    main()
