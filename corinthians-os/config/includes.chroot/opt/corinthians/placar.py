"""Busca de placar (API pública não oficial da ESPN) sem dependências externas."""
import json, urllib.request
from datetime import datetime, timedelta, timezone

TEAM_ID = "874"
LIGAS = {
    "bra.1": "Brasileirão",
    "bra.camp.paulista": "Paulistão",
    "bra.copa_do_brazil": "Copa do Brasil",
    "bra.supercopa_do_brazil": "Supercopa",
    "conmebol.libertadores": "Libertadores",
    "conmebol.sudamericana": "Sul-Americana",
}
BASE = "https://site.api.espn.com/apis/site/v2/sports/soccer/{}/scoreboard?dates={}-{}&limit=500"
BRT = timezone(timedelta(hours=-3))

def baixar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "CorinthiansOS/1.0"})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.load(r)

def extrair(dados, liga):
    jogos = []
    for ev in dados.get("events", []):
        try:
            comp = ev["competitions"][0]
            times = {c["homeAway"]: c for c in comp["competitors"]}
            casa, fora = times["home"], times["away"]
            if TEAM_ID not in (str(casa["team"]["id"]), str(fora["team"]["id"])):
                continue
            st = comp.get("status") or ev["status"]
            jogos.append({
                "id": ev["id"], "liga": liga,
                "data": datetime.fromisoformat(ev["date"].replace("Z", "+00:00")).astimezone(BRT),
                "casa": casa["team"]["displayName"], "fora": fora["team"]["displayName"],
                "gc": casa.get("score", "0"), "gf": fora.get("score", "0"),
                "estado": st["type"]["state"], "detalhe": st["type"].get("shortDetail", ""),
                "gols_timao": int((casa if str(casa["team"]["id"]) == TEAM_ID else fora).get("score") or 0),
            })
        except (KeyError, IndexError, ValueError, TypeError):
            continue
    return jogos

def buscar(agora=None, baixar=baixar):
    """Retorna (jogos, erros)."""
    agora = agora or datetime.now(BRT)
    ini = (agora - timedelta(days=20)).strftime("%Y%m%d")
    fim = (agora + timedelta(days=45)).strftime("%Y%m%d")
    jogos, erros = [], []
    for slug, nome in LIGAS.items():
        try:
            jogos += extrair(baixar(BASE.format(slug, ini, fim)), nome)
        except Exception as e:
            erros.append(f"{nome}: {e}")
    return sorted(jogos, key=lambda j: j["data"]), erros

def destaque(jogos):
    """Jogo ao vivo; senão o próximo; senão o último."""
    for estado in ("in", "pre"):
        for j in jogos:
            if j["estado"] == estado:
                return j
    fim = [j for j in jogos if j["estado"] == "post"]
    return fim[-1] if fim else None

def linha(j):
    meio = "x" if j["estado"] == "pre" else f'{j["gc"]} x {j["gf"]}'
    quando = {"in": "AO VIVO " + j["detalhe"], "post": "Encerrado"}.get(j["estado"], "")
    return f'{j["data"]:%d/%m %H:%M}  {j["casa"]} {meio} {j["fora"]}  [{j["liga"]}] {quando}'.strip()
