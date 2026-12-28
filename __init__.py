# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Rádio MEC and Rádio Nacional for ovos-media-provider-radio: the stations of Empresa Brasil de Comunicação, with their programmes, a
week ahead, and recordings of them.

The programmes come from the stations' own sites, a small answer for each station and weekday. EBC's terms are for personal use
and allow reproduction when the source is named. Off until the user has read them (`terms`).
"""
import datetime
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zoneinfo import ZoneInfo

from ovos_broadcast_guide import sure
from ovos_media_provider_radio.provider import Programme, RadioProvider, Station, fetch

SITE = "https://{site}.ebc.com.br"
PLAN = SITE + "/++api++/@schedule?broadcaster={station}&week_day={weekday}"
NAMES = SITE + "/++api++/@programs-schedule"
#: a programme's episodes by when they were put there
EPISODES = SITE + "/++api++/programas/{programme}/@search?portal_type=Conteudo&fullobjects=1&sort_on=effective&b_size=10"
ZONE = ZoneInfo("America/Sao_Paulo")
#: says who is asking
AGENT = {"User-Agent": "ovos-radio-provider-ebc (+https://github.com/emkay-voice/ovos-radio-provider-ebc)", "Accept": "application/json"}
#: EBC's own name for it: (name, its site, the stream as on that site, what else it is called, among the first).
#: Rádio Nacional do Alto Solimões is left out: it is in another time zone, and the site doesn't say which its times are in.
STATIONS = {
    "radio-mec-fm": ("Rádio MEC FM", "radiomec", "radiomecfm-stream.ebc.com.br/ebc/radiomecfm/playlist.m3u8", ["rádio mec", "radio mec", "mec fm"], True),
    "radio-mec-am": ("Rádio MEC AM", "radiomec", "radiomec-stream.ebc.com.br/ebc/radiomec/playlist.m3u8", ["mec am"], False),
    "radio-nacional-do-rio-de-janeiro": (
        "Rádio Nacional do Rio de Janeiro", "radionacional", "radionacionalrio-stream.ebc.com.br/ebc/radionacionalriodejaneiro/playlist.m3u8",
        ["rádio nacional", "radio nacional", "rádio nacional do rio", "nacional do rio"], True),
    "radio-nacional-de-sao-paulo": (
        "Rádio Nacional de São Paulo", "radionacional", "radionacionalfmsp-stream.ebc.com.br/ebc/radionacionalfmsp/playlist.m3u8",
        ["nacional de são paulo"], False),
    "radio-nacional-fm-de-brasilia": (
        "Rádio Nacional FM de Brasília", "radionacional", "radionacionalfm-stream.ebc.com.br/ebc/radionacionalfm/playlist.m3u8",
        ["nacional fm", "nacional fm de brasília"], False),
    "radio-nacional-am-de-brasilia": (
        "Rádio Nacional AM de Brasília", "radionacional", "radionacionalbrasilia-stream.ebc.com.br/index.m3u8",
        ["nacional am", "nacional de brasília"], False),
    "radio-nacional-de-sao-luis": (
        "Rádio Nacional de São Luís", "radionacional", "radionacionalfmsl-stream.ebc.com.br/index.m3u8", ["nacional de são luís"], False),
    "radio-nacional-da-amazonia": (
        "Rádio Nacional da Amazônia", "radionacional", "radionacionalamazonia-stream.ebc.com.br/ebc/radionacionalamazonia/playlist.m3u8",
        ["nacional da amazônia"], False)}


def days(start, end):
    """The station's own days that touch the time from `start` to `end`."""
    day, last = (datetime.datetime.fromtimestamp(t, ZONE).date() for t in (start, end - 1))
    return [day + datetime.timedelta(days=i) for i in range((last - day).days + 1)]


