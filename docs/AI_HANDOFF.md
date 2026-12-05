# AI HANDOFF — Energy-System-Optimizer-Pro

> Tento dokument je trvalý kontextový předávací záznam pro další AI asistenty, vývojáře a přispěvatele. Obsahuje projektový záměr, závazná rozhodnutí, stav implementace, známá omezení, konkurenční průzkum a doporučené další kroky. Při pokračování práce jej nejprve celý načtěte. Nezaměňujte plánované funkce za hotové a neprezentujte neověřené výpočty jako validované.

**Repozitář:** https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro  
**Vlastník:** `sirvan0010-alt`  
**Záznam aktualizován:** 2026-12-05  
**Aktuální vývojová větev:** `feat/multi-technology-storage-core`  
**Pull Request:** https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/pull/1  
**Stav PR při poslední kontrole:** open, draft, nemerged, mergeable  
**Head SHA při poslední dokumentační aktualizaci:** `8c425dad805bcbdf6bbf23a87a224491ba2d62ac`  
**Base:** `main`  
**DŮLEŽITÉ:** PR není sloučen do main. Neměnit main ani neslučovat PR bez výslovného souhlasu vlastníka.

---

## 1. Produktový záměr

Energy-System-Optimizer-Pro má být bezplatný, vendor-neutral open-source energetický návrhový a optimalizační software pro rodinné domy, chaty, malé provozy, pozemky/ostrovy a off-grid systémy.

Cílem je hotová samostatně instalovatelná Windows aplikace, aby uživatel nemusel instalovat Python ani vývojářské nástroje.

Uživatel chce, aby:
- si uživatel sám vybral technologie;
- program navrhl výkony, kapacity a počty zařízení;
- porovnal ekonomiku a technické varianty;
- navrhl automatizaci;
- šel použít bez programování;
- měl lokální/offline režim;
- zůstal bezplatný a open-source;
- případně projekt vydělával přes dobrovolné příspěvky, sponzoring, placenou podporu, zakázkové úpravy a integrace.

### 1.1 Technologie v rozsahu

**Výroba a přívod energie:**
- FVE;
- malá větrná energetika;
- mikrohydro pouze při doloženém vodním zdroji;
- elektrická síť a import/export;
- biomasa jako palivo pro kotle (dřevo, pelety a štěpka podle modelu).

**Elektrická a tepelná akumulace:**
- LFP/Li-ion;
- NMC;
- Li-pol;
- sodium-ion;
- olověné baterie;
- průtokové baterie;
- tepelná akumulace vody;
- písek;
- PCM;
- sezónní akumulace.
- EV/V2H/V2G pouze při ověřené kompatibilitě.

**Vytápění/chlazení:**
- tepelná čerpadla;
- odporové elektrické vytápění;
- kotle na dřevo, pelety a štěpku;
- LPG kotle;
- případně zemní plyn a dálkové teplo;
- chlazení a hybridní systémy.

**Automatizace:**
- Home Assistant;
- Loxone;
- Siemens LOGO!/S7;
- Modbus;
- MQTT;
- další PLC/EMS;
- případně žádná automatizace.

Technologie se mají vybírat režimy **Auto / Prefer / Required / Existing / Exclude**.

Poloha se zadává adresou, mapovým bodem nebo souřadnicemi; uživatel potvrzuje mapový pin. Nesmí se automaticky používat GPS bez vědomí uživatele.

Samostatný režim off-grid / 100% obnovitelný systém.

Ekonomika: CAPEX, OPEX, návratnost, LCOE, citlivost.

Výstupy: srozumitelné varianty, výpočty, grafy, technický report a návrh automatizace.

### 1.3 Explicitly excluded technologies

The current project scope excludes hydrogen in every form, oil-fired/heating-oil boilers, solar-thermal collectors, gas/biogas cogeneration (including biogas CHP) and domestic biogas production. LPG boiler remains included. Solid-biomass heat from wood, pellets or chips may be modelled as a boiler technology; it must not be confused with biogas cogeneration.

### 1.2 Závazné rozhodnutí: vodík je z projektu odstraněn

Uživatel požaduje **vodík úplně odstranit** z vlastního projektu, protože jej považuje za výbušný. V žádné podobě vodíkovou akumulaci v našem programu nenabízet ani nepřidávat, pokud výslovně nezmění rozhodnutí.

Místo vodíku má být vodní tepelná akumulační nádrž, dimenzování objemu, výkonu ohřevu, tepelných ztrát a simulace teploty.

Při úpravách dokumentace, UI, modelů, testů a roadmapy kontrolovat, že se vodík znovu neobjevil jako doporučená nebo volitelná technologie. Pokud se v historickém kontextu zmiňuje, musí být jasně uvedeno, že je z rozsahu projektu vyloučen.

---

## 2. Fyzikální a technická pravidla — nepřekračovat

1. Rozlišovat roční podíl OZE, roční soběstačnost, hodinovou/chronologickou autonomii, autonomii kritických zátěží, dobu výdrže při výpadku a závislost na dováženém palivu.
2. Roční bilance není skutečná autonomie; letní přebytky nelze virtuálně přenést do zimy.
3. Tepelné úložiště není elektrická baterie. Písek a voda ukládají teplo, nikoli přímo elektřinu. Výroba elektřiny z tepla musí modelovat konverzní technologii a její ztráty.
4. LFP je podskupina Li-ion; konkrétní chemie a zařízení vyžadují konkrétní parametry a certifikaci.
5. Li-pol popisuje konstrukci článku a neidentifikuje jednoznačně katodovou chemii.
6. Vítr nelze doporučovat jen podle regionálního průměru; mikro-lokalita, výška a překážky jsou zásadní.
7. Hydro nelze doporučovat jen z mapy/přítomnosti potoka; nutný průtok, spád, sezónnost, ekologický průtok a povolení.
8. Off-grid model musí počítat hodinové/multi-year profily, SOC, výkony, ztráty, degradaci, extrémy, výpadky 3/7/14/30 dní a load shedding.
9. Nepředstírat absolutní neomezenou nezávislost při libovolném počasí bez paliva či jiných zdrojů.
10. Každý výsledek označit podle úrovně jistoty: orientační screening, simulační odhad, návrhový výpočet nebo validovaný model. Nikdy nezaměňovat zjednodušený model za certifikovaný návrh.
11. Výpočty musí být chronologické, pokud výsledek závisí na časovém průběhu výroby a spotřeby. Roční součty nestačí pro baterii, autonomii ani řízení.
12. Všechny modely musí mít explicitní jednotky, validaci rozsahů, dokumentované předpoklady a testy hraničních vstupů.

---

## 3. Původní stav repozitáře před aktuální implementací

Před implementací:
- Python package `eso`;
- Streamlit aplikace;
- základní roční screening;
- jednoduché dataclasses;
- 5 jednotkových testů;
- GitHub Actions s testy a Ruff lintem;
- geolokace, hodinová simulace, optimalizační solver a off-grid simulace nebyly implementovány.

Známé problémy původního stavu:
- Výpočet „direct screening“ soběstačnosti používal `min(roční výroba FVE, roční spotřeba)`, ignoroval časový souběh výroby a spotřeby.
- FVE používala pevné předpoklady 950 kWh/kWp/rok a 0,20 kWp/m².
- Tepelné čerpadlo mělo konstantní COP 3.
- Automatizace byla pouze základní konfigurační výstup.

Tyto zjednodušení nesmí být prezentovány jako skutečný návrh systému.

