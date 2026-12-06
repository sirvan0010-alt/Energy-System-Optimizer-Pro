# Průvodce zdrojovým kódem a moduly ESO

Tento dokument je česká mapa skutečných Python modulů v adresáři `eso/`. Je určen uživateli, který chce rozumět tomu, co program dělá, a vývojáři, který hledá místo pro konkrétní změnu.

## Jak číst mapu

- **Zdrojový kód** je anglicky: názvy souborů, tříd, funkcí, proměnných a technické identifikátory.
- **Tato dokumentace a uživatelské vysvětlení** jsou česky.
- Odkaz na dokumentaci neznamená automaticky, že je modul fyzicky validován. Stav modelu a důkazů je vždy nutné číst v příslušném dokumentu.
- Jednotky jsou součástí názvů veličin nebo datových kontraktů. Elektrická energie `kWh_e`, teplo `kWh_th`, výkon `kW`, teplota `°C`, absolutní teplota `K`, tlak `Pa`, hmotnost `kg`, průtok `kg/s` nebo `m³/s`.

## 1. Společné datové kontrakty, konfigurace a analýza

| Modul | Co dělá | Kdy v něm hledat |
|---|---|---|
| `eso/__init__.py` | Inicializace hlavního Python balíčku. | Při změnách veřejného rozhraní balíčku. |
| `eso/contracts.py` | Sdílené numerické kontrakty, zejména výpočet rezidua energetické bilance. | Při sjednocování bilančních kontrol a jednotek. |
| `eso/config.py` | Konfigurace projektu a volby technologií. Rozlišuje automatické zvážení, zapnutí a vypnutí technologie. | Při přidávání uživatelských nastavení. |
| `eso/system.py` | Sestavení a popis energetického systému z vybraných komponent. | Při změně vazeb mezi technologiemi. |
| `eso/technology.py` | Základní screeningové odhady technologií, například FVE, TČ a elektromobilu. | Při prvotním odhadu před detailní simulací. |
| `eso/technology_readiness.py` | Klasifikace připravenosti technologie a úrovně podkladů. | Při označení, zda je výsledek screening, návrh nebo ověřený podklad. |
| `eso/analysis.py` | První průchod roční energetickou bilancí a přehled scénáře. | Při zobrazení základního výsledku projektu. |
| `eso/questionnaire.py` | Metadata českého dotazníku: popisky, jednotky, výchozí hodnoty a nápovědy. | Při přidávání nebo úpravě otázek v uživatelském rozhraní. |
| `eso/questionnaire_adapter.py` | Validuje odpovědi a převádí je do projektových a technologických vstupů; zachovává původ hodnot. | Při napojování dotazníku na výpočetní modely. |

## 2. Elektřina, fotovoltaika, vítr a baterie

| Modul | Co dělá | Kdy v něm hledat |
|---|---|---|
| `eso/pvgis.py` | Načítá a validuje hodinová data typického meteorologického roku PVGIS. | Při importu počasí a solárních vstupů. |
| `eso/pv.py` | Modeluje výrobu fotovoltaiky pomocí pvlib/PVWatts. | Při výpočtu hodinové výroby FVE. |
| `eso/pv_layout.py` | Rozmísťuje obdélníkové panely na zadané střešní nebo pozemní rovině. Jde o geometrický screening, ne statický ani požárně-bezpečnostní návrh. | Při odhadu počtu panelů a instalovaného výkonu. |
| `eso/pv_electrical.py` | Kontroluje kompatibilitu panelových stringů a MPPT vstupů střídače podle zadaných datasheetových hodnot. | Při kontrole Voc/Vmp, proudu a rozsahu MPPT. |
| `eso/pv_dc_diversion.py` | Rozděluje dostupný výkon společné DC sběrnice mezi DC topnou větev a střídač; hlídá napětí, proud, výkon a účinnosti. | Při návrhu přímého využití DC přebytků pro topení. |
| `eso/wind.py` | Vypočítává výrobu větrné elektrárny z časové řady větru a výkonové křivky. | Při modelování větrného zdroje. |
| `eso/storage.py` | Základní model elektrické baterie a její provozní limity. | Při modelování kapacity, SOC a výkonu baterie. |
| `eso/advanced_storage.py` | Rozšířené předběžné modely a dimenzování akumulace: chemické presety, pískové a vodní úložiště. | Při orientačním dimenzování různých typů akumulace; katalogové hodnoty je nutné ověřit. |
| `eso/battery_aging.py` | Screening kalendářního a cyklického stárnutí baterie s explicitními vstupními koeficienty. | Při odhadu poklesu kapacity, pokud jsou k dispozici zdrojové koeficienty. |
| `eso/battery_lifecycle.py` | Teplotně závislý provoz a empirický model životního cyklu baterie, včetně výkonového omezení a ztrát. | Při fyzikálním replay baterie v ročním dispatch. |
| `eso/energy_balance.py` | Nezávislá bilance elektrických a tepelných toků v architekturách pískové akumulace. | Při kontrole, zda energie nevzniká nebo nemizí v systémové hranici. |

