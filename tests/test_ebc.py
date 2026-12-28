"""EBC's weekdays, on real dates, and the days that are different."""
import datetime
from zoneinfo import ZoneInfo

import pytest
from ovos_radio_provider_ebc import EBCProvider
from ovos_media_provider_radio.provider import fits

LANGS = ["ca-ES", "da-DK", "de-DE", "en-US", "es-ES", "eu-ES", "fr-FR", "gl-ES", "it-IT", "nb-NO", "nl-NL", "pt-BR", "pt-PT", "sv-SE"]


def at(zone, *when):
    return int(datetime.datetime(*when, tzinfo=ZoneInfo(zone)).timestamp())

SUNDAY = at("America/Sao_Paulo", 2027, 1, 3)


def row(start, minutes, **more):
    return {"startTime": start, "durationMinutes": minutes, "programId": None, "titleOverride": "", "descriptionOverride": "", **more}


def provider(asked, exceptions=()):
    def get(address):
        asked.append(address)
        if address.endswith("@programs-schedule"):
            return [{"token": "antena", "title": "Antena MEC", "description": "Fim de  tarde"}]
        return {"exceptions": list(exceptions), "schedule_data": [row("00:00", 60, titleOverride="Acervo"), row("01:00", 120, programId="antena"), row("03:00", 60)]}
    p = EBCProvider()
    p.get = get
    return p


def test_a_day():
    asked = []
    told = provider(asked).programmes(SUNDAY, SUNDAY + 86400, ["radio-mec-fm", "unknown"])
    assert list(told) == ["radio-mec-fm"] and asked[-1].endswith("broadcaster=radio-mec-fm&week_day=0") and len(asked) == 2
    assert [(r.title, r.start, r.end, r.about) for r in told["radio-mec-fm"]] == [
        ("Acervo", SUNDAY, SUNDAY + 3600, ""), ("Antena MEC", SUNDAY + 3600, SUNDAY + 3 * 3600, "Fim de tarde")]


@pytest.mark.parametrize("date, titles", [("2027-01-03", ["Ano-Novo"]), ("2027-01-10", ["Acervo", "Antena MEC"])])
def test_a_date_with_its_own_list(date, titles):
    p = provider([], [row("10:00", 60, titleOverride="Ano-Novo", date=date)])
    assert [r.title for r in p.programmes(SUNDAY, SUNDAY + 86400, ["radio-mec-fm"])["radio-mec-fm"]] == titles


def test_it_is_off_until_its_terms_are_read():
    assert sorted(EBCProvider.terms) == LANGS and all("ebc.com.br" in t for t in EBCProvider.terms.values())


def test_its_stations_can_be_used():
    stations = EBCProvider().stations("da-DK", "DK")
    assert stations and all(not fits(s) and s.url.startswith("https://") and s.site.startswith("https://") for s in stations)
    assert any(s.main for s in stations) and EBCProvider.browser is False
