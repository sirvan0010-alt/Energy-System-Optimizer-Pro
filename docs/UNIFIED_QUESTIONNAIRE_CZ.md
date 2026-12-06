# Jednotný automatický návrhář všech technologií ESO

## Závazné pravidlo UX
Stejný princip jednoduchého dotazníku se používá napříč celým Energy System Optimizer Pro. Uživatel popíše nemovitost, spotřeby, cíle a omezení. U každé technologie zvolí, zda ji má program automaticky posoudit, upřednostnit, povinně zahrnout, modelovat jako již instalovanou, nebo vyloučit.

Program podle kontextu zobrazí relevantní otázky. Pokročilé fyzikální parametry jsou skryté a nejsou podmínkou běžného návrhu. Kde lze hodnotu odvodit z lokálních dat, faktur, technického listu nebo zadaných údajů, dopočítá ji program. Kde ji nelze bezpečně odvodit, označí ji jako chybějící a nabídne odhad pouze s uvedenou nejistotou.

## Technologie a jejich vlastní vstupy

| Oblast | Základní otázky | Automaticky dopočítávané parametry |
|---|---|---|
| Nemovitost | typ objektu, poloha, prostor, režim sítě | klimatické podmínky po potvrzení polohy |
| Spotřeba | elektřina, vytápění, TUV, chlazení | profily, špičky a sezónnost s uvedenou nejistotou |
| FVE | plocha, orientace, stínění, existující FVE | kWp, moduly, stringy, střídač, výroba |
| Vítr | lokalita, výška, překážky | výkonová křivka, výroba a provozní limity podle dat |
| Mikrovodní zdroj | měřený průtok, spád, provozní hodiny, povolení | dostupný výkon a roční výroba podle ověřeného hydrologického profilu |
| Tepelné čerpadlo | otopná soustava, tepelná ztráta | výkon, COP mapa, bivalentní bod, průtoky |
| Kotel / zdroj tepla | dostupné palivo, stávající zdroj | výkon, účinnost, spotřeba paliva a provozní režim |
| Elektrická baterie | záloha, spotřeba, režim | kWh, kW, měnič, SOC, cykly a degradace |
| Vodní akumulace | účel, autonomie, teplotní úrovně | objem, výkon výměníku, ztráty a průtoky |
| Písková baterie | účel, tepelná potřeba, zdroj, autonomie | materiál, hmotnost, objem, geometrie, topení, proudění a výměník |
| PCM | účel, teplotní úroveň, autonomie | materiál z katalogu, hmotnost a entalpie |
| Elektromobil | nájezd, parkování, nabíječka | harmonogram nabíjení; V2H/V2G jen po ověření kompatibility |
| Tarif a síť | přípojka, příkon, tarif | optimální čas nákupu a řízení špiček |
| Automatizace | platforma a lokální/cloud preference | PLC/EMS architektura, I/O seznam a komunikační rozhraní |
| Ostrovní provoz | kritické spotřebiče, autonomie, plocha a paliva | chronologické dimenzování a sezónní rezervy |

## Datový a výpočtový kontrakt
- Každá položka má stabilní ID, český popisek, datový typ, jednotku, výchozí hodnotu a vysvětlení. Předvyplněné hodnoty v prototypu jsou pouze ilustrativní a nesmějí být považovány za údaje konkrétní nemovitosti.
- Každý vstup nese původ: měření, uživatel, technický list, oficiální dataset, literatura nebo modelový odhad.
- Každá odvozená hodnota uvádí výpočet, zdrojové vstupy a nejistotu.
- Chybějící kritický vstup nesmí být nahrazen tichým defaultem.
- Výstup rozlišuje kW_e, kW_th, kWh_e, kWh_th a palivovou energii.
- Technologie se nepovažuje za instalovanou jen proto, že je vybrána v dotazníku.
- Každá technologie vrací stav: vypočteno, předběžný odhad, chybí data, mimo rozsah nebo neproveditelné.
- Automatický návrh vrací více variant, nikoli falešně přesný jediný výsledek.

## Aktuální implementace této etapy
eso/questionnaire.py obsahuje české sekce pro nemovitost, spotřebu, síť/tarif, FVE, vítr, tepelné čerpadlo, další zdroje tepla, akumulaci, elektromobil, automatizaci a cíle. app/pages/3_Projektovy_pruvodce.py vykresluje tyto sekce jako jednotný průvodce. Testy kontrolují úplnost a konzistenci schématu.

Tato etapa zavádí společný uživatelský vstupní systém; sama o sobě netvrdí, že všechny fyzikální modely jsou již hotové. Průvodce bude postupně napojen na ověřené dimenzovací a simulační moduly. U dosud nepodporované technologie zobrazí stav a požadovaná data, nikoli vymyšlený výsledek.