---

## 4. Aktuální vývojová větev a PR

Větev: `feat/multi-technology-storage-core`

Pull Request #1:
https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/pull/1

PR je otevřený jako draft a není sloučen do `main`.

### 4.1 Implementované části

#### `eso/advanced_storage.py`
- chemické předvolby LFP, NMC, Li-polymer;
- písek: tepelná kapacita, geometrie válce, hmotnost, objem, plocha a orientační tepelné ztráty;
- voda: `WaterTankSizing`, `size_water_tank`, `WaterTank`, `WaterTankHour`, `WaterTankSimulation`, `simulate_water_tank`;
- vodní nádrž počítá hmotnost a objem podle užitečné tepelné kapacity a teplotního rozdílu, průběh teploty, ohřevný výkon, výkon výměníku a ztráty přes jednoduchý jednouzlový model.

#### `eso/system.py`
- integrovaný hodinový dispatch FVE, elektrické spotřeby, baterie, písku, vodní nádrže, tepelné spotřeby a sítě;
- časově proměnlivá dostupnost sítě;
- konečné prohledávání kombinací kapacit baterie, písku a vody;
- návrhová koncepce automatizace, vstupní/výstupní body a bezpečnostní interlocky (např. nezávislé ochrany přehřátí, hygiena/Legionella, anti-islanding).

#### Testy a příklad
- `tests/test_system_advanced.py`;
- `examples/storage_comparison.py`.

#### Dokumentace
- `docs/STORAGE_MODELS.md` popisuje zjednodušené modely a omezení.

### 4.2 Streamlit stránka Storage Laboratory

Přidán soubor `app/pages/1_Storage_Laboratory.py`:
- vodní nádrž: objem, teplotní rozsah, okolní teplota, výkon ohřevu a výměníku, ztráty, počáteční teplota, hodinové profily nabíjení/odběru, simulace výsledné teploty a ztrát;
- písková akumulace: hmotnost, objem, průměr válce;
- baterie: tabulka chemických předvoleb.

Opraven parser profilů, aby akceptoval čárky/středníky.

README a GETTING_STARTED aktualizovány, aby popsaly novou laboratoř a její omezení.

Validace v `advanced_storage.py` a `system.py` zpřísněna pro nefinite hodnoty.

Testy přidány na non-finite vstupy.

### 4.3 Co implementováno není

V `app/Home.py` se původní konfigurátor stále opírá o annual screening. Nová Storage Laboratory je oddělená stránka, nikoliv kompletně integrovaný projektový workflow.

PR file list při poslední kontrole:
- `README.md`
- `app/Home.py`
- `app/pages/1_Storage_Laboratory.py`
- `docs/DISTRIBUTION.md`
- `docs/GETTING_STARTED.md`
- `docs/OFFGRID_INDEPENDENCE.md`
- `docs/PRODUCT_VISION.md`
- `docs/ROADMAP.md`
- `docs/STORAGE_MODELS.md`
- `eso/advanced_storage.py`
- `eso/analysis.py`
- `eso/config.py`
- `eso/storage.py`
- `eso/system.py`
- `examples/storage_comparison.py`
- `tests/test_storage.py`
- `tests/test_system_advanced.py`

---

## 5. CI a stav ověření — velmi důležité

Původní CI běh pro commit `5b7980436513e64dcedbca6f558011d8cd3f4693`, run ID `47315626297`, job ID `144981795368`:
- testy prošly (15 passed);
- Ruff lint selhal kvůli pěti chybám import ordering/style.

Provedeny opravy v:
- `app/Home.py`;
- `eso/advanced_storage.py`;
- `eso/analysis.py`;
- `eso/system.py`;
- `tests/test_system_advanced.py`.

Další testy pro non-finite inputs byly přidány.

Aktuální branch head při poslední kontrole: `2641eee17627eca1652efec00d9cbeb2ba16b5ef`.

Ověřené výsledky:
- CI push pro předchozí code head `a02cc83b85767e9ef1ba95b6fb283c5eac8c95f4`: PASS, run `47451735136` (tests + Ruff lint).
- BREOS 0.8.1 Windows smoke + PV DC/inverter energy-balance assertions pro commit `a02cc83b85767e9ef1ba95b6fb283c5eac8c95f4`: PASS, run `47451735074`, job `145454965580`.
- SAM/PySAM Windows workflow pro commit `7916d3106d82ecb25c5c944d803d101105420341`: PASS, run `47451575562`.
- Aktuální head `2641eee17627eca1652efec00d9cbeb2ba16b5ef` obsahuje po posledním úspěšném code headu pouze dokumentační aktualizace. Jeho CI, BREOS a PySAM PR reruny byly při poslední kontrole stále `in_progress` (runy `47452036744`, `47452036918`, `47452036754`; push CI `47452030726`); nesmí se tvrdit, že latest-head checky už prošly.

Předchozí chyba Ruff import ordering/style byla opravena. Aktuální poslední známý úspěšný CI pro code head `a02cc83...` zahrnuje testy i lint. PR zůstává otevřený jako draft a není sloučen do `main`.

PR popis rovněž uvádí:
- jde o experimentální screeningové modely, nikoli certifikované návrhové výpočty;
- Streamlit UI zatím není propojeno s novými API;
- bateriové předvolby jsou ilustrativní, nikoli garance výrobce;
- písek je lumped thermal model;
- nádrž zatím nemodeluje stratifikaci, potrubní ztráty, průtok a hydraulický návrh;
- kandidátní search není globální optimalizátor ani lifecycle cost model;
- location/weather/PV, integrace TČ, kalibrace stárnutí, multi-year off-grid validace a nasazená PLC logika jsou budoucí práce.

---

## 6. Známá technická omezení aktuálních modelů

### 6.1 Vodní nádrž
- Model v `advanced_storage.py` je jednouzlový, neřeší stratifikaci, míchání, potrubní ztráty, recirkulaci, průtoky, výměník/teplotní spád, tlak, expanzní nádobu, hygienu vody, Legionellu ani ochranu proti opaření.
- Integrovaný model v `system.py` reprezentuje vodu pomocí kWh_th, charge/discharge kW_th a denní frakční ztráty; detailní model teploty nádrže je samostatná API.
- Ohřev elektřinou je zjednodušeně přes `electric_heater_efficiency`; je třeba v budoucnu oddělit odporové topné těleso od TČ a dalších zdrojů tepla.
- Bezpečnostní ochrany musí být nezávislé na softwarové automatizaci. Model nesmí vytvářet dojem, že simulace nahrazuje projekt, tlakové zkoušky, revizi nebo hygienické posouzení.

### 6.2 Písková akumulace
- Písek je zjednodušený lumped model bez teplotních gradientů, tepelných mostů a konstrukčního návrhu.
- Budoucí model má zohlednit packed-bed geometrii, rozložení teplot, přenos tepla, médium pro přenos tepla, izolaci, tepelné mosty, cyklování a bezpečnost konstrukce.

### 6.3 Optimalizace a systém
- Optimalizace je konečné prohledávání kandidátů, nikoli globální solver ani lifecycle ekonomický model.
- UI není propojené s hlavním konfigurátorem.
- Geolokace/PVGIS/pvlib, detailní TČ, multi-year off-grid validace a PLC deployment nejsou hotové.
- Výsledný Windows instalátor ještě neexistuje.

---

## 7. Celosvětový konkurenční průzkum

