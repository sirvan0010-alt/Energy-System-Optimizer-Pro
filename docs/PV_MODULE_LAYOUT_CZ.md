# Rozmístění fotovoltaických panelů podle rozměrů

## Existující výpočet výroby

`eso/pv.py` používá pvlib/PVWatts pro hodinovou výrobu. `eso/pvgis.py` načítá meteorologická data PVGIS a v repozitáři jsou archivované TMY podklady pro Prostějov. Tento modul zůstává jediným výpočetním jádrem výroby.

## Nový geometrický modul

`eso/pv_layout.py` přijímá:
- rozměr panelu (šířka a výška v metrech);
- jmenovitý výkon panelu ve W;
- zdroj a kvalitu produktových údajů;
- šířku a výšku využitelné plochy;
- okrajový odstup a mezeru mezi moduly.

Vyhodnotí obě orientace panelu (portrait a landscape), spočítá počet řádků a sloupců a vybere variantu s nejvyšším instalovaným DC výkonem. Výsledek uvádí počet panelů, kWp, využití plochy a rozměry obsazeného obdélníku.

## Důležité rozlišení

Účinnost modulu se odvozuje z výkonu a plochy při referenční ozářenosti 1000 W/m²:

`eta = Pmax / (A_module * 1000 W/m²)`

Tento přepočet je kontrola konzistence údajů, ne náhrada datasheetu. Samotné rozmístění panelů neurčuje roční výrobu. Ta se musí počítat existujícím modelem pvlib/PVGIS s orientací, sklonem, teplotou, ztrátami a střídačem.

## Omezení první verze

- Více obdélníkových rovin je možné sečíst, ale každá je stále bez překážek a optimalizuje se samostatně.
- Jedna shodná varianta panelu, pravidelná mezera a okrajový odstup.
- Bez více střešních rovin, komínů, vikýřů, světlíků, stínů, požárních koridorů a statiky.
- Bez kontroly stringů, Voc za mrazu, proudů, MPPT a střídače.
- Odstupy jsou vstupy uživatele; aplikace je nesmí vydávat za ověřené normové požadavky.

## Další vývoj

1. Katalog FV panelů s datasheetem, rozměry, Pmax, účinností, gamma Pmax, Voc, Vmp, Isc, Imp, bifacialitou a hmotností.
2. Katalog střídačů a elektrická kontrola stringů.
3. Polygonové střešní plochy, více orientací, překážky a zakázané zóny.
4. Pozemní konstrukce, rozestupy řad a vzájemné stínění.
5. Propojení geometrie s hodinovou simulací výroby, clippingem, vlastní spotřebou a ekonomikou.
6. Oddělené stavy: geometricky se vejde / elektricky kompatibilní / staticky ověřeno / povoleno k realizaci.

Geometrický výsledek je pouze předběžný návrh rozložení, nikoli projekt elektroinstalace nebo statické posouzení.