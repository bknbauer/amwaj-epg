import json, urllib.request, datetime, re, sys
LEAGUES = {
 "egy.1":"Egyptian Premier League","egy.cup":"Egypt Cup","caf.champions":"CAF Champions League","caf.confed":"CAF Confederation Cup","caf.nations":"Africa Cup of Nations",
 "eng.1":"Premier League","uefa.champions":"Champions League","esp.1":"La Liga","ita.1":"Serie A","ger.1":"Bundesliga","fra.1":"Ligue 1","uefa.europa":"Europa League","uefa.europa.conf":"Conference League","ksa.1":"Saudi Pro League","afc.champions":"AFC Champions League","tur.1":"Süper Lig","usa.1":"MLS","eng.fa":"FA Cup","eng.league_cup":"EFL Cup","esp.copa_del_rey":"Copa del Rey","ita.coppa_italia":"Coppa Italia","ger.dfb_pokal":"DFB-Pokal","fra.coupe_de_france":"Coupe de France","eng.2":"Championship","ned.1":"Eredivisie","por.1":"Primeira Liga","fifa.world":"World Cup","fifa.friendly":"International Friendlies","fifa.worldq.caf":"World Cup Qualifying · CAF","fifa.worldq.uefa":"World Cup Qualifying · UEFA","fifa.worldq.conmebol":"World Cup Qualifying · CONMEBOL","uefa.nations":"UEFA Nations League","uefa.euro":"UEFA Euro","conmebol.america":"Copa América","fifa.cwc":"Club World Cup","uefa.super_cup":"UEFA Super Cup","eng.charity":"Community Shield","esp.super_cup":"Supercopa de España","ita.super_cup":"Supercoppa Italiana","ger.super_cup":"DFL-Supercup","fra.super_cup":"Trophée des Champions","tur.cup":"Turkish Cup","ksa.kings.cup":"King's Cup (Saudi)","egy.super_cup":"Egyptian Super Cup","caf.super_cup":"CAF Super Cup","fifa.intercontinental.cup":"FIFA Intercontinental Cup","fifa.arab.cup":"FIFA Arab Cup","caf.nations_qual":"AFCON Qualifying","uefa.euroq":"Euro Qualifying"}
BAD = re.compile(r'\bU[- ]?(1[3-9]|2[0-3])\b|under[- ]?(1[3-9]|2[0-3])|youth|women|womens|ladies|female|primavera|reserves|academy|club friendly', re.I)
def get(url):
    req=urllib.request.Request(url, headers={'User-Agent':'AmwajFootballData/1.0','Accept':'application/json'})
    with urllib.request.urlopen(req, timeout=25) as r: return json.load(r)
def ts(s):
    try: return int(datetime.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()*1000)
    except: return 0
ESPN_ID={'2391':'caf.champions','18000':'caf.confed','3908':'caf.nations','700':'eng.1','775':'uefa.champions','740':'esp.1','730':'ita.1','720':'ger.1','710':'fra.1','776':'uefa.europa','20296':'uefa.europa.conf','21231':'ksa.1','3902':'afc.champions','3946':'tur.1','770':'usa.1','3918':'eng.fa','3920':'eng.league_cup','3951':'esp.copa_del_rey','3956':'ita.coppa_italia','3954':'ger.dfb_pokal','3952':'fra.coupe_de_france','3914':'eng.2','725':'ned.1','715':'por.1','606':'fifa.world','3922':'fifa.friendly','790':'fifa.worldq.caf','786':'fifa.worldq.uefa','787':'fifa.worldq.conmebol','2395':'uefa.nations','781':'uefa.euro','780':'conmebol.america','5501':'fifa.cwc','5462':'uefa.super_cup','5329':'eng.charity','8102':'esp.super_cup','8103':'ita.super_cup','8101':'ger.super_cup','8357':'fra.super_cup','22057':'ksa.kings.cup','782':'fifa.intercontinental.cup','8315':'caf.nations_qual','3947':'uefa.euroq'}
matches={}; notes=[]
now=datetime.datetime.now(datetime.timezone.utc)
for d in range(-3,11):
    day=(now+datetime.timedelta(days=d)).strftime('%Y%m%d')
    try:
        data=get(f'https://site.api.espn.com/apis/site/v2/sports/soccer/all/scoreboard?limit=400&dates={day}')
    except Exception as e:
        notes.append(f'ESPN {day}: {e}'); continue
    n=0
    for ev in data.get('events',[]):
        muid=re.search(r'~l:(\d+)~',ev.get('uid',''))
        lg=ESPN_ID.get(muid.group(1),'') if muid else ''
        if lg not in LEAGUES: continue
        comp=(ev.get('competitions') or [{}])[0]; cs=comp.get('competitors') or []
        if len(cs)<2: continue
        home=next((c for c in cs if c.get('homeAway')=='home'),cs[0]); away=next((c for c in cs if c.get('homeAway')=='away'),cs[1])
        hn=(home.get('team') or {}).get('displayName',''); an=(away.get('team') or {}).get('displayName','')
        if BAD.search(hn+' '+an+' '+LEAGUES[lg]): continue
        st=((ev.get('status') or {}).get('type') or {})
        m={'id':str(ev.get('id','')),'leagueId':lg,'league':LEAGUES[lg],'home':hn,'away':an,
           'homeScore':str(home.get('score','')),'awayScore':str(away.get('score','')),
           'state':st.get('state','pre'),'status':st.get('shortDetail') or st.get('detail',''),'kickoff':ts(ev.get('date','')),
           'venue':(comp.get('venue') or {}).get('fullName',''),
           'homeId':str((home.get('team') or {}).get('id','')),'awayId':str((away.get('team') or {}).get('id','')),
           'homeLogo':(home.get('team') or {}).get('logo',''),'awayLogo':(away.get('team') or {}).get('logo',''),
           'broadcasts':', '.join(b.get('names',[''])[0] if b.get('names') else '' for b in comp.get('broadcasts',[])),
           'source':'espn'}
        matches[(lg,m['id'])]=m; n+=1
    notes.append(f'ESPN {day}: {n}')