Byl proveden rozsáhlý webový průzkum relevantních programů. Závěr: konkurence existuje a některá řešení jsou velmi vyspělá; náš projekt nemá být prezentován jako „první takový program“.

Nejbližší konkurenti jsou PEGE Energy Sim a BREOS. Pro specifickou akumulaci existují specializované open-source modely pískových a vodních zásobníků. Potenciální diferenciace je integrovat elektrickou a tepelnou akumulaci do uživatelsky jednoduchého, bezplatného Windows návrháře pro domácnosti a malé objekty, s reálnou hodinovou a víceletou simulací.

### 7.1 Přímí konkurenti

#### 1. PEGE Energy Sim
- Open-source multi-platform software.
- Od domácností po energeticky náročný průmysl.
- PVGIS, BESS baterie, spotové ceny, EMS, tepelné čerpadlo, topení/chlazení/TUV, EV, off-grid a weak-grid s generátorem.
- Stránka uváděla v0.3 (104 MB), nová Python verze zahájena 2026-09-28, instalace pro Linux, macOS, Windows, Android.
- Velmi přímý konkurent celkovým rozsahem.
- Zdroj z průzkumu: `turn692127search0`.
- Odkazy:
  - https://www.pege.org/energy-sim/
  - https://github.com/pegefounder/energy-sim

#### 2. BREOS (Building Renewable Energy Optimization Software)
- Open-source BSD-3-Clause, Python ≥3.11, stránka uváděla v0.7.0.
- FVE + baterie, PVGIS weather, hourly/15-minute profiles, pvlib model, multi-array roofs, battery aging, NPV, LCOE, Monte Carlo, NSGA-II multi-objective sizing, emissions.
- Velmi přímý konkurent pro FVE/baterie a ekonomiku, ale nezahrnuje komplexní více-technologickou tepelnou akumulaci.
- Zdroje z průzkumu: `turn692127search2`, `turn692127search3`.
- Odkazy:
  - https://www.verlantis.com/breos
  - https://github.com/Str4vinci/breos

#### 3. NREL System Advisor Model (SAM)
- Bezplatný desktopový program, open-source BSD-3-Clause.
- FVE od domácností po utility, baterie Li-ion, olověné, flow batteries, CSP, industrial process heat, wind, marine, solar water heating, fuel cells, geothermal, biomass.
- Detailní bateriové modely napětí, teploty a degradace; finanční modely pro residential/commercial.
- Zdrojový kód lze podle licence použít pro komerční i nekomerční deriváty.
- Zdroje z průzkumu: `turn331426search14`, `turn331426search2`, `turn637305search0`, `turn637305search1`.
- Odkazy:
  - https://sam.nlr.gov/
  - https://github.com/NatLabRockies/SAM

#### 4. HOMER Pro
- Placený komerční nástroj UL Solutions.
- Simuluje hybridní microgrid celý rok s timestep 1 min–1 h, kombinuje stovky/tisíce konfigurací, optimalizuje ekonomiku, sensitivities, outage resilience.
- Některé funkce přes placené add-on moduly.
- Silný vzor pro optimalizaci a ostrovní provoz.
- Zdroje z průzkumu: `turn246689view5`, `turn637305search4`.
- Odkaz: https://homerenergy.com/homer-pro

#### 5. PV*SOL Premium
- Komerční software, německý výrobce.
- 3D střechy, stínění, baterie, EV, vlastní load profiles, worldwide climate data, hodinová/minutová simulace, off-grid.
- Zdroje z průzkumu: `turn536819search8`, `turn536819search20`.
- Odkaz: https://pvsol.software/

#### 6. PVsyst
- Komerční software, PV design, standalone/off-grid, battery storage, weather profiles, komponenty a měření.
- Zdroje z průzkumu: `turn637305search9`, `turn637305search11`.
- Odkaz: https://www.pvsyst.com/

### 7.2 Další open-source a výzkumné frameworky

- **PyPSA** — open-source Python framework pro optimalizaci a simulaci moderních elektrických a propojených energetických systémů, storage, větru, FVE, hydro, sektory. Zdroje `turn274801search5`, `turn692127search6`. https://github.com/PyPSA/PyPSA
- **Calliope** — open-source Apache 2.0, optimalizace energetických systémů od městských čtvrtí po kontinenty, časové a prostorové rozlišení, generic tech models, YAML/CSV. Zdroje `turn637305search5`, `turn692127search5`. https://github.com/calliope-project/calliope
- **oemof** — modulární Python framework pro energetické modelování a optimalizaci, elektřina/teplo/mobilita. Zdroje `turn274801search8`, `turn274801search4`. https://oemof.org/
- **EnergyPLAN** — freeware od Aalborg University, hourly modelování národních/regionálních energetických systémů, elektřina/teplo/chlazení/průmysl/doprava. Zdroje `turn637305search3`, `turn637305search6`. https://energyplan.eu/
- **REopt (National Laboratory of the Rockies / dříve NREL)** — optimalizace mixu FVE, větru, CHP, chilled-water storage, generátorů, geothermal heat pumps, baterií, dispatch a resilience při výpadku. Web tool, API, open-source code. Zdroje `turn536819search1`, `turn536819search2`, `turn536819search4`. https://www.nlr.gov/reopt/
- **QuESt (Sandia National Laboratories)** — open-source Python platforma pro storage analytics; technologie, výkon, behind-the-meter, microgrid, valuation, app hub/workspace; průzkum vyhledávání uváděl QuESt 3.0, otevřená cached stránka měla QuESt 2.0, proto při budoucích aktuálních tvrzeních ověřit verzi. Zdroje `turn637305search12`, `turn246689view2`. https://www.sandia.gov/ess/tools-resources/quest
- **resLoadSIM (European Commission JRC)** — open-source rezidenční load profile simulator, až minutové rozlišení, model domácích spotřebičů, heat demand/TČ, EV, PV, baterie a low-voltage grid. Zdroje `turn274801search6`, `turn692127search4`. https://ses.jrc.ec.europa.eu/resloadsim-about
- **OpenStudio / EnergyPlus** — bezplatný open-source building energy modeling; EnergyPlus a OpenStudio pro model budov, spotřeby, TUV, HVAC, vody. Zdroje `turn274801search2`, `turn331426search7`, `turn331426search41`. https://www.nlr.gov/buildings/openstudio ; https://energyplus.net/
- **Modelica Buildings Library** — open-source library s 3,000+ modely/funkcemi, dynamic models HVAC, TČ, water/ice tanks, boreholes, PCM, batteries, controls, electrical systems. Zdroje `turn274801search0`, `turn246689view3`. https://simulationresearch.lbl.gov/modelica/
- **OpenModelica** — open-source Modelica simulation environment, Windows/Linux/Mac, rovnice, GUI a solver. Zdroje `turn536819search0`, `turn536819search9`. https://openmodelica.org/
- **TRNSYS** — komerční transient system simulation tool, solar, building, HVAC, renewable, cogeneration; extensive component library. Zdroje `turn536819search3`, `turn536819search17`. https://trnsys.org/
- **PV_LIB / pvlib-python** — open-source PV simulation library. Zdroj `turn274801search15`.

### 7.3 Písková a vodní akumulace — důležité specializované projekty

#### Modelica Sand Heating Package
- Open-source Modelica package pro silica sand thermal energy storage v building/district heating.
- Zahrnuje komponenty, subsystems, controls a simulační skripty.
- BSD-3-Clause.
- Zdroje `turn331426search5`, `turn331426search8`, `turn331426search9`.
- GitHub: https://github.com/sbslab/modelica-sand

