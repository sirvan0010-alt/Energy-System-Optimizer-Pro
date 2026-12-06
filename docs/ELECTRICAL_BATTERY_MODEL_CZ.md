# Elektrické baterie – fyzikální model a plán validace

**Stav:** první parametrizovaný model teploty, výkonového deratingu a empirického stárnutí je implementován v `eso/battery_lifecycle.py`. Jde o výpočetní základ, nikoli o validovaný model konkrétního výrobku.

## 1. Hranice modelu a jednotky

Model pracuje na AC svorkách systému a interním DC energetickém stavu baterie:

- požadované nabíjení a dodaná energie při vybíjení: kWh_e na AC straně,
- energie uložená v baterii: kWh na DC straně,
- výkonové limity: kW_e na AC svorkách,
- tepelná kapacita: kWh/K,
- tepelná vodivost do okolí: kW/K,
- teplota: °C; Arrheniova rovnice používá K.

Účinnosti v `BatterySpec` představují souhrnnou účinnost mezi AC svorkami a interním uloženým stavem. Pokud jsou do ní zahrnuty i ztráty měniče, nejsou všechny tyto ztráty teplem článků. Proto je podíl ztrát přeměněný na teplo baterie samostatný parametr `heat_fraction_of_conversion_loss`.

## 2. Energetická bilance

Pro interval:

`E_{ch,DC}=E_{ch,AC}\eta_{ch}`

`E_{dis,DC}=E_{dis,AC}/\eta_{dis}`

`E_{loss}=E_{ch,AC}-E_{ch,DC}+E_{dis,DC}-E_{dis,AC}`

Model vykazuje AC vstup, AC výstup, změnu uložené energie, konverzní ztráty a energii, která se stane nedostupnou následkem degradace kapacity. Reziduum se počítá po každém kroku. Nabíjení a vybíjení ve stejném intervalu je odmítnuto, nikoli skrytě započteno.

## 3. Teplotní model

Používá se jednouzlový model:

`C_{th}\frac{dT}{dt}=P_{heat}-G_{th}(T-T_{amb})`

kde:

- `C_th` je tepelná kapacita bateriového bloku,
- `G_th` je tepelná vodivost mezi blokem a okolím,
- `P_heat` je podíl konverzních ztrát určený jako teplo článků,
- `T_amb` je teplota okolí.

Pro konstantní podmínky během intervalu se používá analytické řešení prvního řádu, nikoli explicitní Eulerova aproximace. Model je energeticky kontrolován samostatným tepelným reziduem.

## 4. Výkonový derating podle teploty

`BatteryPowerDeratingCurve` přijímá výrobcem nebo měřením doložené body `(teplota °C, poměr výkonu 0…1)`. Mezi body se používá lineární interpolace.

- Mimo rozsah křivky se neextrapoluje: povolený výkon je nulový a stav je `OUTSIDE_DERATING_CURVE`.
- Mimo provozní teplotní limity je povolený výkon nulový a stav je `TEMPERATURE_LIMIT`.
- Tyto softwarové limity nenahrazují BMS, stykače, pojistky ani hardwarové ochrany výrobce.

## 5. Empirický model degradace

### Cyklické stárnutí

Ekvivalentní plné cykly jsou definovány vůči nominální kapacitě na začátku životnosti:

`EFC= (E_{ch,DC}+E_{dis,DC})/(2C_{nom})`

Cyklický příspěvek kapacitního úbytku používá uživatelsky zadanou míru na EFC a výkonovou závislost přes referenční C-rate:

`\Delta C_{cycle}=C_{avail} k_{cycle} EFC (C_{rate}/C_{rate,ref})^p`

### Kalendářní stárnutí

Kalendářní příspěvek používá referenční denní míru a Arrheniův teplotní faktor:

`f_T=\exp[-E_a/R(1/T-1/T_{ref})]`

`\Delta C_{calendar}=C_{avail} k_{calendar,ref}(\Delta t/24h)f_T`