# Egypt league + cup: FotMob via Nuvio shared data (ESPN has no Egypt slug; TheSportsDB free key returns only 15 season events)
for lid,lg in [('519','egy.1'),('9941','egy.cup'),('151','tur.cup')]:  # FotMob primary where ESPN has no slug
    try:
        data=get(f'https://raw.githubusercontent.com/zoga2o3-ops/nuvioone-sports-data/data/sportsdb/{lid}.json')
        n=0
        for ev in data.get('events') or []:
            kick=ts(ev.get('start',''))
            if not kick or not (now.timestamp()*1000-6*86400000 <= kick <= now.timestamp()*1000+15*86400000): continue
            hn,an=ev.get('home',''),ev.get('away','')
            if BAD.search(hn+' '+an): continue
            m={'id':'fotmob'+str(ev.get('id','')),'leagueId':lg,'league':LEAGUES[lg],'home':hn,'away':an,
               'homeScore':str(ev.get('hs') or ''),'awayScore':str(ev.get('as') or ''),'state':ev.get('state') or 'pre',
               'status':ev.get('status') or '','kickoff':kick,'venue':'','homeId':str(ev.get('homeId') or ''),'awayId':str(ev.get('awayId') or ''),
               'homeLogo':f"https://images.fotmob.com/image_resources/logo/teamlogo/{ev.get('homeId')}.png" if ev.get('homeId') else '',
               'awayLogo':f"https://images.fotmob.com/image_resources/logo/teamlogo/{ev.get('awayId')}.png" if ev.get('awayId') else '',
               'broadcasts':'','round':str(ev.get('round') or ''),'source':'fotmob'}
            matches[(lg,m['id'])]=m; n+=1
        notes.append(f'FotMob {LEAGUES[lg]}: {n}')
    except Exception as e: notes.append(f'FotMob {LEAGUES[lg]}: {e}')

