# Matice CI a vědecké validace

Tento dokument popisuje, co jednotlivé běhy GitHub Actions skutečně ověřují.
Zelené CI je důkazem softwarové a numerické konzistence v daném testu; samo
o sobě není důkazem shody fyzického zařízení s modelem.

## Přehled běhů

| Workflow | Kdy běží | Co ověřuje | Co neprokazuje |
|---|---|---|---|
| `CI` | Každý pull request, push do `main`, ruční spuštění | Testy na Pythonu 3.11–3.13, Windows smoke, kompilaci modulů, lint, sestavení balíčku, spuštění samostatného `.exe` bez `PYTHONPATH` a vynucenou minimální 80% coverage pro `eso` a `app` | Neověřuje samostatně všechny fyzikální parametry konkrétního výrobku |
| `Scientific and physics validation` | Jakákoli změna v `eso/**`, `integrations/**`, `tests/**`, `scripts/**`, `main`, každý týden | Celou regresní sadu, nezávislé referenční vlastnosti CoolProp, fyzikální invarianty, konvergenci vodní nádrže a pískového modelu | Nenahrazuje laboratorní měření písku, průtoků, tlakových ztrát ani teplot |
| `Optional optimization engine validation` | Změny v `eso/**`, `integrations/oemof/**`, `tests/**`, `main`, každý týden, ručně | oemof.solph + HiGHS, 8760 hodin, vazbu elektřiny a tepla, bateriový MILP dispatch s fyzikálním replay stárnutí, víceuzlový vodní zásobník a libovolný počet AC/DC topných těles v jednotlivých uzlech; stratifikace, teplotní limity, společný nabíjecí limit, zákaz souběžného nabíjení/vybíjení, UA ztráty, hodinové tarify, oddělené AC a DC-PV sběrnice a fyzikální replay; analytické optimum a bilanční rezidua | Není to ještě kompletní optimalizátor domácnosti; profily a bateriové parametry v akceptačním testu jsou syntetické, nikoli produktově validované |
| `Optional SAM PySAM reference engine` | Změny v `eso/pv*.py`, `eso/battery*.py`, integračních a odpovídajících testovacích souborech, měsíčně, ručně | Nezávislé srovnání PVWatts/pvlib a bateriových trajektorií pomocí SAM/PySAM | Nepředstavuje automatickou validaci každého panelu nebo baterie |
| `Optional BREOS smoke test` | Změny BREOS integračních souborů, ručně | Zda lze volitelnou knihovnu nainstalovat a spustit její offline smoke test | Není součástí produkčního výpočtu |
| `Windows packaging spike` | Ručně a při změnách vybraných packaging souborů na vývojové větvi | Experimentální PySide6/PyInstaller balení | Není náhradou za kompletní instalační a aktualizační test finální aplikace |


## Nové nezávislé fyzikální invarianty

Soubor `tests/test_physics_invariants.py` kontroluje několik fyzikálních vztahů
nezávisle na bilančních reziduích vypočítaných samotným modelem:

- **Tepelné čerpadlo:** první zákon termodynamiky
  `Q_out = W_electric + Q_ambient`, omezení tepelného výkonu a konzistenci COP.
- **Vítr:** výkon zkušební výkonové křivky nesmí při známém průměru rotoru
  překročit Betzův limit pro explicitně zadanou hustotu vzduchu.
- **Elektrická baterie:** změna energie rekonstruovaná z SOC musí souhlasit
  s nabíjecí a vybíjecí energií po započtení účinností.
- **Vodní nádrž:** rovnoměrné ochlazování bez stratifikace se při zjemňování
  časového kroku musí blížit analytickému exponenciálnímu řešení.

Jde o kontrolu matematických invariantů a chování implementace, nikoli o
ověření skutečné výkonové křivky větrníku nebo konkrétního výrobku.

**Carnotova kontrola TČ zatím není aktivní:** aktuální screeningový model
nepřijímá výstupní teplotu topné vody ani teplotní rozdíl na výměnících.
Bez těchto vstupů by test Carnotova limitu předstíral přesnost, kterou model
nemá. Je nutné nejprve rozšířit datový kontrakt TČ o zdrojovou a výstupní
teplotu a výrobní mapy výkonu/COP.


## Zvolený optimalizační engine

Pro první samostatný CI integrační test je vybrán `oemof.solph==0.6.7`
a `highspy==1.16.1` (HiGHS). Obě závislosti jsou ve volitelném extra
`optimization`; neinstalují se do běžného runtime.

Důvody:
- oemof.solph 0.6.7 má MIT licenční výraz a podporuje Python 3.11+;
- oficiální dokumentace verze 0.6.7 popisuje hodinové časové indexy, bilanční
  sběrnice, zdroje, spotřeby, konvertory a úložiště;
- nezávislý technický audit ověřil 8760hodinový LP běh s HiGHS;
- PyPSA by představovalo druhé konkurenční optimalizační jádro s výrazně
  širším závislostním stromem. Neinstalujeme obě jádra současně.

Oemof zatím není produkční backend ESO. Nejdříve musí vzniknout stabilní
adapter, ověření jednotek, validace vstupních časových řad, přehrání
optimalizovaného plánu ve fyzikálních modelech ESO a porovnání s heuristickým
dispečinkem. Písková baterie se do LP smí předávat pouze jako agregovaný
surrogate; detailní fyzika zůstává ve vlastním modelu.

## Rozdělení fyzikálních kontrol

- **Fotovoltaika:** pvlib/SAM reference, PVGIS časové řady, geometrie panelů,
  stringy, napětí a proudy.
- **Vítr:** výkonová křivka, výškový profil a regresní testy vlastního modelu.
  windpowerlib zatím není runtime závislostí.
