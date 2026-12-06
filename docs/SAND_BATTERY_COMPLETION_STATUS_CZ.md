# Písková baterie – technické dokončení softwarové etapy

Aktualizováno: 2026-12-06

Tento dokument odděluje implementaci výpočetního jádra od fyzické validace konkrétního zásobníku. „Hotovo“ v tabulce znamená, že je v repozitáři implementován výpočetní model a jeho testy; neznamená certifikaci zařízení ani experimentální potvrzení parametrů.

## Stav osmi zbývajících úkolů

| # | Úkol | Stav softwaru | Co zůstává mimo samotný kód |
|---:|---|---|---|
| 1 | Materiálové vlastnosti filtračního písku | Datový model podporuje zdrojové křivky; přidán striktní CSV importer pro měřené cp(T), λp(T) a λeff(T); intrinsická λp(T) se používá přes ZBS a naměřená λeff(T) se nyní může přímo použít v radiálním modelu; dokumentovány veřejné zdroje a rozdíl mezi typickými hodnotami a měřením | Změřit konkrétní výrobek/šarži; bez vzorku nelze poctivě dodat její λ(T) |
| 2 | Vedení, sálání a axiální disperze | ZBS radiální model, mezizrnové radiační screening, Rosselandův opticky tlustý limit a samostatná axiální disperze | Změřit axiální efektivní vodivost, emisivitu a extinkci; potvrdit rozsah platnosti |
| 3 | Radiální model v dynamice | Ustálený radiální odpor lože + izolace se přepočítává v každém kroku podle teplot axiálních uzlů a vstupuje do dynamického modelu přes ekvivalentní boční UA | Plný 2D osově-symetrický model s radiálními uzly, kapacitou stěny, víkem/dnem a tepelnými mosty |
| 4 | LMTD a ventilátor | Křivka ventilátoru určuje průtok; při vybíjení je výstupní vzduch propojen s LMTD výměníkem a sekundárním okruhem | Reálná křivka výrobce, tlakové ztráty celé trasy, řízení otáček, proměnné cp a přechodový výměník |
| 5 | Energetické bilance | Nezávislé systémové adaptéry pro přímý ohřev, elektrický ohřev vzduchu, vestavěný výměník a vybíjení přes LMTD | Další zdroje a okruhy; ověření proti nezávislým měřidlům skutečné instalace |
| 6 | Vlhkost a sušení | Přechodová bilance ohřevu vody, latentního tepla, páry, zbytkové vody a kapacity odvodu | Lokální transport vlhkosti, tlak páry, kondenzace, dvoufázové proudění a tlaková nádoba |
| 7 | Konvergence | Prostorová a časová studie + matice geometrie, zrnitosti, průtoku a nabíjecích/vybíjecích cyklů | Spustit a archivovat rozšířenou matici v CI; numerická konvergence není fyzikální validace |
| 8 | Kalibrace a experiment | CSV šablona, měřicí plán, rozdělení kalibrace/validace a metriky | Sestrojit bezpečné měřicí zařízení, provést kalibraci a následnou nezávislou validaci |

## Nové části výpočetního jádra

- eso/packed_bed_transport.py: Wakao–Kagei a piecewise axiální disperze plynu, samostatný vstup axiální vodivosti pevné fáze a opticky tlustý Rosselandův radiační člen; dynamický řešič koeficienty aktualizuje podle teploty a průtoku.
- eso/sand_radial_transient.py: dynamické propojení axiálních uzlů s radiálním válcovým odporem lože a vícevrstvé izolace.
- eso/sand_air_plant.py: provozní propojení charakteristiky ventilátoru, Ergunovy tlakové ztráty, dynamického lože a LMTD výměníku.
- eso/sand_moisture.py: ohřev vlhkého lože, odpařování, latentní teplo, přehřátí páry a omezení odvodu.
- eso/energy_balance.py a eso/sand_architecture_balance.py: systémové bilanční účetnictví a adaptéry jednotlivých architektur.
- eso/sand_calibration.py: striktní CSV import, kontrola experimentálních časových řad, zachování chybějících dat a validační metriky.
- eso/sand_material_data.py + data/templates/sand_material_characterization.csv: import naměřených materiálových křivek se zachováním šarže, metody, zdroje a nejistoty; rozlišení intrinsické λ částic a efektivní λ lože.
- scripts/sand_convergence_matrix.py: víceparametrová numerická konvergenční matice; výsledky 18 scénářů jsou archivovány v SAND_BATTERY_GRID_CONVERGENCE_CS.md.