def read_day(plan, names, day):
    """[Programme] of one day. A date can have its own list ("exceptions"), used instead of the weekday's, as on the site."""
    rows = [r for r in plan.get("exceptions") or [] if r.get("date") == str(day)] or plan.get("schedule_data") or []
    out = []
    for r in rows:
        known = names.get(r.get("programId")) or {}
        title = (r.get("titleOverride") or r.get("programTitle") or known.get("title") or "").strip()
        if title and r.get("startTime"):
            at = int(datetime.datetime.combine(day, datetime.time.fromisoformat(r["startTime"]), ZONE).timestamp())
            about = " ".join((r.get("descriptionOverride") or known.get("description") or "").split())
            out.append(Programme(at, title, at + 60 * r["durationMinutes"] if r.get("durationMinutes") else None, about))
    return sorted(out, key=lambda p: p.start)


def read_episodes(items):
    """The recordings among a programme's episodes. Not every one has its sound there."""
    out = []
    for i in items:
        url = (i.get("audio") or {}).get("download") or ""
        stamp = i.get("date_airing") or i.get("effective")
        if url.startswith("https://") and stamp and i.get("title"):
            sent = datetime.datetime.fromisoformat(stamp)
            if sent.time() != datetime.time():        # midnight in UTC is a date without a time
                sent = sent.astimezone(ZONE)
            out.append(Programme(int(sent.timestamp()), i["title"].strip(), url=url, day=sent.date()))
    return out


class EBCProvider(RadioProvider):
    name, title = "ebc", "EBC"
    why = "EBC's terms are for personal use, and allow reproduction when the source is named."
    terms = json.loads((Path(__file__).parent / "terms.json").read_text(encoding="utf-8"))
    days, steady = 1, True        # a plain week, with a few exceptions
    browser = False
    get = staticmethod(lambda address: json.loads(fetch(address, **AGENT) or b"{}"))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._seen = {}

    def _once(self, key, make):
        """What a page says, read once an hour at most: the week is asked for day by day."""
        made, said = self._seen.get(key, (0, None))
        if time.time() - made > 3600:
            said = make()
            self._seen[key] = (time.time(), said)
        return said

    def _names(self, site):
        return self._once(site, lambda: {p["token"]: p for p in self.get(NAMES.format(site=site)) if p.get("token")})

    def _station(self, station, asked):
        out, site = [], STATIONS[station][1]
        for day in asked:
            weekday = day.isoweekday() % 7        # Sunday is 0
            plan = self._once((station, weekday), lambda w=weekday: self.get(PLAN.format(site=site, station=station, weekday=w)))
            out += read_day(plan, self._names(site), day)
        return out

    def recordings(self, words, lang, day=None):
        named = [(sure(words, p["title"]), site, token) for site in dict.fromkeys(s[1] for s in STATIONS.values()) for token, p in self._names(site).items()
                 if p.get("title")]
        alike, site, programme = max(named, default=(0, "", ""))
        if alike < 0.7:
            return []
        address = EPISODES.format(site=site, programme=programme)
        wanted = [address + "&sort_order=descending"]
        if day:                                  # those up to the day, and those from it: the nearest is among them
            after = day + datetime.timedelta(days=2)        # an episode can be put there a little later
            wanted = [f"{wanted[0]}&effective.query={after}&effective.range=max", f"{address}&sort_order=ascending&effective.query={day}&effective.range=min"]
        found = {p.url: p for w in wanted for p in read_episodes(self.get(w).get("items") or [])}
        return sorted(found.values(), key=lambda p: -p.start)

    def stations(self, lang, country):
        return [Station(id_, name, "Empresa Brasil de Comunicação (EBC)", "https://" + stream, says, SITE.format(site=site), main)
                for id_, (name, site, stream, says, main) in STATIONS.items()]

    def programmes(self, start, end, stations):
        stations, asked = [s for s in stations if s in STATIONS], days(start, end)
        for site in {STATIONS[s][1] for s in stations}:
            self._names(site)
        with ThreadPoolExecutor(4) as pool:        # one answer for each station and day: one at a time is slow
            return dict(zip(stations, pool.map(lambda s: self._station(s, asked), stations)))