#### OpenTerrace
- Open-source Python framework pro packed-bed thermal storage simulation.
- Finite Volume Method, transient temperature response, supports varied bed/tank shapes, materials, phase change.
- Zdroje `turn331426search1`, `turn331426search4`.
- Docs: https://openterrace.github.io/openterrace-python/
- GitHub: https://github.com/OpenTerrace/openterrace-python

#### EnergyPlus stratified water tanks
- Multi-node stratified water tank models with vertical conduction, inter-node fluid flow, temperature inversion mixing, detailed energy balance, substeps.
- Zdroje `turn331426search7`, `turn331426search41`.
- https://energyplus.net/

#### Modelica Buildings Library
- Water and ice tanks, boreholes/borefields, PCM, battery models.
- Zdroje `turn274801search0`, `turn246689view3`.

#### GitHub `tomdacu/thermal_battery_simulator`
- Vyhledávací výsledek popisoval 3D sand-battery thermal storage simulator s packed bed, vessel, gas circuit, GUI.
- Nízká evidence vyspělosti; nebyl dosud vyhodnocen.
- Zdroje `turn331426search11`, `turn331426search13`.
- https://github.com/tomdacu/thermal_battery_simulator

### 7.4 Shrnutí konkurenční pozice

- PEGE: velmi přímý konkurent celkovým rozsahem.
- BREOS: velmi přímý konkurent FVE/baterie/ekonomika.
- SAM: důležitý open-source výpočtový základ.
- HOMER: benchmark pro optimalizaci microgridů.
- PV*SOL/PVsyst: specialisté na PV návrh.
- EnergyPlus/Modelica/OpenTerrace/Modelica Sand: fyzikální knihovny pro tepelnou akumulaci.
- Nebyl nalezen přesně totožný hotový, uživatelsky jednoduchý, otevřený a snadno instalovatelný desktopový program, který by v jednom workflow pro domácnosti komplexně integroval elektrické baterie, vodní tepelnou akumulaci, pískovou akumulaci, TČ, FVE, autonomii a ekonomickou optimalizaci. Toto je pouze závěr z provedeného průzkumu, ne důkaz absolutní neexistence.
- Důležitá pozice: „nezávislý otevřený energetický návrhář, který porovnává elektrickou a tepelnou akumulaci v jednom uživatelsky přístupném programu.“
- Nesmí se tvrdit, že projekt je první nebo že nemá konkurenci.

**Poznámka k citacím:** Výše uvedené identifikátory `turn...` jsou interní reference původního webového průzkumu, nikoli trvalé veřejné URL. Další AI má ověřit aktuální stav, verze, licence a funkce přímo u primárních zdrojů před tím, než podle nich učiní rozhodnutí.

---

## 8. Doporučený technický audit open-source základů

Další doporučený krok po konkurenčním průzkumu:

**Technický audit pěti open-source základů: SAM, BREOS, EnergyPlus, Modelica Sand a OpenTerrace.**

Audit má porovnat:
- licence a kompatibilitu s plánovaným open-source projektem;
- skutečné výpočtové modely, vstupní a výstupní parametry;
- přesnost, validační data a limity;
- možnosti integrace do Python backendu;
- možnosti Windows distribuce bez Pythonu;
- zda integrovat knihovnu, převzít pouze metodiku, nebo vyvinout vlastní model;
- doporučit konkrétní architekturu a promítnout ji do GitHub roadmapy.

Nepřepisovat či neintegrovat bez kontroly kompatibility licencí. Zvláštní pozornost věnovat GPL-3.0 OpenTerrace a BSD-3-Clause u SAM/Modelica Sand/BREOS; licence a závislosti ověřit v aktuálním zdrojovém kódu a release.

---

## 9. Doporučené další kroky — prioritizovaný backlog

1. Pollnout CI pro PR #1 na aktuálním head SHA `2c142a8f1db5ea6d069b302413a5dc105340c4d0`, protože aktuální status není znám.
2. Projít celý repo tree a odstranit případné zbylé zmínky o vodíku.
3. Důkladně zkontrolovat `eso/advanced_storage.py`, `eso/system.py`, tests a API kompatibilitu. Ověřit, že `BatterySpec.validate()` existuje a že parametry sedí na původní dataclass.
4. Provést audit SAM/BREOS/EnergyPlus/Modelica Sand/OpenTerrace.
5. Zlepšit model vodní nádrže na víceuzlový stratifikovaný.
6. Zlepšit model písku z lumped modelu na prostorový/packed-bed model s teplotními gradienty a tepelnými ztrátami.
7. Doplnit real-world load/weather profiles, pvlib/PVGIS, bateriové aging, multi-year off-grid.
8. Propojit Storage Laboratory s hlavním projektovým workflow.
9. Pak vytvořit PySide6 desktop GUI a Windows installer.
10. Až po stabilní verzi 1.0 řešit marketing a monetizaci.

### 9.1 Detailnější doporučení pro modely

**Vodní nádrž:**
- víceuzlová stratifikovaná nádrž;
- vertikální vedení tepla;
- vstupní/výstupní průtoky;
- míchání při teplotní inverzi;
- výměník a teplotní spád;
- potrubní a cirkulační ztráty;
- různé zdroje tepla (odporové topné těleso, TČ, solární termika, kotel);
- sanitární TUV odlišit od topné akumulační vody;
- hygienická ochrana a bezpečnostní limity jako samostatná vrstva.

**Písek:**
- packed-bed nebo jiná explicitní geometrie;
- více prostorových uzlů / finite-volume;
- teplotní gradienty;
- tepelné ztráty přes plášť, dno, víko a tepelné mosty;
- přenos tepla mezi médiem a zásobníkem;
- nabíjecí/vybíjecí výkon a účinnost;
- životnost a tepelné cyklování;
- jasné rozlišení mezi uloženým teplem a případnou konverzí zpět na elektřinu.

**Baterie:**
- jasně definovat chemii, kapacitu, výkon, účinnost, SOC limity;
- degradace cyklická a kalendářní;
- teplota a výkonové limity;
- konkrétní modely zařízení až při dostupných datech výrobce;
- nepovažovat obecnou chemickou předvolbu za garanci reálného produktu.

**Off-grid:**
- hodinová nebo jemnější chronologie;
- víceleté počasí a zatížení;
- sezónnost;
- kritické a nekritické zátěže;
- load shedding;
- výpadky sítě 3/7/14/30 dní;
- palivové zásoby a spotřeba, pokud je zdroj na palivo;
- SOC a výkonové limity;
- extrémní scénáře a citlivost;
- výsledky včetně neuspokojené energie a doby autonomie.

---

## 10. Architektura a produktové směřování

Dlouhodobý cíl je oddělit výpočtové jádro od GUI:
- výpočtové jádro v Pythonu s jasným API a jednotkovými testy;
- vstupní model projektu jako verzovatelná datová struktura;
- oddělené modely výroby, elektrických úložišť, tepelných úložišť, spotřeb, počasí, sítí a automatizace;
- časový dispatch/optimalizace nad společnou časovou osou;
- výsledková vrstva pro ekonomiku, technické metriky a report;
- desktopové GUI (zvažováno PySide6);
- samostatná distribuce pro Windows bez nutnosti instalovat Python;
- možnost lokálního/offline běhu.

Nedělat z UI místo, kde jsou ukryté fyzikální výpočty. Výpočtové modely mají být testovatelné samostatně a GUI má být klientem API.