## 3. Tepelná fyzika, voda a výměníky

| Modul | Co dělá | Kdy v něm hledat |
|---|---|---|
| `eso/thermal.py` | Základní tepelné výpočty a modely zdrojů/spotřebičů tepla. | Při obecných tepelných vztazích. |
| `eso/thermal_insulation.py` | Výpočty tepelných odporů a ztrát přes izolační vrstvy. | Při návrhu izolace a prostupu tepla. |
| `eso/thermal_plant.py` | Model tepelného zdroje a jeho provozního chování v systému. | Při skládání tepelné části energetického systému. |
| `eso/water_tank_design.py` | Geometrické a předběžné návrhové výpočty vodní akumulační nádrže. | Při volbě objemu, rozměrů a izolačního řešení. |
| `eso/water_tank_stratified.py` | Časový víceuzlový model teplotní stratifikace vody, vedení, ztrát a promíchávání. | Při simulaci teplotního profilu nádrže v čase. |
| `eso/heat_exchanger.py` | Výpočet výměníku metodou logaritmického středního teplotního rozdílu (LMTD) s omezením koncových teplot. | Při návrhu nebo kontrole výměníku v ustáleném jednofázovém režimu. |
| `eso/heat_exchanger_ntu.py` | Nezávislá kontrola výměníku metodou účinnosti–NTU. | Při křížovém porovnání výpočtu výměníku. |
| `eso/air_properties.py` | Teplotně závislé vlastnosti suchého vzduchu a převod mezi teplotou a měrnou entalpií. | Při výpočtech horkovzdušného okruhu. |
| `eso/fan_performance.py` | Průsečík charakteristiky ventilátoru a tlakové ztráty systému pískového lože. | Při výběru pracovního bodu ventilátoru. |
| `eso/packed_bed_transport.py` | Přenos tepla a proudění v sypaném loži. | Při modelování proudění a přestupu tepla mezi vzduchem a zrnem. |

## 4. Písková tepelná baterie

| Modul | Co dělá | Kdy v něm hledat |
|---|---|---|
| `eso/sand_battery.py` | Základní přechodový 1D uzlový model sypaného lože, vzduchu, přestupu tepla a tlakové ztráty. | Při simulaci nabíjení a vybíjení pískového lože. |
| `eso/sand_properties.py` | Vlastnosti materiálů používané v modelu pískové akumulace. | Při práci s tepelnými vlastnostmi zrn a média. |
| `eso/sand_material_data.py` | Datové podklady a zdrojové hodnoty materiálů. | Při ověřování původu a kvality materiálových dat. |
| `eso/sand_material_catalog.py` | Katalog kandidátních sypkých materiálů s klasifikací důkazů. | Při porovnání dostupných materiálů; chybějící vlastnosti se nesmí domýšlet. |
| `eso/sand_thermal_conductivity.py` | Výpočty nebo korelace tepelné vodivosti sypkého média. | Při modelování efektivní vodivosti lože. |
| `eso/sand_moisture.py` | Vliv vlhkosti na vlastnosti a provoz sypkého média. | Při hodnocení vlhkosti a jejího vlivu na tepelný model. |
| `eso/sand_radial_transient.py` | Radiální přechodové vedení tepla v geometrii úložiště. | Při posuzování radiálního teplotního pole a ztrát. |
| `eso/sand_heating.py` | Modely elektrického horkovzdušného ohřevu, přímého chráněného ohřevu a vestavěných trubek; obsahuje porovnání architektur. | Při porovnání způsobů nabíjení pískové baterie. |
| `eso/sand_air_plant.py` | Spojuje ventilátor, sypané lože a sekundární výměník do jedné simulace. | Při modelování celé vzduchové tepelné cesty. |
| `eso/sand_architecture_balance.py` | Nezávisle přepočítává bilance různých architektur ohřevu a vybíjení písku. | Při ověřování systémové energetické bilance. |
| `eso/sand_safety.py` | Screening bezpečnostních mezí a rizik pískové tepelné baterie. | Při kontrole teplotních a provozních omezení; nejde o certifikaci. |
| `eso/sand_sizing.py` | Výpočty dimenzování pískového úložiště a jeho hlavních parametrů. | Při předběžném návrhu objemu a výkonu. |
| `eso/sand_autodesign.py` | Automaticky generuje předběžné varianty pískové baterie z uživatelských vstupů a katalogových kandidátů. | Při rychlém porovnání návrhových variant. |
| `eso/sand_calibration.py` | Načítá a validuje experimentální CSV data a počítá chyby modelu; chybějící měření nezaměňuje za nulu. | Při přípravě a vyhodnocení fyzického experimentu. |