# Egypt fresh results: Sofascore scheduled-events (FotMob shared file can lag days on results).
# Runs on GitHub; if Sofascore blocks it, the stale-state correction below still applies.
try:
    import urllib.request as _u
    n=0
    for d in range(-3,4):
        day=(now+datetime.timedelta(days=d)).strftime('%Y-%m-%d')
        data=None
        for host in ['api.sofascore.com','api.sofascore.app']:
            try:
                req=_u.Request(f'https://{host}/api/v1/sport/football/scheduled-events/{day}',headers={'User-Agent':'Mozilla/5.0 (Linux; Android 11; TV) AppleWebKit/537.36 Chrome/120 Safari/537.36','Referer':'https://www.sofascore.com/','Origin':'https://www.sofascore.com'})
                with _u.urlopen(req,timeout=20) as r: data=json.load(r)
                break
            except Exception: data=None
        if not data: continue
        for ev in data.get('events') or []:
            tour=ev.get('tournament') or {}; ut=tour.get('uniqueTournament') or {}
            cat=(tour.get('category') or {}).get('name','')
            if not (cat=='Egypt' and 'premier league' in (ut.get('name') or '').lower()): continue
            hn=(ev.get('homeTeam') or {}).get('name',''); an=(ev.get('awayTeam') or {}).get('name','')
            kick=int(ev.get('startTimestamp',0))*1000
            if not hn or not kick: continue
            st=(ev.get('status') or {}).get('type','notstarted')
            state='post' if st=='finished' else ('in' if st=='inprogress' else 'pre')
            hs=(ev.get('homeScore') or {}).get('current'); as_=(ev.get('awayScore') or {}).get('current')
            # override the FotMob copy of the same fixture
            for k in [k for k,v in matches.items() if v['leagueId']=='egy.1' and abs(v['kickoff']-kick)<7200000 and v['home'].lower()[:5]==hn.lower()[:5]]:
                del matches[k]
            m={'id':'sofa'+str(ev.get('id','')),'leagueId':'egy.1','league':LEAGUES['egy.1'],'home':hn,'away':an,
               'homeScore':'' if hs is None else str(hs),'awayScore':'' if as_ is None else str(as_),'state':state,
               'status':(ev.get('status') or {}).get('description',''),'kickoff':kick,'venue':'','homeId':'','awayId':'',
               'homeLogo':'','awayLogo':'','broadcasts':'','source':'sofa'}
            matches[('egy.1',m['id'])]=m; n+=1
    notes.append(f'Sofascore Egypt fresh: {n}')
except Exception as e: notes.append(f'Sofascore Egypt: {e}')

# Egypt scores: TheSportsDB eventsday/past/next (free key caps each call, so combine all three).
try:
    n=0; seen=set()
    urls=[f'https://www.thesportsdb.com/api/v1/json/123/eventsday.php?d={(now+datetime.timedelta(days=d)).strftime("%Y-%m-%d")}&l=4829' for d in range(-3,4)]
    urls+=['https://www.thesportsdb.com/api/v1/json/123/eventspastleague.php?id=4829','https://www.thesportsdb.com/api/v1/json/123/eventsnextleague.php?id=4829']
    for u in urls:
        try: data=get(u)
        except Exception: continue
        for ev in data.get('events') or []:
            if ev.get('idEvent') in seen: continue
            seen.add(ev.get('idEvent'))
            kick=ts((ev.get('strTimestamp') or '').replace(' ','T')+'Z' if ev.get('strTimestamp') else '')
            hn,an=ev.get('strHomeTeam',''),ev.get('strAwayTeam','')
            if not kick or not hn: continue
            hs,as_=ev.get('intHomeScore'),ev.get('intAwayScore')
            state='post' if hs is not None and kick<now.timestamp()*1000-7200000 else ('in' if kick<=now.timestamp()*1000<=kick+7200000 and hs is not None else 'pre')
            for k in [k for k,v in matches.items() if v['leagueId']=='egy.1' and abs(v['kickoff']-kick)<7200000 and v['home'].lower()[:5]==hn.lower()[:5]]:
                del matches[k]
            m={'id':'tsdb'+str(ev.get('idEvent','')),'leagueId':'egy.1','league':LEAGUES['egy.1'],'home':hn,'away':an,
               'homeScore':'' if hs is None else str(hs),'awayScore':'' if as_ is None else str(as_),'state':state,
               'status':ev.get('strStatus') or '','kickoff':kick,'venue':ev.get('strVenue') or '','homeId':'','awayId':'',
               'homeLogo':ev.get('strHomeTeamBadge') or '','awayLogo':ev.get('strAwayTeamBadge') or '','broadcasts':'','source':'tsdb'}
            matches[('egy.1',m['id'])]=m; n+=1
    notes.append(f'TheSportsDB Egypt scores: {n}')
except Exception as e: notes.append(f'TheSportsDB Egypt scores: {e}')
# Stale-state correction: a match still marked upcoming hours after kickoff is finished.
for m in matches.values():
    if m['state']=='pre' and m['kickoff'] < now.timestamp()*1000-3*3600000:
        m['state']='post'; m['status']='FT'
notes.append('Source per league: ESPN all-competitions (mapped by league id) for every league it serves; FotMob for Egypt league/cup + Turkish Cup (no ESPN slug); no complete free source yet for Egypt Super Cup / CAF Super Cup / Arab Cup')
out=sorted(matches.values(),key=lambda x:x['kickoff'])
doc={'v':1,'generatedAt':int(now.timestamp()*1000),'count':len(out),'notes':notes,'matches':out}
json.dump(doc,open(sys.argv[1] if len(sys.argv)>1 else 'football.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out)); print('\n'.join(notes))
from collections import Counter; print(Counter(m['leagueId'] for m in out).most_common(15))
