# JackTV · Canali da recuperare

Il 19 dicembre 2026 la pulizia ha portato la playlist da 849 a 535 flussi, esclusi i separatori geografici. I 314 collegamenti rimossi comprendevano 98 voci Tvheadend Veneto, 69 Tvheadend Sardegna e 147 VPN CH (73 per ciascuno dei due formati e una voce senza formato). Le altre voci VPN restano in lista.

[Consulta la playlist prima della pulizia](https://github.com/Jackmick99/JackTV/blob/79dea2760f4df3b5caebef03401cf7408af2ce6a/playlist.m3u) per ritrovare ordine, link, loghi e identificativi EPG.

## 34 canali o edizioni da recuperare

Per queste voci sono stati rimossi tutti i 60 collegamenti. Le edizioni diverse sono conteggiate separatamente. Per esempio, restano disponibili in elenco Sky News International, le versioni linguistiche di France 24 e Vatican Media IT ed EN. La sezione Bulgaria resta vuota fino al recupero di BNT 4.

| Paese | Canale o edizione | Fonti rimosse | Stato |
|---|---|---|---|
| Italia | Boing Plus | Tvheadend Veneto, Tvheadend Sardegna | Da cercare |
| Italia | Vatican Media Europa | Tvheadend Veneto | Da cercare |
| Italia | Teleregione Live | Tvheadend Sardegna | Da cercare |
| Italia | Catalan Tv | Tvheadend Sardegna | Da cercare |
| Italia | TTS | Tvheadend Sardegna | Da cercare |
| Italia | Radio Onda Sarda | Tvheadend Sardegna | Da cercare |
| Italia | 7Gold Telepadova | Tvheadend Veneto | Da cercare |
| Italia | Telenordest | Tvheadend Veneto | Da cercare |
| Italia | Tv7 Triveneta | Tvheadend Veneto | Da cercare |
| Italia | Video Italia | VPN CH (entrambi) | Da cercare |
| Svizzera | SRF 2 | VPN CH (entrambi) | Da cercare |
| Svizzera | SRF Info | VPN CH (entrambi) | Da cercare |
| Svizzera | RTS 2 | VPN CH (entrambi) | Da cercare |
| Francia | France 24 | VPN CH (entrambi) | Da cercare |
| Francia | MTV France | VPN CH (entrambi) | Da cercare |
| Spagna | Aragon Tv | VPN CH (entrambi) | Da cercare |
| Germania | RTL | VPN CH (entrambi) | Da cercare |
| Germania | Nitro | VPN CH (entrambi) | Da cercare |
| Germania | RTL 2 | VPN CH (entrambi) | Da cercare |
| Germania | VOX | VPN CH (entrambi) | Da cercare |
| Germania | Super RTL | VPN CH (entrambi) | Da cercare |
| Germania | Eurosport DE | VPN CH (entrambi) | Da cercare |
| Germania | Sport1 | VPN CH (entrambi) | Da cercare |
| Germania | Deluxe Music | VPN CH (entrambi) | Da cercare |
| Regno Unito | Sky News | VPN CH (entrambi) | Da cercare |
| Regno Unito | ITV 2 | VPN CH (entrambi) | Da cercare |
| Regno Unito | ITV 3 | VPN CH (entrambi) | Da cercare |
| Regno Unito | ITV 4 | VPN CH (entrambi) | Da cercare |
| Regno Unito | Channel 4 | VPN CH (entrambi) | Da cercare |
| Regno Unito | Channel 5 | VPN CH (entrambi) | Da cercare |
| Stati Uniti | CNN International | VPN CH (entrambi) | Da cercare |
| Brasile | Rede Record Int | VPN CH (entrambi) | Da cercare |
| Polonia | 4Fun Dance | Tvheadend Veneto | Da cercare |
| Bulgaria | BNT 4 - BNT World | Tvheadend Veneto, VPN CH (entrambi) | Da cercare |

## 53 canali rimasti con un solo collegamento

Tve Europa (RTVE Play) è rimasto da solo dopo la rimozione della voce VPN CH senza formato. Va verificato separatamente dai 52 canali della prova iniziale.

Prova del 19 dicembre 2026 dalla rete di verifica con User-Agent Dalvik Android 14. FFmpeg ha riprodotto cinque secondi di audio e video per 18 canali. Gli altri 34 richiedono un controllo dal player abituale. Tutti e 52 i collegamenti sono rimasti in playlist.

Un errore HTTP può riguardare anche una variante o un segmento. Un 403 indica accesso negato dalla rete di prova. Per le voci con DRM il controllo si è fermato al manifest. Gli esiti valgono per la prova indicata.

| Paese | Voce conservata | Esito |
|---|---|---|
| Italia | Rai 3 Veneto | HTTP 404 |
| Italia | Rai 3 Sardegna | HTTP 404 |
| Italia | Italia 136 (France 24) | HTTP 403 |
| Italia | Videolina | HTTP 403 |
| Italia | L'Unione Tv | HTTP 403 |
| Italia | Sardegna 1 | HTTP 403 |
| Italia | Aristanis Tv | HTTP 404 |
| Italia | Radio Televisione Sarda | Riproduzione incompleta |
| Italia | Radio Italia | Tempo di attesa superato |
| Italia | Alma Tv | HTTP 403 |
| Svizzera | RSI La1 | HTTP 403 |
| Svizzera | RSI La2 | HTTP 403 |
| Svizzera | SRF 1 | DRM rilevato, riproduzione non verificata |
| Svizzera | RTS 1 | HTTP 503 |
| Francia | France 2 (VPN) | Traccia audio o video non trovata |
| Francia | France 3 (VPN) | Traccia audio o video non trovata |
| Francia | France 4 (VPN) | Traccia audio o video non trovata |
| Francia | France 5 (VPN) | Traccia audio o video non trovata |
| Francia | France:info | Tempo di attesa superato |
| Francia | TF1 | HTTP 404 |
| Francia | M6 | DRM rilevato, riproduzione non verificata |
| Francia | W9 | DRM rilevato, riproduzione non verificata |
| Francia | TMC | HTTP 404 |
| Francia | Canal+ en clair (VPN) | Tempo di attesa superato |
| Francia | arte FR (VPN) | Traccia audio o video non trovata |
| Francia | TV5Monde Europe | Tempo di attesa superato |
| Portogallo | RTP Mundo | HTTP 204, risposta vuota |
| Germania | ZDF (SK) | Nessuna risposta HTTP |
| Germania | NDR Fernsehen | Tempo di attesa superato |
| Austria | ORF 2 | DRM rilevato, riproduzione non verificata |
| Austria | Servus Tv | DRM rilevato, riproduzione non verificata |
| Regno Unito | BBC Two (m3u8 VPN) | HTTP 403 |
| Regno Unito | BBC Four (m3u8 VPN) | HTTP 403 |
| Giappone | NHK World Japan | Risposta diversa da un manifest utilizzabile |
| Italia | RTV San Marino | Audio e video confermati |
| Italia | Sky TG24 | Audio e video confermati |
| Italia | TV2000 | Audio e video confermati |
| Italia | Telesardegna | Audio e video confermati |
| Italia | Tele Costa Smeralda | Audio e video confermati |
| Italia | Uno4 Tv | Audio e video confermati |
| Italia | A3 Nordest | Audio e video confermati |
| Italia | Rete Veneta | Audio e video confermati |
| Italia | Televenezia | Audio e video confermati |
| Italia | Orler TV | Audio e video confermati |
| Italia | ACI Sport Tv | Audio e video confermati |
| Spagna | Star tve (RTVE Play) | Audio e video confermati |
| Regno Unito | BBC News | Audio e video confermati |
| Brasile | Record News | Audio e video confermati |
| Polonia | TVP Polonia (SK) | Audio e video confermati |
| Polonia | TVP Info (SK) | Audio e video confermati |
| Polonia | 4Fun Tv | Audio e video confermati |
| Turchia | TRT Turk | Audio e video confermati |