Koeficienty `k_cycle`, `k_calendar`, aktivační energie, referenční C-rate a exponent musí pocházet z dat konkrétního článku nebo z kalibračních testů. Nejsou nastaveny univerzální hodnoty pro LFP, NMC ani jiné chemie.

Po úbytku kapacity se uložená energie proporcionálně zmenší tak, aby se zachovalo SOC; tato energie je explicitně vykázána jako `aging_energy_unavailable_kwh`. Po dosažení uživatelem zadaného konce životnosti se další nabíjení a vybíjení zablokuje.

## 6. Co model zatím neumí

- elektrochemický ekvivalentní obvod, napětí článku a proudové limity v závislosti na SOC,
- oddělené DC/DC a DC/AC ztráty měniče,
- SOC-dependentní účinnost a nabíjecí akceptaci,
- vnitřní odpor jako funkci SOC, teploty a SOH,
- víceuzlovou tepelnou síť článků/modulů a chlazení,
- rozdíly mezi články, balancování a lokální hot-spots,
- chemicky specifický nelineární model cyklické degradace podle DoD, C-rate, teploty a SOC,
- predikci záruky nebo certifikaci životnosti.

Proto jde o transparentní semi-empirický model, který musí být parametrizován a validován pro konkrétní baterii. Není dovoleno interpretovat ilustrativní preset jako výrobní datasheet.

## 7. Automatické testy

Testy v `tests/test_battery_lifecycle.py` pokrývají:

- AC/DC energetickou bilanci,
- interpolaci teplotního deratingu a zákaz extrapolace,
- tepelnou odezvu a tepelnou bilanci,
- cyklickou a kalendářní degradaci,
- Arrheniovu teplotní závislost,
- odmítnutí současného nabíjení/vybíjení a neplatných časových řad.

## 8. Další kroky bodu 2

1. Přidat výrobní datový formát pro výkon/účinnost/teplotu/C-rate/SOC a uchovávat zdroj, verzi a nejistotu.
2. Získat nezávislé datasheetové parametry konkrétních stacionárních LFP a NMC systémů; nepřebírat ilustrativní hodnoty.
3. Porovnat ESO s PySAM/SAM a BREOS na stejných profilech, hranicích a parametrech, bez kalibrace ESO na výstup referenčního enginu.
4. Rozšířit dispatch `simulate_hybrid` o volitelný stav teploty a SOH a zachovat kompatibilitu současného zjednodušeného modelu.
5. Přidat náklady výměny, zbytkovou hodnotu, servis, degradaci a životní cyklus (NPV/LCOS) až po ověření energetického modelu.

## 9. Bezpečnost a interpretace

Model je plánovací simulace. BMS a certifikované lokální ochrany musí samostatně hlídat napětí, proud, teplotu, izolační stav, zkrat, přebití, hluboké vybití a požární bezpečnost. Výstup optimalizátoru nesmí přímo přebít limity BMS ani bezpečnostní logiku zařízení.


## 10. Aktuální automatické ověření

CI [47587129389](https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47587129389) ověřilo kódový commit `718ee07670e4a352c73c389da6085d7440555547`:

- 219 testů PASS (5 varování od závislostí).
- Písková prostorová konvergence PASS.
- Písková víceparametrová matice PASS.
- Ruff lint PASS.

Po tomto kódovém commitu následovaly pouze dokumentační aktualizace. Úspěšné CI potvrzuje chování implementace a regresní testy, nikoli fyzikální validaci konkrétního bateriového produktu.


## 11. Integrace s roční optimalizací ESO

Od integrační vrstvy `eso.optimization.oemof_adapter` lze předat baterii přes `DispatchInput.battery`. Povinné vstupy jsou:

- existující `BatterySpec`: nominální kapacita, nabíjecí/vybíjecí výkon, účinnosti, SOC min/max a počáteční SOC;
- `BatteryThermalSpec`: tepelná kapacita, tepelná vazba na okolí, podíl ztrát měněný na teplo a provozní teplotní meze;
- `BatteryAgeingSpec`: cyklické a kalendářní stárnutí, Arrheniova aktivační energie, referenční C-rate a mez konce životnosti;
- `BatteryPowerDeratingCurve`: explicitní body výkonu podle teploty;
- hodinový profil okolní teploty a počáteční teplota baterie;
- `wear_cost_per_kwh_dc`: uživatelem zadaná cena opotřebení na kWh DC průtoku.

