# Energy System Optimizer Pro – český přehled

**Otevřený, na výrobci nezávislý nástroj pro návrh a optimalizaci energetických
systémů domů, chat, dílen a menších provozů.**

Tento soubor je českým vstupním bodem do dokumentace. Zdrojový kód,
názvy tříd, funkcí, proměnných a programátorské identifikátory zůstávají
v angličtině. Vysvětlení, technické popisy, návody a uživatelské rozhraní
chceme postupně sjednotit do češtiny.

## Co má program řešit

Uživatel bude moci popsat nemovitost, spotřebu a omezení a zvolit technologie,
které se mají vyhodnotit. Program nebude vnucovat jednu značku ani pevnou
sestavu zařízení. Má umožnit porovnat technicky proveditelné varianty
z hlediska investice, provozních nákladů, soběstačnosti, odolnosti a využití
obnovitelných zdrojů.

Plánované oblasti:
- fotovoltaika a další lokální výroba elektřiny;
- malé větrné elektrárny a mikrohydro tam, kde existuje skutečný zdroj;
- elektrické baterie včetně LFP a dalších chemických systémů s doloženými daty;
- akumulace tepla ve vodě, stavební hmotě a písku;
- tepelná čerpadla, elektrické a další povolené zdroje tepla;
- elektromobilita a řízené nabíjení;
- automatizace domu a energetický management – například Home Assistant,
  Loxone, Siemens LOGO!/PLC, Modbus a MQTT.

Mimo rozsah projektu zůstávají vodík, kotle na topný olej, solární termické
kolektory a kogenerace včetně bioplynové.

## Zásady výpočtů

1. Každá technologie je volitelná a její omezení určuje uživatel.
2. Výpočty musí být vysvětlitelné a uvádět použité předpoklady.
3. Naměřená data, údaje výrobců, odhady a výchozí předpoklady musí být
   zřetelně odděleny.
4. Simulace má respektovat počasí, časový průběh spotřeby, účinnost,
   ztráty, degradaci a provozní limity.
5. Optimalizace nesmí nahrazovat certifikované ochrany, místní regulátory
   ani odborný návrh zařízení.
6. Program má být distribuován jako hotová bezplatná aplikace pro Windows,
   bez nutnosti ruční instalace Pythonu a vývojových závislostí.

## Aktuální stav

Projekt je ve fázi raného vývoje a experimentálních simulací. Obsahuje
výpočetní části pro fotovoltaiku, vítr, baterie, vodní akumulaci, pískovou
akumulaci, tepelné zdroje a integrovaný dispečink. Některé části jsou pouze
knihovní prototypy a nejsou zatím propojené s hlavním konfigurátorem.

Model pískového lože je technický screeningový model. Jeho energetická
bilance a numerické regresní testy samy o sobě nedokazují fyzikální přesnost.
Experimentální validace na skutečném zařízení zůstává otevřená.

## Česká dokumentace pískové baterie

- [Technický popis modelu pískové baterie](docs/SAND_BATTERY_MODEL_CS.md)
- [Tepelné vlastnosti písku a rešerše zdrojů](docs/SAND_BATTERY_PROPERTY_DATA_REVIEW_CS.md)
- [Architektury ohřevu a přenosu tepla](docs/SAND_BATTERY_HEATING_ARCHITECTURES_CS.md)
- [Prostorová konvergence a přesnost teplotního profilu](docs/SAND_BATTERY_GRID_CONVERGENCE_CS.md)
- [Ověřování a validační plán](docs/SAND_BATTERY_VALIDATION_CS.md)

## Hlavní projektová dokumentace

- [Průvodce všemi zdrojovými moduly ESO](docs/PRUVODCE_MODULY_CZ.md) – české vysvětlení všech Python modulů v adresáři eso/
- [Závazný standard české dokumentace](docs/STANDARD_DOKUMENTACE_CZ.md) – pravidla pro nové moduly, fyziku, jednotky, testy a důkazy
- [Kompletní plán dokončení celého energetického systému](docs/MASTER_IMPLEMENTATION_ROADMAP_CZ.md
- [Integrovaný dispatch – realizační plán](docs/INTEGROVANY_DISPATCH_PLAN_CZ.md))
- [Napojení optimalizátoru na Loxone, Siemens LOGO! a PLC](docs/AUTOMATION_INTEGRATION_CZ.md)
- [Stratifikovaná vodní akumulační nádrž – fyzikální model](docs/STRATIFIED_WATER_TANK_MODEL_CZ.md)
- [Napojení vodní nádrže na optimalizovaný 8760h dispatch](docs/WATER_TANK_OPTIMIZATION_CZ.md)
- [Elektrické spirály AC/DC ve vodní nádrži](docs/ELECTRIC_WATER_TANK_HEATERS_CZ.md)
- [Rozmístění fotovoltaických panelů](docs/PV_MODULE_LAYOUT_CZ.md)
- [Elektrická kontrola FV stringů a střídače](docs/PV_STRING_INVERTER_CHECK_CZ.md)
- [Screening degradace elektrické baterie](docs/BATTERY_AGING_MODEL_CZ.md)
- [Návrh izolace vodní akumulační nádrže](docs/WATER_TANK_INSULATION_DESIGN_CZ.md)
- [Matice CI a vědecké validace](docs/CI_VALIDATION_MATRIX_CZ.md)
- [Rozdělení DC výkonu FVE mezi topnou větev a střídač](docs/PV_DC_DIVERSION_CZ.md)
- [Předběžné dimenzování vodní nádrže a spirál](docs/WATER_TANK_HEATER_SIZING_CZ.md)
- [Ekonomické porovnání tří energetických variant](docs/ENERGY_SCENARIO_ECONOMICS_CZ.md)

Anglické technické dokumenty zůstávají zachovány jako zdrojový podklad pro vývojáře a externí nástroje. Pro studium a běžné používání projektu je hlavním vstupem česká dokumentace. Každý nový významný modul musí být popsán česky podle dokumentačního standardu. Kde zatím existuje pouze anglický technický podklad, průvodce modulů výslovně ukazuje jeho účel a známý stav dokumentace.
- [Produktová vize](docs/PRODUCT_VISION.md)
- [Plán vývoje](docs/ROADMAP.md)
- [Architektura aplikace](docs/ARCHITECTURE.md)
- [Distribuce pro Windows](docs/DISTRIBUTION.md)

## Vývoj a testování

Vývojářský prototyp používá Python. Základní příkazy:

```bash
pip install -e ".[dev]"
pytest
streamlit run app/Home.py
```

Volitelná vědecká validace a optimalizační engine:

```bash
pip install -e ".[dev,validation]"
pip install -e ".[dev,optimization]"
```

Tyto příkazy jsou určeny pro vývojáře. Cílem finální verze je uživatelská
instalace bez ruční instalace Pythonu a dalších knihoven.

## Licence

MIT. Podrobnosti jsou v souboru [LICENSE](LICENSE).

## Upozornění

Program slouží k předběžným výpočtům a vzdělávání. Nenahrazuje výpočet
tepelné ztráty budovy, elektroprojekt, požární posouzení, statiku,
schválení připojení k síti, odborný návrh ochranných prvků ani uvedení
zařízení do provozu kvalifikovanou osobou.
