# Etapa: Fyzikální model pískové baterie – entalpický výpočet

**Stav implementace:** první funkční verze v samostatné vývojové větvi. Výsledky jsou screeningové a zatím nejsou experimentálně validovaným návrhem.

## Cíl

Doplnit teplotně závislou tepelnou kapacitu konkrétního materiálu do každého axiálního uzlu pískového lože. Zachovat původní konstantní cp jako referenční režim. U každé datové křivky rozlišovat naměřené, odečtené/aproximované a předpokládané údaje.

## Šest požadovaných kroků a stav

| # | Požadavek | Stav |
|---|---|---|
| 1 | Získat a zkontrolovat numerická data cp(T) pro křemičitý materiál | NIST numerická data pro referenční α-křemen získána; NREL uvádí také DSC měření komerčního silica sand, ale jeho surová numerická tabulka není v reportu publikována. |
| 2 | Označit měřené, přibližně odečtené a předpokládané hodnoty | Datový původ NIST je zachován; Shomate extrapolace mimo tabulku je oddělena. Reprezentativnost pro konkrétní písek je výslovně předpoklad. |
| 3 | Zapojit entalpický výpočet do každého uzlu | Implementováno pro režim quartz_nist; energie uzlu se převádí na teplotu inverzí entalpie. |
| 4 | Přepočítat nabíjení, vybíjení, ztráty stěnou a bilanci | Implementováno; nabíjení/vybíjení používá entalpickou změnu, stěna implicitní stabilní krok. |
| 5 | Zachovat konstantní cp | Zachováno jako výchozí režim constant, stávající výpočtová větev zůstává k dispozici. |
| 6 | Nezávislé výpočty a regresní testy | Přidány testy dat, integrace, inverze, přechodové špičky, energetické bilance a zachování legacy režimu. Čeká na výsledek CI a další nezávislou kontrolu. |

## Zdroje a jejich správná interpretace

### NIST – numerická referenční data

NIST Structural Ceramics Database, SRD 30, záznam Z00778. Citovaný zdroj: B. S. Hemingway, „Quartz: Heat Capacities from 340 to 1000 K and Revised Values for the Thermodynamic Properties“, *American Mineralogist*, 72 (1987), 273–279.

- Materiál: α-křemen, NBS Standard Reference Material 1654.
- Metoda: kalorimetrie / DSC.
- Vzorek v popisu: prášek 100 až 400 mesh.
- Tabulka obsahuje numerické cp v J/(kg K) a teplotu v K, včetně prudké špičky v okolí α–β přechodu.
- NIST tabulka je měření referenčního křemene, nikoli certifikace konkrétního bazénového filtračního písku.

Odkaz: https://srdata.nist.gov/CeramicDataPortal/Scd/Z00778

### NREL – měření konkrétního silica sand

NREL/TP-5700-84728 (2023), strana s Figure 4, uvádí DSC měření silica sand typu 460 od Covia přístrojem Netzsch STA 449 F3 Jupiter a materiálové složení s SiO2 99,65 %. Report publikuje křivku cp(T), nikoli úplnou surovou numerickou tabulku křivky. Proto ji nyní nepředstíráme jako přesný CSV dataset.

Odkaz: https://www.nrel.gov/docs/fy23osti/84728.pdf

### NIST-JANAF Shomate

Mimo rozsah tabulkových měření je v modelu použita hladká Shomate referenční korelace pro křemen. Tyto hodnoty jsou označeny jako odhad/reference, nikoli jako měření konkrétního písku.

Odkaz: https://webbook.nist.gov/cgi/cbook.cgi?ID=C14808607&Mask=2&Table=on&Type=JANAFS

## Implementace

- `eso/enthalpy.py`: zdrojová tabulka, metadata, interpolace cp(T), numerická integrace entalpie a inverze H(T).
- `eso/sand_battery.py`: `specific_heat_model="constant"` nebo `"quartz_nist"`; entalpický výpočet pro každý uzel.
- `tests/test_enthalpy.py`: testy referenčních dat, přechodové špičky, monotonicity, integrace a inverze.
- `tests/test_sand_battery.py`: energetická bilance při nabíjení/vybíjení a ztrátách stěnou, regresní zachování konstantního režimu.
- `app/pages/3_Quartz_Enthalpy_Model.py`: samostatná interaktivní laboratoř.

## Numerická metodika

Pro proměnné cp se používá měrná entalpie:

`h(T)-h(T_ref) = integral(cp(T), T_ref..T)`

Energie uzlu je `m_node × Δh`. Po přijetí tepla se teplota získá numerickou inverzí entalpie metodou bisekce. Ztráta stěnou v proměnném režimu se řeší implicitním krokem, aby se předešlo nestabilitě při velkém časovém kroku. Konstantní režim ponechává původní výpočet a přesné exponenciální ochlazování.

## Omezení a další práce

1. Získat surovou DSC křivku pro přesný produkt písku nebo provést vlastní měření; NREL graf lze digitalizovat pouze jako přibližně odečtenou křivku a musí mít odpovídající štítek.
2. Ověřit, zda konkrétní bazénový filtrační písek má dostatečný obsah SiO2 a jaké obsahuje příměsi.
3. Prověřit vliv zrnitosti, vlhkosti a cyklování na cp(T), vodivost a degradaci.
4. Porovnat výstup s nezávislým entalpickým výpočtem a publikovaným DSC/NREL grafem.
5. Ověřit časovou a prostorovou konvergenci 1D uzlů; následně případně doplnit radiální model.
6. Teprve po validaci předat detailní model do celoročního energetického dispečeru.

**Důležité:** NIST křemenná křivka je kvalitní numerický referenční základ, ale není automaticky totožná s vlastnostmi každého komerčního křemičitého písku. V UI i výstupech se proto používá označení „NIST quartz proxy“.