Nejsou doplněny univerzální hodnoty pro LFP, NMC ani jinou chemii. Parametry bez zdroje musí být označeny jako screeningové a nesmějí být prezentovány jako datasheet.

### Jak je baterie vložena do LP/MILP

- Nabíjení a vybíjení jsou samostatné toky na elektrické sběrnici.
- Stav energie je explicitní proměnná v kWh DC.
- Nabíjení a vybíjení v témže hodinovém intervalu je zakázáno binární proměnnou.
- Nabíjecí a vybíjecí výkon je omezen teplotním deratingem.
- Dolní a horní mez uložené energie se v každém kroku odvozuje od dostupné kapacity a SOC min/max.
- Účinnosti se uplatňují odděleně: přírůstek uložené energie při nabíjení a úbytek při vybíjení.
- Kapacitní fade se v bilanční rovnici aplikuje po nabíjení/vybíjení, stejně jako v modelu životního cyklu.
- Cena opotřebení je samostatný explicitní náklad na DC průtok. Neodvozuje se automaticky z koeficientů degradace, protože ekonomická cena výměny, záruky a zbytkové hodnoty musí být samostatně zadána.

### Iterační fyzikální vazba

Teplota a cyklická degradace závisejí na optimalizovaném průtoku. Proto se řešení iterativně propojuje s `simulate_battery_lifecycle`:

1. počáteční teplotní a kapacitní profil se vypočítá z okolní teploty bez průtoku;
2. oemof/HiGHS vypočítá nabíjecí a vybíjecí plán;
3. plán se přehraje fyzikálním modelem životního cyklu;
4. z replay se aktualizuje teplotní výkonový limit, dostupná kapacita a fade v jednotlivých hodinách;
5. optimalizace se opakuje, dokud požadavky, SOC a profily odpovídají fyzikálnímu replay v nastavené toleranci.

Při nedosažení konvergence adaptér vrátí chybu a nepředá neověřený plán jako platný. V rámci jedné hodinové periody se pro výkon používá konzervativnější z limitu na začátku a konci intervalu; pokud koncová teplota opustí provozní rozsah nebo rozsah křivky, výkon pro tento interval je v dalším průchodu zakázán.

### Výstupy

Výsledek dispatch obsahuje hodinové profily nabíjení, vybíjení, SOC, uložené energie, dostupné kapacity, SOH, teploty, deratingu, kapacitního fade, konverzních ztrát a EFC. Dále vrací maximální energetické a tepelné reziduum baterie a počet iterací.

### Omezení a interpretace

- Model je jedno-teplotní uzlový a empirický; nenahrazuje elektrochemický model ani BMS.
- Hodinové vstupy jsou vyžadovány; kratší dynamika a rychlé tepelné špičky nejsou rozlišeny.
- Degradace je v LP řešena iterovaným lineárním profilem z fyzikálního replay, nikoli plně nelineární elektrochemií.
- `wear_cost_per_kwh_dc` je ekonomický předpoklad uživatele, nikoli fyzikální konstanta.
- Aktuální implementace neoptimalizuje kapacitu baterie ani její CAPEX; řeší dispatch již zadaného zařízení.
- Zatím není vynucen koncový SOC na konci ročního horizontu. Výsledek proto může na konci roku skončit na minimálním SOC; pro ekonomické porovnání je nutné doplnit explicitní koncový stav nebo rolling-horizon strategii.
- Výstup nesmí řídit skutečný BMS. Bezpečnostní limity a ochrany zařízení mají vždy přednost.

Automatické ověření této vazby je v `tests/test_oemof_battery_dispatch.py` a běží v samostatném optimalizačním CI pro Python 3.11 a 3.13. oemof pracuje s hranicemi intervalů, proto adapter převádí N vstupních hodinových začátků na N+1 časových hranic; uživatelský výstup si zachovává původních N časových značek intervalů.