## Důležité fyzikální hranice

1. Radiální ZBS vodivost není automaticky axiální vodivost.
2. Rosselandův model vyžaduje opticky tlusté prostředí a zdrojově podložený extinkční koeficient.
3. Radiační mezizrnový člen a Rosselandův člen jsou alternativní modelové přístupy; nesmí se bez odůvodnění započítat současně, jinak hrozí dvojí započtení sálání.
4. Radiální transientní vazba je v této etapě kvazistacionární odpor přepočítaný v čase, nikoli plná 2D simulace.
5. Model vlhkosti je otevřený/odvětrávaný lumped model s limitem maximální teploty pevné fáze. Nepředpovídá tlak v uzavřené nádobě a nenahrazuje návrh odvodu páry.
6. Fan curve musí být skutečná křivka konkrétního ventilátoru; testovací syntetická křivka není návrhový podklad.
7. Bilance tepelného zdroje pro vestavěný výměník začíná na hranici teplonosné kapaliny. Primární zdroj tepla a jeho účinnost se musí dopočítat samostatně.
8. Software není bezpečnostní interlock ani konstrukční výpočet tlakové nádoby.

## Podmínky pro prohlášení bodu 1 za fyzikálně ověřený

- skutečný materiál a jeho laboratorní charakterizace,
- experimentální křivky cp(T), λeff,r(T), axiální disperze a vlhkosti,
- měřená křivka ventilátoru a tlakové ztráty celé trasy,
- nezávislé energetické měření nabíjení a vybíjení,
- kalibrace na jedné sadě cyklů a validace na oddělených cyklech,
- vyhodnocení nejistot a reprodukovatelnosti.

Do splnění těchto podmínek je správný status: **softwarové modely rozšířeny; fyzikální validace konkrétního zařízení otevřená**.


## Aktuální automatické ověření

CI run 47587129389 (kódový head 718ee07670e4a352c73c389da6085d7440555547; následoval pouze dokumentační commit) dokončil všechny kroky úspěšně:

- 219 testů PASS; 5 varování od závislostí, nikoli selhání.
- Prostorová konvergenční studie PASS.
- Víceparametrová matice 18 scénářů PASS.
- Ruff lint PASS.

Výsledky konvergence jsou v dokumentu SAND_BATTERY_GRID_CONVERGENCE_CS.md. Stejný CI běh zahrnuje i nový model elektrické baterie; po ověřeném kódovém head následovaly pouze dokumentační aktualizace.



## Doplnění výpočtů – 6. 12. 2026

- `eso/heat_exchanger_ntu.py` přidává nezávislý ε-NTU výpočet pro souběžné a protiproudé uspořádání. Výsledek respektuje minimální koncové přiblížení a limit výkonu.
- `tests/test_heat_exchanger_ntu.py` porovnává ε-NTU proti samostatnému LMTD řešiči pro obě uspořádání a kontroluje energetické reziduum. Shoda těchto metod ověřuje numerickou konzistenci při konstantním cp a UA; není to experimentální validace výměníku.
- `SystemPressureLoss` v `eso/fan_performance.py` reprezentuje jednotlivou tlakovou ztrátu potrubí, filtru, armatury nebo jiné komponenty kvadratickým zákonem Δp = Δp_ref × (V̇/V̇_ref)². `SandAirPlantSpec` umožňuje předat seznam komponent do pracovního bodu ventilátoru.
- Pro skutečný návrh je stále nutná charakteristika výrobce ventilátoru a změřené nebo doložené tlakové ztráty komponent. Kvadratický model je aproximace pro turbulentní režim; nezachycuje automaticky klapky s proměnnou polohou, zanášení filtru ani změny režimu proudění.
- Aktuální automatické CI pro head `f614e5e83b7f6b8f8ed27aba500e8d91643d9726` bylo při zápisu této aktualizace spuštěné. Výsledek se musí ověřit na přesně tomto SHA, nikoli převzít ze staršího běhu.
