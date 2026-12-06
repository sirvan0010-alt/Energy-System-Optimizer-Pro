# Katalog kandidátních písků — doložená data a mezery

## Zdrojový záznam

První sada katalogu používá dodavatelské údaje EVERS pro křemičitý filtrační písek:
https://www.evers.de/en/products/everzitr-filter-materials/filtration/quartz-sand-and-quartz-gravel/

Dodavatel uvádí tyto typické hodnoty pro produktovou řadu:
- částicová (specifická) hustota přibližně 2 650 kg/m³,
- sypná hustota přibližně 1 400–1 600 kg/m³,
- SiO₂ přibližně 97,0 %,
- Al₂O₃ přibližně 1,1 %,
- Fe₂O₃ přibližně 0,3 %,
- ztráta žíháním přibližně 0,2 %,
- dostupné frakce mimo jiné 0,4–0,8 mm, 1,0–1,6 mm a 2,0–3,15 mm.

Jde o typické údaje dodavatele pro výrobkovou řadu. Nejde o certifikát konkrétní šarže ani o měření při vysoké teplotě. Chemické a hustotní údaje proto katalog eviduje jako SUPPLIER_TYPICAL.

## Kandidátní frakce

| Katalogový klíč | Frakce | Částicová hustota | Sypná hustota | Tepelné křivky |
|---|---:|---:|---:|---|
| evers_quartz_0_4_0_8 | 0,4–0,8 mm | 2 650 kg/m³ | 1 400–1 600 kg/m³ | chybí |
| evers_quartz_1_0_1_6 | 1,0–1,6 mm | 2 650 kg/m³ | 1 400–1 600 kg/m³ | chybí |
| evers_quartz_2_0_3_15 | 2,0–3,15 mm | 2 650 kg/m³ | 1 400–1 600 kg/m³ | chybí |

Dodavatel nepublikuje pro tyto frakce křivky cp(T), intrinsické lambda_particle(T) ani efektivní lambda_effective_bed(T). V katalogu jsou proto tyto položky None. Program nesmí chybějící křivky automaticky nahradit hodnotou z jiné šarže.

## Co katalog zatím neříká

- Neurčuje optimální zrnitost pro konkrétní zásobník.
- Neříká, že jemnější nebo hrubší frakce bude mít vyšší účinnost.
- Neobsahuje skutečnou distribuci velikostí zrn konkrétní dodávky.
- Neobsahuje sypnou hustotu po konkrétním způsobu plnění a hutnění.
- Neobsahuje vlhkost konkrétní šarže ani její chování při vysoušení.
- Neobsahuje vysokoteplotní tepelnou kapacitu a efektivní vodivost lože.

## Význam pro návrhář

Materiál je možné vybrat jako kandidáta pro screening geometrie a tlakové ztráty, ale bez doplnění tepelných křivek není thermal_design_ready. Publikované vysokoteplotní hodnoty jiného křemičitého písku lze použít jen jako referenční scénář s vlastním zdrojem a štítkem; nesmí se přepsat na vlastnost EVERS ani bazénového filtračního písku obecně.

## Integrace do automatického návrháře

Modul eso/sand_material_catalog.py obsahuje tři EVERS frakce s dodavatelskými typickými údaji a dvě starší obecné varianty zachované pouze jako ASSUMED_SCREENING. Staré identifikátory vstupů zůstávají kompatibilní, ale obecné frakce 0,8–2,0 mm a 2–5 mm se nesmějí vydávat za EVERS výrobky.

Automatický návrhář nyní vrací:
- katalogový klíč a odkaz na zdroj,
- použitou sypnou hustotu,
- dolní a horní mez sypné hustoty,
- seznam chybějících tepelných křivek.

Pro EVERS screening se používá střed dodavatelského rozsahu sypné hustoty (1 500 kg/m³). Je to pouze transparentní výchozí hodnota pro orientační výpočet geometrie, nikoli naměřená hustota po naplnění konkrétní nádoby. Tepelná kapacita 0,84 kJ/(kg K) zůstává výslovným screeningovým předpokladem, dokud není k dispozici skutečná křivka cp(T).

## Další potřebná data

Pro vybranou šarži požadovat technický list a certifikát analýzy; následně provést prosévací analýzu, částicovou/sypnou hustotu, vlhkost/TGA, DSC pro cp(T) a měření efektivní vodivosti reprezentativně naplněného lože. Rozsah teplot a nejistota musí pokrýt skutečný provozní interval.
