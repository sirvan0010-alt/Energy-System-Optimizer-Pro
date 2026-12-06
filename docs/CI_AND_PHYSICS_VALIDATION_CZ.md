# CI a fyzikální validace – strategie projektu

**Stav:** rozšířená automatická kontrola v PR; fyzikální validace zůstává postupná a závislá na referenčních datech. Minimální podporovaná verze Pythonu je 3.11, protože projekt používá pvlib 0.16.1, který Python 3.10 nepodporuje.

## Proč nestačí jeden CI běh

Běžné unit testy ověřují chování implementace. Samy o sobě nedokazují, že použitá korelace, materiálová vlastnost nebo fyzikální model odpovídají skutečnému zařízení. Proto jsou oddělené čtyři úrovně:

1. **Software CI:** instalace, testy, lint, sestavení balíčku a běh na více verzích Pythonu a operačních systémech.
2. **Fyzikální invarianty:** zachování energie, hmotnosti, jednotek, mezí, monotonicity a numerické stability.
3. **Nezávislé referenční výpočty:** porovnání s jinou implementací nebo publikovaným zdrojem se známým rozsahem platnosti.
4. **Fyzická validace:** měření konkrétního výrobku, nádrže, materiálu či lokality. CI ji nemůže nahradit.

## Aktuální automatické běhy

| Workflow | Účel | Spuštění |
|---|---|---|
| CI | Kompletní testy na Python 3.11, 3.12, 3.13 a Windows; lint, konvergence písku, pokrytí a build | Push, PR, ručně |
| Scientific and physics validation | CoolProp reference, fyzikální regresní sada, konvergence písku | Změny fyzikálních modulů, týdně, ručně |
| Optional SAM PySAM | Nezávislý nativní výpočet NREL SSC pro PV a baterie; porovnání se stejnými profily | Samostatný workflow, relevantní změny, plánovaně |
| Optional BREOS | Experimentální integrační smoke test | Samostatný volitelný běh |
| Windows packaging | Samostatné sestavení a spuštění balíčku | Hlavní CI |

## Fyzikální pokrytí a externí reference

| Technologie / jev | Aktuální testy a reference | Co ještě chybí |
|---|---|---|
| FVE | pvlib, PVGIS, geometrické a elektrické kontroly; NREL SAM/PVWatts jako druhý engine | Benchmark více klimatických lokalit, stínění, bifacialita, detailní ztráty a měřená elektrárna |
| Vítr | Výkonová křivka, interpolace, výška, dostupnost a energetické součty | windpowerlib jako nezávislé porovnání; validovaná lokalitní data a turbulence |
| Elektrická baterie | SOC, limity, bilance, degradace; PySAM/SSC diagnostické porovnání | Nezávislé produktové parametry, více C-rate, teplot a SOC oken; měření |
| Vodní akumulace | Stratifikace, vedení, inverzní míchání, izolace a bilance; CoolProp kontrola screeningových vlastností vody | Teplotně závislé vlastnosti vody v dynamickém modelu, hydraulické porty, výměník a měření |
| Písková akumulace | Vedení, entalpie, vlhkost, tlakové ztráty, radiální/axiální modely, bezpečnost a konvergenční studie | Měřené cp(T), lambda(T), efektivní vodivost lože, vlhkost, tlaková ztráta a kalibrace konkrétní šarže |
| Výměníky | Nezávislé LMTD a epsilon-NTU výpočty, energetické reziduum | Srovnání s TESPy/Modelica a skutečnými výkonovými daty |
| Tepelná čerpadla a zdroje tepla | Kontrola energetické bilance a explicitní COP vstupy | Výrobní mapy výkon/COP, odmrazování, částečné zatížení a nezávislý cyklový model |
| Budova a HVAC | Základní tepelné a systémové moduly | Referenční dynamická simulace Modelica Buildings / EnergyPlus a kalibrace na spotřebu |
| Paliva a kotle | Oddělená palivová a užitečná tepelná energie | Palivové vlastnosti a účinnostní křivky konkrétních zařízení |
| Orchestrace 8760 h | Časové profily a dílčí systémové testy | Integrované referenční scénáře s kontrolou importu/exportu, SOC, tepla, komfortu a bilance za každý krok |

## Vybrané externí knihovny

- **CoolProp 8.1.0 (MIT):** přidáno do volitelné skupiny `validation`. Nezávislá reference pro vlastnosti vody a vzduchu. Není automaticky používána v runtime výpočtu.
- **NREL SAM / PySAM 8.0.0:** zůstává odděleným integračním enginem pro porovnání PV a baterií. Není povinnou závislostí aplikace.
- **oemof.solph:** kandidát pro optimalizační jádro LP/MILP. Neinstalovat do hlavní aplikace, dokud nebude hotový adapter a srovnávací scénáře.
- **Modelica Buildings:** referenční dynamické modely budov, HVAC a zásobníků. Vyžaduje samostatné Modelica prostředí; není to běžná Python závislost.
- **windpowerlib:** kandidát pro nezávislé porovnání větrné výroby. Nejdříve se musí připravit stejné vstupní časové řady a výrobní křivky.

Nedoplňujeme současně PyPSA a oemof.solph jako dvě konkurenční optimalizační jádra. Výběr optimalizátoru proběhne podle benchmarku a integrace s naším datovým kontraktem.

## Provozní efektivita CI

- Feature větve s otevřeným PR spouštějí kontrolu přes událost `pull_request`; push workflow je omezen na `main`, aby se stejný commit netestoval dvakrát.
- Dlouhé fyzikální benchmarky běží samostatně při změně relevantních modulů, týdně a ručně.
- Referenční enginy zůstávají volitelné a nejsou instalovány v každém běžném testu.
- Pokrytí kódu se publikuje jako artefakt, zatím bez uměle stanovené minimální hranice.

## Zásady přijímání fyzikálních benchmarků

- Každý benchmark musí uvádět zdroj, verzi, jednotky, okrajové podmínky, rozsah platnosti a toleranci.
- Porovnávat stejné vstupy, časový krok, energetické hranice, účinnosti a počáteční stavy.
- Tolerance musí být stanovena před spuštěním; nesmí se dodatečně upravit jen proto, aby test prošel.
- Kalibrovaná shoda s výstupem jiného modelu není nezávislá validace, pokud jsou jeho výstupy použity jako vstupy kalibrace.
- Syntetické profily ověřují software, nikoli konkrétní klimatickou lokalitu.
- Fyzické vlastnosti konkrétního písku, izolace, baterie, panelu či tepelného čerpadla musí pocházet z měření nebo doloženého produktového zdroje.

## Budoucí rozšíření

1. Přidat Hypothesis testy pro široké domény vstupů a hraniční stavy.
2. Připravit samostatné benchmarky oemof.solph versus náš plánovaný 8760h orchestrátor.
3. Připravit windpowerlib versus ESO na stejných výkonových křivkách.
4. Připravit TESPy/Modelica referenční scénáře pro výměníky, TČ a vodní nádrž.
5. Přidat regresní sadu kompletních ročních scénářů pro tři návrhové varianty.
6. Připojit měřená data a uchovávat benchmark fixtures s původem a verzí.