## 5. Optimalizace, ekonomika a automatické řízení

| Modul | Co dělá | Kdy v něm hledat |
|---|---|---|
| `eso/optimization/__init__.py` | Inicializace balíčku optimalizačních modulů. | Při změně veřejného rozhraní optimalizace. |
| `eso/optimization/electric_heaters.py` | Datový kontrakt a validace banky nezávislých AC/DC topných těles a jejich napojení do uzlů nádrže. | Při definici topných spirál. |
| `eso/optimization/oemof_adapter.py` | Převádí energetický systém do oemof.solph/HiGHS dispatch úlohy a provádí fyzikální replay vybraných komponent. | Při ročním plánování výkonů a toků energie. |
| `eso/optimization/tank_heater_sizing.py` | Předběžně dimenzuje objem vodní nádrže a výkon/počet spirál; umí vypsat proveditelné a Pareto varianty. | Při volbě kombinace nádrže a topných těles. |
| `eso/optimization/water_tank.py` | Integruje víceuzlovou stratifikovanou nádrž do optimalizační úlohy a ověřuje plán fyzikálním replay. | Při optimalizaci nabíjení/vybíjení vrstev nádrže. |
| `eso/energy_economics.py` | Porovnává scénáře pomocí cash-flow, NPV a návratnosti z explicitních vstupů. | Při ekonomickém srovnání variant; nezadává automaticky smyšlené ceny. |
| `eso/automation/__init__.py` | Inicializace balíčku automatizace. | Při rozšiřování rozhraní automatizační vrstvy. |
| `eso/automation/supervisor.py` | Bezpečnostně kontroluje setpoint optimalizátoru vůči čerstvé telemetrii, ručnímu režimu, interlockům, teplotám, rozsahu a rychlosti změny. Neprovádí komunikaci s hardwarem. | Před budoucím předáním požadavku do Loxone/LOGO!/PLC. |

## 6. Hlavní tok dat

1. **Vstupy a dotazník:** uživatel zadá spotřebu, lokalitu, tarify, omezení a technologie. `questionnaire.py` popisuje české otázky a `questionnaire_adapter.py` převádí odpovědi do datových kontraktů.
2. **Počasí a zdroje:** `pvgis.py`, `pv.py` a `wind.py` vytvářejí časové profily výroby. Původ dat a časová osa musí zůstat zachovány.
3. **Komponenty:** baterie, tepelné zdroje, vodní nádrž a písková baterie počítají své stavy a limity.
4. **Optimalizace:** `optimization/oemof_adapter.py` hledá proveditelný chronologický plán. Optimalizační výsledek není automaticky důkazem fyzikální správnosti; kritické modely musí projít fyzikálním replay a bilanční kontrolou.
5. **Ekonomika:** `energy_economics.py` vyhodnocuje cash-flow z explicitních cenových vstupů.
6. **Automatizace:** `automation/supervisor.py` kontroluje časově omezený požadavek a telemetrii. Samotné protokolové adaptéry a zápis do PLC zatím nejsou implementovány.
7. **Uživatelský výstup:** výsledky musí rozlišovat výpočet, odhad, zdrojový údaj a fyzicky ověřené měření.

## 7. Jak přidat nový modul

Při přidání nového `.py` souboru je nutné:

1. Napsat anglický modulový docstring s účelem, fyzikálním rozsahem, hranicí modelu a jednotkami.
2. Používat explicitní jednotky v názvech proměnných nebo datových třídách.
3. Validovat vstupy včetně rozsahu, konečnosti čísel a časové osy.
4. Oddělit elektrickou a tepelnou energii a vyčíslit bilanční reziduum.
5. Přidat testy běžných, hraničních i neplatných vstupů.
6. Vytvořit nebo aktualizovat českou dokumentaci s rovnicemi, vysvětlením vstupů/výstupů, předpoklady a limity.
7. Doplnit tento katalog a odkaz v `README_CS.md`.
8. Ověřit celý CI na konkrétním commitu.

## 8. Důležité upozornění k úplnosti

Tento katalog pokrývá všechny Python soubory v aktuálním adresáři `eso/` na větvi, ze které byl vytvořen. Je to mapa modulů, nikoli tvrzení, že každý modul je plně integrován, laboratorně ověřen nebo připraven ovládat skutečné zařízení. U anglických technických dokumentů jsou české souhrny a odkazy doplňovány postupně; dokumentace nesmí skrýt žádný známý limit modelu.
