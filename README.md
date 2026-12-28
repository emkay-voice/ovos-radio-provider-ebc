# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-radio-provider-ebc/main/icon.png' card_color='#880E4F' width='50' height='50' style='vertical-align:bottom'/> EBC radio

Brazil's public radio for
[ovos-media-provider-radio](https://github.com/emkay-voice/ovos-media-provider-radio): **Rádio MEC** (FM and AM) and **Rádio Nacional** (Rio de
Janeiro, São Paulo, Brasília FM and AM, São Luís and Amazônia), with their programmes a week ahead, and recordings of them. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

To ask what is on, install [ovos-skill-radio](https://github.com/emkay-voice/ovos-skill-radio) too: the stations play without it.

This is an alpha. It is not made or approved by EBC.

## Examples

- "O que está passando na Rádio MEC?"
- "What is on Rádio MEC?", "when is Antena MEC on the radio?"
- "Play Rádio Nacional"
- "Play the latest episode of Repórter Nacional", "play Antena MEC from the 15th of December"

## How to use it

Install it, and turn it on in the control panel under *Library → Radio → Providers*.

Rádio MEC FM and Rádio Nacional do Rio are in "what is on the radio"; find and add the others with the search in the panel.
Rádio Nacional do Alto Solimões is left out: it is in another time zone, and its site doesn't say which its times are in.

## You turn it on yourself

[EBC's terms](https://www.ebc.com.br/termos-de-uso-e-condicoes-gerais-do-portal-da-ebc) are for personal use without commercial aims (1b), and
allow reproduction when the source is named (1e). EBC is shown as the sender of each station.

The provider is off until you have read that and turned it on. It

- reads small answers from the stations' own sites, one for each station and weekday, at most once a day,
- asks the station's site for a programme's episodes when you ask for a recording; the music programmes seldom have one,
- keeps the programmes on your device, for your own use,
- passes nothing on, and puts nothing on the net again.

The sound comes straight from the station's own address. Whether all this is right for you is yours to judge. This is not legal advice.

## Without the control panel

This provider is turned on in the radio's settings, `~/.config/mycroft/media_providers/radio.json`,
by its name `ebc` in `accepted`. It has no other settings.

First read [EBC's terms](https://www.ebc.com.br/termos-de-uso-e-condicoes-gerais-do-portal-da-ebc) and [You turn it on
yourself](#you-turn-it-on-yourself) above. Turning it on means you have read and accept them:

```json
{
  "accepted": ["ebc"]
}
```

Make the file if it isn't there. If it is, add your line inside its `{ }` and keep the rest. If there already is
an `accepted`, add the name to its list. Restart OpenVoiceOS afterwards. Take the name out of the list to turn it off again.

## In a browser

The programmes can't be read by other web pages. In Emkay in a browser the stations can be played, and the programmes are borrowed from the
radio skill in the house, when you have an Emkay Home.

## Languages

The programmes are in Portuguese. The terms are explained in Emkay's 14 languages; everything except English and Danish is machine translated.

## Tags

#radio #radioguide #brazil #emkay

## Questions and ideas

Ask or share an idea in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-radio-provider-ebc/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen. That is the provider. The programmes and their names belong to Empresa Brasil de Comunicação (EBC).