Udržovat transparentnost: uživatel musí vidět, jaké předpoklady, profily, zdroje dat, účinnosti, limity a ceny vedly k výsledku. Umožnit ruční přepsání automaticky navržených parametrů.

---

## 11. Distribuce a případná monetizace

Produkt má zůstat bezplatný a open-source. Možné doplňkové příjmy:
- dobrovolné příspěvky;
- sponzoring;
- placená podpora;
- zakázkové úpravy;
- integrace a školení.

Monetizace nesmí vést k tomu, že základní funkce nebo možnost použití programu budou uměle uzamčeny. Nejprve dosáhnout stabilní verze 1.0, až poté řešit marketing a monetizaci.

Windows instalátor zatím neexistuje. Cílem je hotová samostatná aplikace bez instalace Pythonu a složitých závislostí.

---

## 12. Pravidla pro další AI asistenty a přispěvatele

1. Před zahájením práce si načti tento soubor a související dokumentaci v `docs/`.
2. Rozlišuj fakta o aktuálním kódu, záměr produktu, plán a hypotézu. Neříkej, že je funkce hotová, dokud ji neověříš v repozitáři a testech.
3. Neprováděj změny na `main`. Pracuj na existující vývojové větvi nebo na nové větvi od aktuálního head podle konkrétního zadání.
4. Neprováděj merge PR bez výslovného souhlasu uživatele.
5. Nikdy znovu nepřidávej vodík do rozsahu projektu, dokud uživatel výslovně nezmění toto rozhodnutí.
6. Nezaměňuj roční bilanci za hodinovou autonomii.
7. Nevydávej zjednodušené screeningové modely za certifikovaný návrh nebo validovaný fyzikální model.
8. U každé nové fyzikální funkce přidej jednotky, dokumentované předpoklady, validaci vstupů a testy.
9. U každé externí knihovny ověř aktuální licenci, závislosti, aktivitu projektu, kompatibilitu s Windows a možnosti redistribuce. Nepředpokládej kompatibilitu jen podle názvu licence.
10. U každého CI tvrzení zkontroluj běh vztahující se přesně k aktuálnímu commit SHA.
11. Při změnách aktualizuj README, relevantní docs a roadmapu.
12. Výstupní aplikace má být použitelná běžným uživatelem bez programování a bez ruční instalace Pythonu.
13. Preferuj ověřené primární zdroje a u nejistých údajů jasně uveď nejistotu.
14. Nepoužívej falešná data o počasí, cenách, účinnostech ani dostupnosti zařízení. Pokud nejsou k dispozici, označ vstup jako uživatelský předpoklad.
15. Před větší změnou nejprve zkontroluj existující implementaci a testy, abys neduplikoval již hotovou práci.

---

## 13. Rychlý stavový přehled k 2026-12-04

| Oblast | Stav |
|---|---|
| Python package `eso` | Existuje |
| Streamlit aplikace | Existuje |
| Základní roční screening | Existuje, zjednodušený |
| Chemické předvolby baterií | Implementovány screeningově |
| Písková tepelná akumulace | Implementována zjednodušeně |
| Vodní tepelná nádrž | Implementována jednouzlově |
| Integrovaný hodinový dispatch | Implementován v základní experimentální podobě |
| Časová dostupnost sítě | Implementována |
| Kandidátní prohledávání kapacit | Implementováno, není globální solver |
| Storage Laboratory UI | Samostatná Streamlit stránka |
| Integrace do hlavního workflow | Nedokončena |
| Stratifikovaná vodní nádrž | Není hotová |
| Prostorový packed-bed model písku | Není hotový |
| PVGIS/pvlib a lokální počasí | Není hotové |
| Multi-year off-grid validace | Není hotová |
| Plnohodnotná ekonomická optimalizace | Není hotová |
| PLC deployment | Není hotový |
| PySide6 desktop GUI | Není hotové |
| Samostatný Windows instalátor | Není hotový |
| CI pro head SHA `2c142a8f1db5ea6d069b302413a5dc105340c4d0` | Při poslední kontrole neověřeno |
| PR #1 | Open, draft, nemerged |
| Vodík | Výslovně vyloučen |

---

**Konec předávacího dokumentu.** Tento soubor je živý projektový kontext. Při zásadní změně architektury, stavu implementace, CI nebo rozhodnutí vlastníka jej aktualizujte a uveďte datum a commit.


---

## 14. Current technical integration strategy (approved 2026-12-05)

The owner approved a specialist-engine-first strategy. Do not independently reimplement all physics models before auditing existing engines.

Canonical plan: [TECHNICAL_INTEGRATION_PLAN.md](TECHNICAL_INTEGRATION_PLAN.md).

Order:
1. Audit SAM/PySAM and BREOS for PV and batteries.
2. Audit EnergyPlus and Modelica Buildings for stratified hot-water tanks.
3. Audit Modelica Sand and OpenTerrace for sand/packed-bed thermal storage.
4. Benchmark current ESO models against specialist engines using identical frozen inputs and explicit units/time steps.
5. Select components and define ESO-owned normalized adapter inputs/outputs.
6. Build the ESO system optimizer and UI above the adapters.

Initial findings recorded in the plan:
- SAM source and BREOS declare BSD-3-Clause; Modelica Buildings and Modelica Sand are also BSD-3-Clause.
- EnergyPlus uses a BSD-like license with additional attribution/name-use terms that must be preserved and reviewed.
- BREOS current development metadata requires Python >=3.11.5, while ESO currently declares >=3.10; do not silently change the minimum runtime.
- OpenTerrace has a material license conflict: upstream main LICENSE.txt contains GPL-3.0 text while pyproject.toml and PyPI metadata declare MIT. It is blocked from integration until the rights holder clarifies the authoritative license for a pinned revision and upstream metadata/files are reconciled.
- No candidate is yet approved for production integration. Do not add all engines as mandatory dependencies.
- Benchmark thresholds must be set before each run, based on model scope, solver tolerances and uncertainty; do not tune thresholds after seeing results.
- Keep existing ESO models as baseline/fallback until reference comparisons and adapter proof-of-concepts pass.
- Never add hydrogen to the project.

At the time of this update, this is a documented strategy and initial source audit only. No engine has yet been installed, run, numerically benchmarked or integrated. Do not claim otherwise.


### 14.1 Technical integration audit progress (2026-12-05)

The owner approved a specialist-engine-first integration plan. The canonical and detailed plan is [TECHNICAL_INTEGRATION_PLAN.md](TECHNICAL_INTEGRATION_PLAN.md). It contains:
- immutable audit snapshot SHAs for SAM, BREOS, EnergyPlus, Modelica Buildings, Modelica Sand and OpenTerrace;
- license/runtime constraints;
- detailed benchmark cases for PV, battery, hot-water tanks and sand packed beds;
- normalized adapter contract proposal;
- work packages and acceptance gates;
- deeper source inspection findings.

Additional source-level conclusions:
- BREOS has public Python exports for PV, battery, degradation, economics and optimization, but its `App` facade expects location/PV/load configuration and may invoke its own weather/load/economic assumptions. Prove an in-memory fixed-series path before selecting it.
- SAM supports detailed PV-battery, simplified PVWatts-battery, custom-generation-profile battery and standalone battery modes. Explicitly match AC/DC topology and energy measurement boundary. Do not use remote REopt dispatch for offline operation.
- Modelica Sand is a high-temperature particle-storage plant package (nominal example sand temperature around 1,200 °C) with conveyors, heater controls, heat exchangers and a stratified tank. It is not automatically a model of a low-temperature stationary sand tank.
- OpenTerrace uses finite-volume transient packed-bed modelling, including 1-D cylindrical domains and user-defined bed material properties. It may be physically relevant to a packed-bed sand store, but it remains blocked by the GPL-3.0 LICENSE.txt versus MIT pyproject conflict.
- EnergyPlus and Modelica Buildings are both strong candidates for a stratified hot-water tank reference. The first implementation comparison should include headless EnergyPlus vs a Modelica FMU workflow.

