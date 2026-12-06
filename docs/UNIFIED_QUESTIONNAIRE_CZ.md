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


## Napojení na společný projektový model

Modul `eso/questionnaire_adapter.py` převádí ověřené odpovědi do `ProjectConfig` a současně vytváří verzovaný `ProjectEnvelope`. Obálka zachovává:
- všechny původní odpovědi, včetně údajů, které zatím nemají odpovídající pole ve výpočetním jádru;
- původ každého vstupu (`illustrative_default`, `user_input_unconfirmed`, `user_confirmed`);
- záměr technologie (`auto`, `enabled`, `disabled`) a zvlášť seznam upřednostněných a již instalovaných technologií;
- verzi schématu a exportovatelnou podobu JSON.

Starší `ProjectConfig` rozlišuje pouze automatické posouzení, povolení a vyloučení. Proto se stav „již instalováno“ a priorita ukládají vedle konfigurace a neztrácejí se při převodu. Rozpočet v Kč se zatím nepřevádí do staršího pole v EUR bez explicitního kurzu.

Průvodce nyní umí vytvořit projektový model, uložit jej do aktuální relace a exportovat kompletní JSON. Uživatel musí výslovně potvrdit, že předvyplněné hodnoty odpovídají objektu; jinak zůstávají označené jako ilustrativní nebo neověřené. Aktuální screening se spouští pouze po potvrzení a nadále je jasně označen jako zjednodušená roční bilance.

### Omezení persistence

Uložení do relace Streamlit není trvalé mezi různými relacemi ani zařízeními. JSON export je přenosný projektový soubor. Trvalé ukládání a opětovné načítání projektů do databáze/souborového úložiště je samostatná další etapa.


### Písková baterie napojená na společný dotazník

Společný průvodce nyní obsahuje i jednoduché vstupy pro automatický návrh pískové baterie: účel, zdroj a dostupný nabíjecí výkon, požadovanou autonomii, preferenci návrhu, materiálovou předvolbu a způsob předávání tepla. Funkce `build_sand_battery_design_input` převádí tyto odpovědi do existujícího návrháře `design_sand_battery`.

Návrhář vrací tři varianty:
- **Ekonomická** — menší kapacita a nižší autonomie.
- **Kompromisní** — autonomie zadaná uživatelem.
- **Energeticky výhodná** — větší kapacita; při zjednodušené geometrii vychází nižší relativní ztráta na jednotku kapacity.

Poslední označení neznamená vyšší účinnost přeměny ani potvrzenou ekonomickou výhodnost. Výpočty stále používají screeningové předpoklady (např. cp, sypnou hustotu, využitelný podíl a U izolace), které musí být nahrazeny daty konkrétního materiálu a konstrukce.


## Stav připravenosti modelů

`eso/technology_readiness.py` je strojově čitelný registr toho, co je skutečně implementováno a co je připojeno do projektového screeningu. Rozlišuje:
- model dostupný a připojený do ročního screeningu;
- samostatný model, který ještě není propojen do celého projektu;
- předběžný model s otevřenou fyzikální validací;
- částečný model;
- chybějící model;
- pouze koncepční evidenci bez řídicí implementace.

Průvodce zobrazuje tento registr přímo v aplikaci. Nezaměňuje existenci samostatného modulu za plnou integraci ani negeneruje výsledek pro chybějící model. Registr musí být aktualizován spolu s každou významnou integrací.

## Import a přenos projektu

Projekt lze exportovat do JSON a znovu načíst. Při načtení se kontroluje verze schématu a úplnost/typy vstupů; uživatel musí znovu potvrdit, že hodnoty odpovídají aktuálnímu objektu. Importovaný soubor není automaticky považován za nově změřená data.


Původ a jistota vstupů nejsou pouze skrytá metadata JSON: průvodce je zobrazuje v rozbalitelné tabulce pro každé jednotlivé pole. Při výslovném potvrzení uživatelem se hodnota označí jako uživatelem potvrzená, nikoli automaticky jako laboratorně měřená. Zvolený zdroj spotřeby (faktura/měření, výpočet nebo uživatelský odhad) zůstává samostatně zaznamenán.
