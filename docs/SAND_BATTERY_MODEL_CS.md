# Model pískové tepelné baterie – česká technická dokumentace

Tento dokument je českým studijním průvodcem k výpočtovému modelu v souboru
`eso/sand_battery.py`. Zdrojový kód, názvy tříd, funkcí a proměnných zůstávají
v angličtině; zde vysvětlujeme jejich význam a fyzikální předpoklady.

## 1. Co model počítá

Model představuje válcovou nádobu naplněnou zrnitým materiálem (pískem).
Lože je rozděleno na několik výpočtových uzlů po výšce. V každém uzlu se
sleduje teplota pevného materiálu.

Vzduch proudí ložem v jednom zvoleném směru. V rámci jednoho časového kroku
se jeho průchod aproximuje jako kvazistacionární proudění pístového typu;
teplota písku se naopak mění v čase. Jde o zjednodušený model odvozený od
Schumannova přístupu, nikoliv o plnohodnotný CFD výpočet.

Model je určen pro technické porovnávání variant a předběžný návrh. Není
certifikovaným návrhem tlakové nádoby, topného zařízení ani bezpečnostního
systému.

## 2. Materiál a zrnitost

Přednastavené varianty představují:
- filtrační křemičitý písek 0,4–0,8 mm, reprezentativní průměr 0,6 mm;
- hrubší křemičitý písek 0,8–2,0 mm, reprezentativní průměr 1,4 mm;
- křemičitý štěrk 2–5 mm, reprezentativní průměr 3,5 mm.

Reprezentativní průměr nenahrazuje skutečnou křivku zrnitosti. Skutečné
vlastnosti závisí na dodavateli, šarži, tvaru zrn, obsahu nečistot a způsobu
uložení. Hustota zrna 2 650 kg/m³ a měrná tepelná kapacita
0,84 kJ/(kg·K) jsou v současném výpočtovém modelu pouze orientační
předpoklady, nikoliv certifikované hodnoty konkrétního písku.

## 3. Geometrie a hustoty

Model odvozuje objem lože z hmotnosti písku, hustoty zrna a pórovitosti:
- hustota zrna popisuje samotnou pevnou částici;
- pórovitost je podíl objemu lože vyplněný vzduchem;
- objemová hustota lože zahrnuje i mezery mezi zrny.

Tyto veličiny se nesmějí zaměňovat ani započítat dvakrát. Z průřezu a výšky
se následně odvodí ekvivalentní průměr válcové nádoby.

## 4. Přenos tepla a proudění

Automatický odhad přestupu tepla používá korelaci typu Wakao:
`Nu = 2 + 1.1 Re^{0.6} Pr^{1/3}`.

Korelace je v této implementaci omezena na částicové Reynoldsovo číslo
15 až 8 500. Reynoldsovo číslo se počítá z povrchové rychlosti vzduchu.
Pokud je provoz mimo tento rozsah, příslušný časový interval se označí
`OUT_OF_MODEL_RANGE`; přenos tepla mezi vzduchem a pískem se pro tento
interval nevyhodnotí. Nesmí se to vykládat jako nulový fyzikální přenos tepla.

Tlaková ztráta lože se odhaduje Ergunovou rovnicí. Korekce tvaru částic
(sphericity) ovlivňuje viskózní i setrvačný člen. Výpočet ventilátoru zahrnuje
pouze samotné lože; nezahrnuje potrubí, filtry, kolena, výměník ani ohřívač.

Vnitřní podkroky omezují příliš velkou výměnu energie v jednom numerickém
kroku. Jde o numerické opatření, nikoliv o důkaz fyzikální přesnosti modelu.

## 5. Nabíjení a vybíjení

Při nabíjení předává horký vzduch teplo písku. Při vybíjení písek ohřívá
proudící vzduch. Směr proudění lze obrátit. Výpočet sleduje teplotu každého
uzlu, výstupní teplotu vzduchu, přenesené teplo, ztráty stěnou, tlakovou ztrátu
a elektrický příkon ventilátoru.

Záporné znaménko tepelného toku znamená, že písek předává teplo vzduchu.
Příkon ventilátoru je pomocná elektrická spotřeba a není automaticky odečten
od tepelné kapacity písku.

## 6. Co zatím model neumí

Současná verze předpokládá konstantní vlastnosti materiálu a vzduchu,
rovnoměrné uložení a pórovitost, stejné vlastnosti uzlů a žádný radiální
teplotní gradient. Neřeší zejména:
- závislost měrné tepelné kapacity a vodivosti na teplotě;
- vedení tepla v axiálním a radiálním směru;
- sálání mezi zrny;
- teplotní gradient uvnitř jednotlivých zrn;
- kanálkování vzduchu, sedání, vlhkost, prach a rozpad zrn;
- mechanické namáhání nádoby, dilataci, těsnění a bezpečnostní prvky.

Křemen prochází přeměnou alfa–beta přibližně při 573 °C. Přiblížení k této
oblasti vyžaduje zvláštní materiálové posouzení a cyklické zkoušky. Výzkumné
přepsání softwarového limitu není bezpečnostní schválení.

## 7. Jak číst výsledky a limity

Malá energetická bilanční odchylka znamená, že se v rámci stejného
numerického výpočtu uzavírá účetní bilance energie. Sama o sobě nepotvrzuje,
že vypočtený teplotní profil odpovídá skutečné baterii.

Počet axiálních uzlů není automaticky zárukou konvergence. Je nutné porovnat
výstupní teplotu vzduchu, tvar a polohu teplotní fronty i uloženou energii při
postupném zjemňování sítě. Referenční výpočet s 500 uzly je pouze numerické
srovnání, nikoliv analytické řešení ani experimentální pravda.

## 8. Související dokumenty

- [Český přehled dat o tepelných vlastnostech písku](SAND_BATTERY_PROPERTY_DATA_REVIEW_CS.md)
- [Výsledky prostorové konvergence](SAND_BATTERY_GRID_CONVERGENCE_CS.md)
- [Český záznam ověřování a validační plán](SAND_BATTERY_VALIDATION_CS.md)
- [Původní technický popis modelu v angličtině](SAND_BATTERY_MODEL.md)
- [Český popis architektur ohřevu a katalogu topných prvků](SAND_BATTERY_HEATING_ARCHITECTURES_CS.md)
- [Původní popis architektur v angličtině](SAND_BATTERY_HEATING_ARCHITECTURES.md)