Tracking issue: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/issues/2

**Progress truth:** source metadata and source files have been inspected and audit commits pinned. No external candidate has yet been installed, executed, benchmarked numerically or integrated. Do not claim that a benchmark or Windows packaging test has passed.


### 14.2 CI correction during the integration work (2026-12-05)

A CI run for commit `16c793e02d9b0493fe7a027bceca063e303d31e1` confirmed 18 tests passed but Ruff failed on `PERF102` in `app/pages/1_Storage_Laboratory.py`. The loop was corrected to iterate over `CHEMISTRY_PRESETS.values()`.

The subsequent code commit `13d817fa26bd519cf0b2f7cad841dd47d2f15445` has a verified successful CI run: tests passed and Ruff lint passed. The technical integration plan was then extended in documentation-only commit `f91ee135eb733cf0c842020e49ce6a43d3df461f`. Check the exact current branch head's CI before any merge or release; do not infer CI success for a later commit from the prior code commit.

Additional source-level audit notes are in the canonical integration plan:
- BREOS battery defaults to DC coupling; the ESO current abstraction is AC-side. Benchmarks must explicitly align coupling topology and inverter boundaries.
- OpenTerrace's pinned `Phase.select_h_coeff` appears to reference undefined `correlation` rather than its `h_exp` parameter. This is only a static suspicion and needs a minimal runtime reproduction if licensing is resolved.


### 14.3 First executable specialist-engine POC (2026-12-05)

A separate optional NLR PySAM battery smoke test was committed:
- `integrations/sam/battery_smoke.py`
- `integrations/sam/requirements.txt` pins `NLR-PySAM==8.0.0`
- `integrations/sam/README.md`
- `.github/workflows/sam-poc.yml` runs on Windows x64 / CPython 3.11

The script uses SSC Battery with `CustomGenerationBatterySingleOwner`, a deterministic 8,760-step generation/custom-dispatch profile, and checks finite SOC output. It does not use a remote weather service. PySAM is optional and is not a core dependency.

Updated compatibility fact: PySAM 8.0.0 documents CPython 3.9–3.14 and Windows 10 x64 support, so it does not force ESO's Python >=3.10 minimum to change. Install name is `NLR-PySAM`, import namespace is `PySAM`.

**Status:** POC files are committed, but do not claim the Windows workflow passed until Actions reports success. Even a successful smoke test only proves execution/packaging; it is not yet a numerical comparison against ESO. Next: capture SAM's actual battery parameters/outputs, match them to ESO BatterySpec and run identical time-series tests.

Canonical details and sources: [TECHNICAL_INTEGRATION_PLAN.md](TECHNICAL_INTEGRATION_PLAN.md).


External independent review briefs for Grok and Claude are now available in [EXTERNAL_AI_REVIEW_TASKS.md](EXTERNAL_AI_REVIEW_TASKS.md). Grok is assigned the PV/battery SAM-PySAM/BREOS audit; Claude is assigned the thermal-engine, architecture and licensing audit. These are optional independent reviews and do not block implementation.


### 14.4 First PySAM Windows smoke test passed (2026-12-05)

Initial workflow run succeeded: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47448895847
- Windows Server 2025 x64, CPython 3.11.9
- NLR-PySAM 8.0.0 installed and SSC Battery executed.
- 8,760 SOC samples returned; SOC 15.0567–55.0172%; average round-trip efficiency 94.5673%; maximum reported cycles 364.

Caveat: the first script output labels mistakenly used `_fraction`; official PySAM docs specify SOC and round-trip efficiency in percent. The follow-up script corrects field names and captures model parameters. Its workflow is separate and must pass before the parameter export is relied upon.

Detailed report: [integrations/sam/POC_RESULTS.md](../integrations/sam/POC_RESULTS.md).

This proves optional native PySAM execution on a Windows runner only. It is not a numerical benchmark against ESO and does not establish a general battery efficiency. Next gate: align SAM battery capacity, AC/DC coupling, power limits, efficiencies, SOC bounds, initial SOC and timestep with ESO BatterySpec and compare identical time-series cases.


Important PySAM POC correction: the first successful smoke run used `CustomGenerationBatterySingleOwner` and exported a 240 MWh / ~62.5 MW charge / ~57.6 MW discharge default — utility scale, not household scale. The script has been changed to `CustomGenerationBatteryResidential` with kW-scale profiles and guardrails (<=100 kWh, <=50 kW). The follow-up Windows workflow must pass and its actual parameters be inspected before any household benchmark. The first run remains only an engine-execution proof.


Residential PySAM run now passed on Windows Server 2025 x64 / CPython 3.11.9 with NLR-PySAM 8.0.0: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47449235918. The selected `CustomGenerationBatteryResidential` default reports 12.4564 kWh, 5.19017 kW AC charge, 4.78326 kW AC discharge, AC-connected Li-ion, SOC 30–95%, initial SOC 50%, average RTE 93.1349%, and 8,760 SOC samples. This is an execution baseline, not yet a comparison with ESO. See [POC_RESULTS.md](../integrations/sam/POC_RESULTS.md).

Next: build an identical hourly PV/load fixture for SAM and ESO, explicitly map AC coupling and parameters, compute SOC/energy deviations, and label any use of symmetric efficiency derived from average RTE as an approximation rather than independent validation.


A first SAM-vs-ESO battery trajectory diagnostic is now implemented in `integrations/sam/compare_eso_battery.py` and wired into the Windows optional-engine workflow. It uses identical hourly PV/load inputs and maps SAM's average RTE to a symmetric one-way ESO efficiency. This is intentionally a calibrated diagnostic, not independent validation or a pass/fail engine-selection gate. The first run of this comparison is pending; see [TECHNICAL_INTEGRATION_PLAN.md](TECHNICAL_INTEGRATION_PLAN.md).


Important PySAM 8.0.0 dispatch-mode correction: `batt_custom_dispatch` requires `batt_dispatch_choice=2` (InputBatteryPower), while choice 3 is ManualDispatch and uses `dispatch_manual_*` fields. Earlier POC scripts set choice 3, so their SOC/RTE results are not valid for the intended prescribed custom dispatch. The first large SOC deviation (42.02 percentage points) is invalid as a model comparison and must not be interpreted as ESO model error. Both scripts are corrected to choice 2; smoke test now asserts both charge and discharge SOC movement. Await the corrected Windows workflow before using any SOC/RTE diagnostic results. See [POC_RESULTS.md](../integrations/sam/POC_RESULTS.md).


Corrected PySAM 8.0.0 custom-dispatch workflow passed: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47449579586. It now uses `batt_dispatch_choice=2` (InputBatteryPower), which is required for `batt_custom_dispatch`. On the 12.4564 kWh residential case, diagnostic SAM-vs-ESO SOC metrics were MAE 0.69193 pp, RMSE 1.06269 pp, max deviation 3.27052 pp. This is calibrated only: ESO's one-way efficiency was derived from SAM's own average RTE (91.7993%), so it is not independent validation. The earlier 42.02 pp comparison using choice 3 was invalid and withdrawn. Full details: [POC_RESULTS.md](../integrations/sam/POC_RESULTS.md).

