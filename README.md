# Amwaj EPG

EPG (XMLTV) guides for the [Amwaj IPTV app](https://github.com/m3bdelaziz-netizen/iptv-rerun), built with the [iptv-org/epg](https://github.com/iptv-org/epg) grabbers and rebuilt automatically every 12 hours. Each guide covers up to 5 days of programmes.

## Add to Amwaj

In Amwaj: **Settings → Guide & Ratings → EPG URL (XMLTV) → Add EPG URL**, and paste one or more of these links. Base: `https://raw.githubusercontent.com/bknbauer/amwaj-epg/main/`

| Guide | Language | Channels | File | Source |
|---|---|---|---|---|
| Rotana + ON Sports + MBC/sports extras | English (Rotana Cinema KSA/Egypt and Rotana Classic in Arabic) | 74 | `rotana-sports.xml` | epgshare01 (AE1) |
| Wider Arabic TV list | English; Egyptian channels in Arabic | 343 | `arabic-tv.xml` | epgshare01 (AE1) |
| OSN | English | 80 (65 with data) | `osn.com.xml` | osn.com |
| MBC | English | 71 | `shahid.mbc.net.xml` | shahid.mbc.net |
| MBC | Arabic | 71 | `shahid.mbc.net-ar.xml` | shahid.mbc.net (language=ar, same channel ids as the English guide) |
| Egyptian channels + Arabic movie channels | Arabic | 29 (11 with data) | `elcinema-egypt-ar.xml` | elcinema.com |
| Other elcinema channels | English | 65 (35 with data) | `elcinema-other-en.xml` | elcinema.com |
| beIN Entertainment | English | 71 | `bein.com.xml` | bein.com |

`arabic-tv.xml` is large (about 13 MB). Add it only if you want the full list; `rotana-sports.xml` is about 3 MB.

## What is covered

- **Rotana:** Khalijia, Cinema KSA, Cinema Egypt, Classic, Drama, Comedy, Music, Clip (plus Mazzika, LBC, Al Resala) from epgshare01. rotana.net still blocks the scraper (HTTP 403), so it is no longer used.
- **ON Sports:** On Time Sports HD and On Time Sport 2 HD, plus ON Drama and ON E.
- **beIN Sports** is intentionally not here. Use <https://al7omed.github.io/bein-epg/guide.xml>.
- **ART:** not covered. The artonline.tv guide endpoint returns empty lists, and no other source has ART channels.
- **Fixed channel files** (`channels/`): the stock iptv-org lists leave `xmltv_id` empty for some channels (20 in OSN, 12 in MBC, 1 in elcinema, several in beIN), and the grabber skips those. These copies give every channel an id.
- **Language:** everything is English except Egyptian channels and Arabic movie channels, which are Arabic. Where a source only has Arabic titles for a non-Egyptian channel, it stays Arabic (about 20 small news and local channels in `arabic-tv.xml`, and some in `elcinema-other-en.xml`).
- Amwaj matches programmes by channel tvg-id first, then by channel name, so guides work even when ids differ.
- OSN throttles parallel requests, so it runs with 2 connections. epgshare01 runs with 1 connection to keep memory low.