- **Elektrická baterie:** SOC, výkonové limity, účinnost, degradace a životní
  cyklus; SAM je nezávislý referenční engine.
- **Vodní akumulace:** geometrické UA, víceuzlová stratifikace, stabilita,
  bilanční rezidua a srovnání stacionárních a dynamických ztrát.
- **Písková akumulace:** entalpie, vedení, proudění, tlakové ztráty,
  vlhkost, bezpečnost a prostorová konvergence. Neznámé materiálové vlastnosti
  nesmí být nahrazovány syntetickými křivkami vydávanými za měření.
- **Tepelná čerpadla a zdroje:** COP mapy, tepelné bilance a vazby mezi
  elektrickou a tepelnou sběrnicí. Konstantní COP v optimalizačním smoke testu
  je pouze testovací parametr.
- **Integrovaná soustava:** časová konzistence, jednotky, bilanční rezidua,
  limity připojení, import/export a následné fyzikální přehrání plánu.

## Proč nepřidáváme všechny knihovny do každého CI běhu

1. Základní CI musí zůstat rychlé a instalovatelné na běžném vývojovém stroji.
2. Volitelné výpočetní enginy se instalují jen ve specializovaných jobech.
3. Jeden účel má mít jedno produkční výpočetní jádro; další knihovny slouží
   jako reference nebo validační nástroj.
4. Těžké nástroje jako Modelica Buildings a TESPy se nejprve použijí pro
   nezávislé referenční scénáře, ne jako bezpodmínečné runtime závislosti.
5. windpowerlib zůstává kandidátem k porovnání; kvůli dlouhé době bez releasu
   se zatím nepřidává do povinného CI.

## Zdroje

- [oemof.solph 0.6.7 – PyPI](https://pypi.org/project/oemof.solph/0.6.7/)
- [oemof.solph 0.6.7 – základní koncepty energetické soustavy](https://oemof-solph.readthedocs.io/en/v0.6.7/basic_concepts/energy_system.html)
- [oemof.solph 0.6.7 – domácí FVE a baterie, výukový příklad](https://oemof-solph.readthedocs.io/en/v0.6.7/introductory_tutorials/home_pv_battery_system.html)
- [CoolProp 8.1.0 – PyPI](https://pypi.org/project/CoolProp/8.1.0/)
- [pvlib 0.16.1 – PyPI](https://pypi.org/project/pvlib/0.16.1/)
- [PyPSA 1.4.0 – PyPI](https://pypi.org/project/pypsa/1.4.0/)


## První bateriová integrace do optimalizátoru

Od prosince 2026 specializovaný workflow ověřuje také produkční rozhraní
`eso.optimization.oemof_adapter` pro elektrickou baterii:

- 8760hodinový MILP dispatch na oemof/HiGHS;
- explicitní SOC a dostupná kapacita v každém kroku;
- oddělené nabíjecí/vybíjecí účinnosti a výkonové limity;
- binární vyloučení současného nabíjení a vybíjení;
- teplotní derating a provozní teplotní limity podle předané křivky;
- iterované propojení s `simulate_battery_lifecycle`, které do plánu vrací
  teplotu, kalendářní/cyklický fade a dostupnou kapacitu;
- nezávislá kontrola fyzického replay, SOC, výkonu a energetické/tepelné bilance.

Testy baterie jsou v `tests/test_oemof_battery_dispatch.py`, vodní nádrže v `tests/test_oemof_water_tank_dispatch.py`. V základním CI se
integrační test s volitelným oemof přeskočí; ve specializovaném workflow se
spouští s instalovaným `.[optimization]`.

### Ověřený běh

[Optional optimization engine validation – run 47653644249](https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47653644249)
pro commit `d27d85178fce6841c702acc623707e4a567d32a3`:

- Python 3.11: PASS, 13 testů včetně ročního bateriového dispatch testu;
- Python 3.13: PASS, 13 testů včetně ročního bateriového dispatch testu;
- Ruff: PASS;
- 8760hodinový sector-coupling smoke: PASS;
- ESO 8760hodinový analytický acceptance test: PASS;
- maximální elektrické bilanční reziduum bateriového dispatch testu: pod
  nastavenou tolerancí (10^{-7}) kWh; tepelné reziduum rovněž pod tolerancí.

Testy ověřují implementaci na syntetickém scénáři. Neověřují konkrétní LFP/NMC
produkt, skutečnou BMS strategii, výrobní teplotní křivku ani garantovanou
životnost.


## Elektrické topné spirály AC/DC ve vodní nádrži

Volitelný optimalizační workflow navíc spouští 8760hodinové testy
`tests/test_electric_heaters_dispatch.py` na Pythonu 3.11 a 3.13:

- samostatná DC-PV sběrnice s výkonovým profilem pro DC topné těleso;
- AC topné těleso na společné AC sběrnici a hodinový tarifní posun;
- více těles s vlastním výkonem, účinností a výškovým uzlem;
- společný tepelný nabíjecí limit a zákaz současného nabíjení/vybíjení;
- fyzikální replay s přímým tepelným vstupem do zvoleného uzlu;
- kontrola AC a DC bilančního uzavření a validace profilů.

AC a DC dostupné FV profily musí být předány jako nepřekrývající se části
výroby. Testy ověřují software a syntetické scénáře, nikoli konkrétní MPPT
regulátor, stringy, topnou spirálu nebo elektroinstalaci. Aktuální LP zachovává
stabilní stratifikaci; detailní konvektivní směšování po lokálním ohřevu spodní
spirálou zůstává otevřeným rozšířením fyzikálního modelu.