Next: independent battery efficiency inputs/product data, multiple C-rates/SOC windows/temperatures and energy-flow balance checks before any engine selection.


The expanded SAM-vs-ESO diagnostic also captured flow outputs: SAM charge 1,457.7505 kWh, discharge 1,338.2048 kWh, battery loss 119.5457 kWh; AC battery power −0.99904 to +1.00000 kW. ESO totals were charge 1,460.0 kWh and discharge 1,342.6568 kWh. This confirms charge/discharge direction under the corrected choice=2 dispatch. The reported average conversion efficiency equalled average RTE (91.7993%) in this run; do not treat it as a separate one-way efficiency without verifying SSC definitions. Full report: [POC_RESULTS.md](../integrations/sam/POC_RESULTS.md).


A PVWatts V8 smoke-test script has now been added at `integrations/sam/pvwatts_smoke.py` and wired into the optional Windows workflow. It uses an in-memory deterministic 8,760-hour synthetic weather profile, explicit 5 kW DC fixed-roof design inputs, and checks hourly AC/DC outputs. This is only an execution/API test; synthetic weather is not a real yield dataset. Its workflow is pending. A real PV benchmark still needs pinned TMY/EPW or measured weather inputs supplied identically to SAM and ESO.


PVWatts V8 Windows smoke test passed: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47449950924. NLR-PySAM 8.0.0 on Windows Server 2025 x64 / CPython 3.11.9 accepted a synthetic in-memory 8,760-hour weather dictionary and returned finite hourly AC/DC outputs. The hourly AC sum (4,369.3914 kWh) matched annual AC output exactly. This synthetic weather is only for execution/API plumbing and is not a real yield estimate. Next PV gate: pinned real TMY/EPW or measured weather and identical hourly comparison against ESO. Details: [PVWATTS_POC_RESULTS.md](../integrations/sam/PVWATTS_POC_RESULTS.md).


---

## 12. Aktuální stav integrace výpočtových knihoven — 2026-12-05

### 12.1 Nové soubory v repozitáři

- `docs/ENGINE_INTEGRATION_AUDIT_2026-12-05.md` — předběžný audit licencí, fyzikálních modelů a integrační vhodnosti.
- `docs/BREOS_POC_RESULTS_2026-12-05.md` — výsledky BREOS Windows POC a limity.
- `integrations/breos/breos_smoke.py` — offline smoke test BREOS PV + DC/AC baterie.
- `integrations/breos/requirements.txt` — připnutá volitelná závislost `breos==0.8.1`.
- `.github/workflows/breos-poc.yml` — samostatný Windows workflow.

### 12.2 BREOS 0.8.1 — ověřený stav

- BREOS v0.8.1 vyžaduje Python >=3.11.5; ESO zatím deklaruje Python >=3.10. BREOS proto musí zůstat volitelný/izolovaný, dokud nebude vyřešena strategie distribuce.
- Licence BREOS je BSD-3-Clause.
- Podporuje DC-coupled baterii (default) i AC-coupled baterii přes `battery_coupling = "ac"` a samostatný battery inverter.
- Native battery degradation je field-calibrated pro LFP; BLAST modely mají vlastní chemické modely a je nutné je vyhodnotit odděleně.
- Windows Server 2025 x64 / Python 3.11.9 / BREOS 0.8.1: API smoke test PASS.
- 168 hodin syntetických dat, nikoli reálný výnos:
  - DC: 70.8631 kWh vstup do baterie na DC straně, 63.0604 kWh dodáno z baterie do AC zátěže, absolutní SOC 10–90 %, konec 24.4429 %.
  - AC: 73.9842 kWh vstup do baterie na AC straně, 63.3617 kWh dodáno z baterie do AC zátěže, absolutní SOC 10–90 %, konec 24.5386 %.
- Nabíjecí vstupy jsou na rozdílných elektrických hranicích, takže jejich kWh nelze přímo porovnávat.
- PV DC a PV inverter energy balance assertions prošly s rezidui přibližně 10^-10 Wh až 10^-12 Wh. To ověřuje účetní identitu tohoto testovacího ledgeru, nikoli fyzikální přesnost vůči měření.
- Výstup syntetického počasí není výnosový odhad pro Prostějov ani jinou lokalitu.

### 12.3 SAM / PySAM 8.0.0

- PySAM 8.0.0 běží na Windows Server 2025 x64 / Python 3.11.9.
- Corrected battery dispatch uses `batt_dispatch_choice=2` (InputBatteryPower) with `batt_custom_dispatch`.
- Choice 3 is ManualDispatch and uses `dispatch_manual_*`; older comparison using choice 3 was invalid and withdrawn.
- Residential SAM battery smoke, PVWatts V8 synthetic weather smoke and SAM-vs-ESO battery diagnostic passed in earlier runs.
- Battery SOC diagnostic is calibrated using SAM's own reported average RTE; it is not independent validation.
- PVWatts smoke uses synthetic weather and is not a real location yield.

### 12.4 Licence and compatibility blockers

- OpenTerrace upstream `LICENSE.txt` contains GPL-3.0, while upstream `pyproject.toml` and PyPI metadata declare MIT. This is a material unresolved conflict. Do not bundle/integrate until the maintainers clarify the authoritative licence for a pinned commit/release in writing and correct the repository.
- Modelica Sand Heating Package declares BSD-3-Clause but references Modelica Buildings Library 9.0.0. Compatibility with current Buildings 14.0.0/OpenModelica must be tested.
- Modelica Buildings Library 14.0.0 declares BSD-3-Clause and is a strong candidate for dynamic thermal storage, but Windows deployment needs a Modelica compiler/solver or FMU runtime strategy.
- EnergyPlus has a mature multi-node stratified water tank model; treat it as a reference engine or optional building-level adapter, not automatically a lightweight tank library.

### 12.5 Next engineering steps

1. Build a pinned real-weather PV benchmark (TMY/EPW or measured data) and feed exactly the same hourly weather, units, timezone, timestamp basis, orientation, module/inverter parameters and losses to SAM and BREOS.
2. Compare per-step PV DC/AC flows and energy balance, not only annual kWh. Clearly document differences between PVWatts and BREOS/pvlib model assumptions.
3. Build independent battery comparison cases using product-derived efficiencies, more than one C-rate, SOC window and temperature. Compare flows, energy balance and SOC, not a calibrated RTE-only score.
4. Create an EnergyPlus stratified hot-water tank reference case and compare it with ESO's one-node model under identical boundary conditions.
5. Prototype a Modelica Buildings water-tank FMU; record solver, FMU standard, binary dependencies, runtime and Windows packaging impact.
6. Test Modelica Sand against its declared Buildings 9.0.0 dependency and current toolchain.
7. Only after these tests define the unified adapter API and optimizer integration. Keep optional heavy engines out of the core installation.
8. Keep OpenTerrace blocked pending written licence clarification.
9. Never add hydrogen to this project unless the owner explicitly reverses the decision.


---

## 14. Aktualizace stavu po 2026-12-05 — BREOS a externí review

### Aktuální ověřený branch head
- Branch: `feat/multi-technology-storage-core`
- Head před přidáním tohoto záznamu: `f58b597b90b996f4c22ea07a647a83372ec92c8b`
- PR #1: open, draft, nemerged; `main` zůstává nedotčen.
- Na uvedeném headu byly ověřeny jako **PASS**:
  - PR CI: run `47452072158`
  - Optional BREOS smoke: run `47452072199`
  - Optional SAM/PySAM smoke: run `47452072371`
  - Push CI: run `47452065804`
- Tyto výsledky jsou důkazem úspěšného běhu testů a smoke workflow, nikoli nezávislé fyzikální validace. Po každé další změně se musí znovu ověřit CI pro nový head.

### Externí nezávislé review
Přidán samostatný soubor `docs/CLAUDE_SINGLE_REVIEW_PROMPT_2026-12-05.md`. Obsahuje jednu ucelenou otázku pro Claude: kriticky posoudit celý technický plán, výběr enginů, fyzikální benchmarky, integrační architekturu, licence a Windows distribuci a navrhnout nejkratší bezpečnou roadmapu. Claude nebyl tímto krokem osloven; soubor je připraven ke zkopírování.

### Další prioritní práce
1. Získat a archivovat skutečný hodinový TMY dataset PVGIS pro referenční lokalitu Prostějov; uložit přesnou polohu, datum stažení, databázi, verzi API, vybrané roky po měsících, časový offset, jednotky a SHA-256 souboru.
2. Vytvořit normalizovaný, verzovaný weather fixture, který bude dodán identicky do SAM/PySAM a BREOS. Nepoužívat živé API při testu; benchmark musí být offline a reprodukovatelný.
3. Nejprve ověřit samotnou PV výrobu bez baterie. Porovnat hodinové DC/AC toky a roční energii; nepovažovat rozdíl mezi odlišnými fyzikálními modely za chybu bez analýzy jejich předpokladů.
4. Až poté přidat samostatný předepsaný bateriový dispatch a sjednotit elektrické hranice AC/DC.
5. Teprve po PV/battery benchmarku pokračovat EnergyPlus stratifikovanou vodní nádrží a Modelica Buildings FMU.

PVGIS 6 je k datu tohoto záznamu publikován jako beta 6.0.2. TMY API má novější schéma a explicitní irradiance time offset; před fixture je nutné zaznamenat přesné schéma a uložit surovou odpověď. TMY je typický syntetický rok složený z vybraných měsíců, nikoli konkrétní historický rok ani garance skutečného počasí.


## Latest continuation update — 2026-12-05

Reviewed branch `feat/multi-technology-storage-core` at `f43eb75ff3b8b79303ba9769dbb80bdd033c1540` and consolidated the five-engine audit in `docs/ENGINE_AUDIT_DECISIONS_2026-12-05.md` (commit `958fdc53f23e2254298420672c39336d74b586df`). Decisions: SAM/PySAM 8.0.0 = REFERENCE_ONLY; BREOS 0.8.1 = ADAPT as optional worker; EnergyPlus = REFERENCE_ONLY pending a headless IDF POC; Modelica Buildings 14.0.0 = ADAPT candidate pending FMU POC; Modelica Sand = REFERENCE_ONLY pending compatibility and domestic-temperature relevance; OpenTerrace = blocked/reject for distribution until GPL-3.0 vs MIT conflict is resolved in writing and upstream metadata corrected. No external engine is approved as a mandatory dependency. Existing SAM/PySAM and BREOS POCs prove execution/accounting only, not independent physical validation. Next five iterations are specified in the audit report: (1) frozen real-weather PV benchmark, (2) independent battery cases, (3) EnergyPlus tank reference, (4) Modelica Buildings FMU + Modelica Sand compatibility, (5) versioned adapter contract + OpenTerrace disposition.

External review instructions: Grok should receive Task A from `docs/EXTERNAL_AI_REVIEW_TASKS.md`; Claude cannot access this GitHub repo in the user's setup, so the user must upload `docs/CLAUDE_REVIEW_BUNDLE_2026-12-05.md` together with `docs/CLAUDE_SINGLE_REVIEW_PROMPT_2026-12-05.md`. Never claim Claude reviewed live GitHub contents.


---

## 13. Reconciled status after external reviews — 2026-12-05

The live repository was checked again after the Grok and Claude reviews. Use `docs/REVIEW_RECONCILIATION_2026-12-05.md` as the current reconciliation record and `docs/ROADMAP.md` as the execution roadmap.

### Current engine decisions
- pvlib: ADOPT as the main PV calculation library, subject to independent validation.
- NLR-PySAM / SAM: REFERENCE_ONLY.
- BREOS: REFERENCE_ONLY (not ADAPT and not a core dependency).
- EnergyPlus: REFERENCE_ONLY, used as a water-tank reference oracle.
- Modelica Buildings: REFERENCE_ONLY until a clean-Windows FMU/runtime proof.
- Modelica Sand: REFERENCE_ONLY and deferred.
- OpenTerrace: BLOCKED pending written licence clarification and corrected upstream licence declarations; do not vendor or bundle.

### Live-source corrections to Claude's review
- The repository contains `eso/storage.py`, the `tests/` directory and `integrations/sam/battery_smoke.py`; Claude's supplied bundle did not include them.
- `eso/system.py` already contains heat-pump COP interpolation, grid-fed heat-pump/electric-boiler dispatch, LPG backup and electrical/thermal/storage residuals. The optimizer did, however, omit a way to pass the configured system/thermal plant into candidate evaluation. This was corrected by adding an optional `system_template` plus weather/grid/timestep inputs and reporting grid/residual metrics.
- The PVGIS ERA5 pvlib/SAM comparison files exist in `integrations/sam/`. Variant B's +1.9937% annual difference is a diagnostic cross-engine residual, not an accuracy validation; Variant A is -5.3083%.
- The old handoff claims about solar thermal and biogas are superseded by the explicit exclusions in `docs/ROADMAP.md`: no hydrogen, oil-fired boilers, solar-thermal collectors, gas/biogas cogeneration, biogas CHP or domestic biogas production. LPG boiler remains included.

### Latest implementation commits
- `b1ae7a872d2b1bb69f2333d799d88fb97b4344f2`: preserve configured thermal plant and grid settings in storage optimizer.
- `fa17745f4e72f2074a19f2b93539bbee516d1d91`: optimizer regression tests.
- `600cc40209912293b8cd18eeb985c18d3416777e`: deterministic 1,000-scenario randomized energy-balance test.
- Documentation reconciliation: `1e933ae32fc705720e0d3722bcef4ccfe99a85b5`, `e049ef7c97d332f9711024b57a1a70197e48b972`, `6c379a1ba4de9547321caed36d3824a7acb27d2d`.

### Next execution order
1. Confirm CI for the optimizer and randomized balance changes; fix any failures.
2. Run a clean Windows x64 packaging spike before adding more external engines.
3. Decompose the PV benchmark and add independent analytical tests.
4. Complete independent battery tests.
5. Build and validate ESO's own multi-node water tank; EnergyPlus is the reference oracle.
6. Defer Modelica FMU, Modelica Sand and OpenTerrace until the water model passes.
7. A Windows PySide6 6.12.1 / PyInstaller 6.22.3 packaging spike is now defined in `.github/workflows/windows-packaging-spike.yml`; first Windows run is pending. Read `docs/WINDOWS_PACKAGING_SPIKE.md` for the LGPL/GPL licensing gate.
7. Project-document import remains a design-only concept, not current implementation work.

Do not claim a physical model is validated because unit tests or CI pass. Do not merge PR #1 without the owner's explicit approval.
