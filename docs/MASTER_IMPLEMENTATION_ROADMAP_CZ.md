# Hlavní plán dokončení Energy System Optimizer Pro

**Datum revize:** 6. 12. 2026  
**Pracovní větev:** `feat/sand-battery-completion-plan`  
**Navazující PR:** [#9](https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/pull/9)  
**Zásada:** navazovat na existující moduly, nevytvářet paralelní simulátory stejné technologie.

## 0. Stav navazující etapy – vodní nádrž, DC FVE a ekonomika

V této etapě jsou doplněny následující výpočetní základy:

- **Fyzika nádrže:** možnost jemnějšího časového rozlišení gravitačního promíchávání uvnitř vstupního intervalu; bilanční testy a srovnání hrubého a jemnějšího kroku.
- **DC FVE:** samostatný model rozdělení společného DC výkonu mezi topnou DC/DC větev a střídač, včetně limitu proudu, napětí a výkonu, účinností, omezeného výkonu a bilanční kontroly.
- **Řízení:** existující hodinová cena sítě a oddělené AC/DC sběrnice zůstávají rozhraním pro nízký/vysoký tarif a přebytky; nové rozhraní nepřekrývá DC a AC výrobu.
- **Dimenzování:** předběžný výpočet potřebného objemu vody a příkonu spirál z explicitní tepelné potřeby a nabíjecího okna.
- **Ekonomika:** porovnání tří uživatelsky zadaných variant pomocí NPV, jednoduché a diskontované návratnosti, výměn zařízení a zůstatkové hodnoty.

Tyto funkce jsou výpočetní základy a screening. Neznamenají automatické dimenzování konkrétního výrobku, CFD validaci, elektroprojekt ani zaručenou návratnost. Pro reálný návrh jsou nutné produktové datasheety, měření, hydraulické a elektrické kontroly a citlivostní analýza.

## 1. Konečný cíl

Vytvořit český, modulární a zdrojově dohledatelný návrhový a optimalizační nástroj pro energetiku domu, chaty, dílny a menší provozovny. Uživatel zadá lokalitu, spotřebu, tepelné potřeby, dostupný prostor, stávající zařízení, rozpočet, tarify a provozní cíle. Program navrhne technicky možné varianty, provede chronologickou simulaci a vysvětlí výsledek včetně omezení a nejistot.

Výstupem nebudou pouze roční součty. Základem bude hodinový model 8760 kroků (později volitelně 15minutový) a pro vybrané technologie detailnější fyzikální model. U každé varianty bude odděleno:
- elektrická energie a výkon: kWh_e, kW_e;
- užitečné teplo: kWh_th, kW_th;
- palivo a jeho energetická báze (LHV/HHV);
- energie odebraná z okolí tepelným čerpadlem;
- ztráty, pomocná spotřeba, export, omezení výkonu a neuspokojená poptávka.

Program musí rozlišovat technickou proveditelnost, screening, doložená produktová data, laboratorní měření a fyzicky validovaný model. Zelené CI samo o sobě neprokazuje správnost skutečného zařízení.

## 2. Rozsah a závazná vyloučení

### Technologie v rozsahu
- Fotovoltaické panely, střídače, DC/AC zapojení, bateriová úložiště.
- Větrné elektrárny a jejich výkonové křivky; mikro-vodní zdroj pouze při doloženém průtoku a spádu.
- Baterie LFP, NMC a další chemie podle skutečných dat. Li-polymer se nebude vydávat za samostatnou katodovou chemii.
- Akumulační nádrže vody, zásobníky TV, topné buffery a stratifikované nádrže.
- Písková a další sypká vysokoteplotní tepelná úložiště.
- Tepelná čerpadla vzduch-voda, vzduch-vzduch, země-voda a voda-voda.
- Elektrický kotel a odporový ohřev.
- Více nezávislých AC/DC topných těles ve stratifikované vodní nádrži; DC větev z oddělené části FVE, AC větev z AC sběrnice a sítě, tarifní řízení.
- LPG, zemní plyn a biomasa (kusové dřevo, pelety, štěpka) podle palivových vlastností.
- Budova jako tepelná akumulace, vytápění, chlazení, větrání a rekuperace.
- Elektromobil, nabíjení, řízené nabíjení a V2H/V2G pouze při doložené kompatibilitě vozidla, EVSE a síťových pravidel.
- Řízení a automatizace: Loxone, Siemens LOGO!/PLC, Home Assistant a další systémy přes ověřené Modbus, MQTT, API, CAN nebo bezpotenciálové I/O.
- Síť, záloha, ostrovní provoz, nízký/vysoký tarif, importní/exportní limity a řízení přetoků.

### Výslovně mimo rozsah
- Vodík včetně elektrolyzéru a palivového článku.
- Kotel na topný olej.
- Solární termické kolektory.
- Kogenerační a bioplynové kogenerační jednotky a domácí výroba bioplynu.
- Automatické tvrzení o 100% soběstačnosti na základě roční bilance bez chronologického pokrytí každé hodiny.

Import projektové dokumentace (PDF, IFC, DXF, DWG a podobné) je zatím pouze budoucí návrhový požadavek; není součástí aktuální implementační etapy.

## 3. Základní pravidla architektury

1. Jedna technologie = jedno hlavní výpočetní jádro; další moduly jej volají přes stabilní datový kontrakt.
2. Všechny časové řady mají časové značky, časovou zónu, krok, jednotky a původ dat.
3. Každý parametr katalogu má zdroj, datum, jednotku, kvalitu důkazu a nejistotu.
4. Výrobní datasheet, měření konkrétního kusu/šarže, literatura, oficiální dataset a screeningový odhad jsou různé třídy dat.
5. Nepoužívat smyšlené ceny, výkonové křivky, COP mapy, tepelné vlastnosti ani normové odstupy.
6. Vstupy elektrické a tepelné energie se nesmějí sčítat bez explicitního převodního procesu.
7. Každá komponenta musí mít vstupní a výstupní energetickou bilanci; reziduum se nesmí vypočítat tautologicky ze stejného výstupního stavu.
8. Každý model musí definovat rozsah platnosti korelací, numerickou stabilitu, okrajové podmínky a neřešené jevy.
9. Optimalizátor nesmí navrhnout produkt, který nesplňuje rozměry, elektrické limity, teplotní limity, výkonové limity nebo uživatelské omezení.
10. Výstup musí rozlišovat „geometricky se vejde“, „energeticky vyhovuje“, „elektricky kompatibilní“, „staticky ověřeno“ a „povoleno k realizaci“.

## 4. Devět hlavních pracovních balíků

| Balík | Obsah | Akceptační výstup |
|---|---|---|
| 1. Datová základna a katalogy | Materiály, produkty, datasheety, počasí, tarify, ceny, původ a nejistoty | Validované schéma, žádné neoznačené odhady |
| 2. Fotovoltaika a vítr | Rozmístění panelů, více ploch, stínění, elektrické stringy, střídače, výkonové křivky větru | Geometrické a elektrické kontroly + hodinová výroba |
| 3. Elektrická úložiště | LFP/NMC a další doložené chemie, SOC, výkon, účinnost, teplota, degradace, životnost | Chronologický SOC a oddělené AC/DC bilance |
| 4. Tepelná úložiště | Vodní nádrže, stratifikace, izolace, pískové lože, sypká média, výměníky | Teplotní profily, ztráty, výkon a nezávislá tepelná bilance |
| 5. Zdroje a spotřebiče tepla | TČ s mapami výkonu/COP, elektrický ohřev, LPG, plyn a biomasa | Výkonové mapy, palivové bilance, provozní limity |
| 6. Budova, spotřeba a elektromobil | Elektrické profily, vytápění/chlazení, TV, EV, flexibilita a komfort | Časově sladěné profily a model tepelné setrvačnosti |
| 7. Integrovaný hodinový orchestrátor | PV, vítr, baterie, teplo, zásobníky, síť, tarify, ostrovní režim | 8760h simulace bez dvojího započítání energie |
| 8. Optimalizace a automatizace | Výběr technologií, dimenzování, řízení, Loxone/LOGO/HA, ekonomika a scénáře | Tři srovnatelné varianty a transparentní cílová funkce |
| 9. Validace, UI a vydání | Benchmarky, nejistoty, bezpečnost, reporty, české UI, CI a dokumentace | Reprodukovatelná release sada a známá omezení |

## 5. Podrobný realizační plán

### 5.1 Datová základna a katalogy
- Společný datový kontrakt pro produkt, materiál, výkonovou křivku, mapu, cenu, zdroj a nejistotu.
- Katalog FV panelů, střídačů, baterií, izolací, topných těles, ventilátorů, výměníků, TČ a regulátorů.
- Import CSV/XLSX datasheetových tabulek s validací jednotek; ruční potvrzení zdroje.
- Historie verzí dat, datum platnosti, výrobek/varianta/region.
- Neznámá hodnota zůstává neznámá; nevyplňovat automaticky marketingovým nebo typickým odhadem.

### 5.2 Fotovoltaika a vítr
- PV: produktové rozměry, Pmax, účinnost, gamma Pmax, Voc/Vmp/Isc/Imp, teplotní limity, bifacialita, hmotnost a mechanické limity.
- Rozmístění panelů na více střešních rovinách a pozemních polích; polygonové plochy, překážky, zakázané zóny, odstupy, servisní koridory a řádkové rozestupy.
- Optimalizace počtu panelů, kWp, roční AC výroby, stínění, clippingu, DC/AC poměru a ceny.
- Stringový návrh: Voc při minimální teplotě, Vmp v provozním rozsahu, proudové limity, MPPT, počet paralelních stringů a kompatibilita střídače.
- Zachovat stávající pvlib/PVWatts a PVGIS jako jediný hlavní výpočet výroby; geometrický návrh jej pouze parametrizuje.
- Vítr: zdrojová výkonová křivka, výška měření/náboje, terén, směr, hustota vzduchu, dostupnost, odstávky, turbulence a nejistota. Roční průměr rychlosti není náhradou časové řady.
- Mapa větru je pouze screening; pro návrh malé turbíny vyžadovat lokalitní data a samostatné hlukové, statické a povolovací posouzení.

### 5.3 Elektrická úložiště
- Oddělit články, pack, BMS, měnič a AC/DC systém.
- Modelovat využitelný SOC, nabíjecí/vybíjecí výkon, účinnost, teplotní omezení, pohotovostní spotřebu a vlastní spotřebu.
- Degradace podle teploty, C-rate, hloubky cyklu, kalendářního stárnutí a průběhu SOC; nepoužívat jedinou univerzální životnost.
- Model výměny baterie, zbytkové kapacity, záruky a ekonomiky.
- V2H/V2G pouze tehdy, když jsou známé limity vozidla, EVSE, protokolu a legislativního/síťového režimu.

### 5.4 Vodní a písková tepelná akumulace
- Voda: geometrie, izolace po vrstvách, lambda(T), tepelné mosty, potrubí, víka, podpěry, stratifikace, směšování, výměníky, průtoky a hygienické limity.
- Optimalizace izolace proti ceně, rozměru a roční ztrátě; ceny jen z doložených podkladů.
- Písek a další sypká média: zrnitost, distribuce velikostí, sypná/částicová hustota, cp(T), lambda(T), efektivní lambda lože, vlhkost, sálání, axiální/radiální vedení, přestup do vzduchu a tlaková ztráta.
- Zachovat srovnávací režim konstantního cp a entalpický režim s doloženou křivkou.
- Návrh ohřívače, ventilátoru, tlakové sítě, výměníku a sekundárního okruhu.
- Oddělit elektrický příkon, teplo do média, uloženou entalpii, dodané užitečné teplo, ztráty a pomocnou spotřebu.
- Bez skutečných dat šarže uvést pouze screening; fyzickou kalibraci uzavřít až po laboratorním měření.

### 5.5 Zdroje a spotřebiče tepla
- TČ: mapy výkonu a COP/EER podle venkovní/zdrojové teploty, výstupní vody, průtoku, částečného zatížení a odmrazování.
- Elektrický kotel a odporové topení: příkon, účinnost, regulace a omezení.
- LPG/plyn/biomasa: výhřevnost, vlhkost a kvalita paliva, účinnostní křivka, minimální výkon, start/standby a akumulace.
- Vytápění, TV, chlazení, rekuperace a pomocná čerpadla/ventilátory.
- Zdrojové mapy se interpolují jen uvnitř definovaného rozsahu; mimo rozsah se označí extrapolace nebo výsledek odmítne.

### 5.6 Budova, elektromobil a spotřeba
- Import fakturačních a měřených profilů, rozdělení základní a řízené spotřeby.
- Tepelná ztráta budovy, vnitřní zisky, větrání, akumulace konstrukcí, komfortní limity a počasí.
- Teplá voda: odběrové profily, teplota studené vody, cirkulace a hygienický režim.
- EV: příjezd/odjezd, požadovaná energie, nabíjecí výkon, účinnost, odložené nabíjení a případná obousměrná výměna.
- Scénáře běžný den, víkend, směny, dovolená a mimořádný odběr.

### 5.7 Integrovaný orchestrátor
- Jednotná časová osa, časová zóna, DST, chybějící data a validace.
- Elektrická a tepelná sběrnice odděleně; palivová bilance samostatně.
- Dispatch s prioritami a uživatelsky definovanými omezeními.
- Import/export sítě, limity jističe, tarifní okna, ceny, rezervovaný výkon a ostrovní provoz.
- Bez přenosu energie mezi dny/měsíci bez skutečné fyzické akumulace.
- 8760 hodin jako minimum; následně 15minutový provozní krok a víceleté počasí.
- Výstupní rezidua každé sběrnice a každého úložiště.

### 5.8 Optimalizátor a automatizace
- Uživatelské režimy: automaticky zvážit, preferovat, povinně použít, již instalováno, vyloučit.
- Tři varianty: ekonomická, vyvážená, vysoká autonomie. Rozdíly definovat cílovou funkcí a omezeními, nikoli libovolným násobkem kapacity.
- Optimalizace CAPEX, OPEX, NPV, návratnosti, nákladů na energii, emisí, soběstačnosti, neuspokojené poptávky a odolnosti při výpadku.
- Oddělit tvrdá omezení od preferencí; nemožné zadání musí vrátit důvod.
- Řídicí vrstva: plánovací API, Modbus TCP/RTU, MQTT, Home Assistant, Loxone a Siemens LOGO!/PLC. Nejprve read-only/simulace, následně pouze výslovně povolené řídicí výstupy.
- Nízký/vysoký tarif a dynamické ceny jako vstupy optimalizace; nepředpokládat automaticky dostupnost konkrétního tarifu.

### 5.9 Validace, UI a vydání
- Jednotkové testy, property-based testy, regresní testy, numerická konvergence a nezávislé referenční výpočty.
- Benchmarky PVGIS/pvlib, SAM/PySAM, literární vodní nádrže, materiálové datasheety a pískové experimenty.
- Nezávislé bilanční kontroly a analýza citlivosti nejistých vstupů.
- Hazard register: teplota, tlak, pára, stagnace, přehřátí, požár, baterie, elektrická ochrana a poruchové stavy.
- Český průvodce, jednotky SI, vysvětlení předpokladů, export reportu a reprodukovatelné scénáře.
- Vydání až po zeleném CI a zdokumentování všech neuzavřených fyzických validačních bran.

## 6. Aktuální implementační stav (6. 12. 2026)

### Již existuje
- Python/Streamlit aplikace a česká projektová dokumentace.
- PVGIS TMY parser a archivované podklady pro Prostějov; pvlib/PVWatts hodinový model.
- První geometrické rozmístění FV panelů portrait/landscape.
- Větrná výroba z doložené výkonové křivky.
- Elektrická baterie a LFP/NMC/Li-polymer screening.
- Model cyklické a kalendářní degradace baterie s povinnými zdrojovými koeficienty a teplotním násobitelem; napojen na 8760h oemof/HiGHS dispatch s iterovaným fyzikálním lifecycle replay. Zbývají produktové mapy, koncový SOC/rolling horizon, sizing a víceletá ekonomika.
- Tepelná čerpadla, elektrický kotel, LPG a integrovaný dispatch.
- Písková baterie, materiálové podklady, entalpický uzlový model, proudění vzduchu, tlaková síť, výměník, bezpečnostní a konvergenční testy.
- Jednouzlová vodní nádrž, vícevrstvá válcová izolace, geometrické ztráty bok/víko/dno a první odhad doby ochlazování.
- Elektrická topná tělesa ve vodní nádrži: libovolný počet AC_GRID/DC_PV spirál s individuálním výkonem, účinností a výškovým uzlem; hodinové tarify; samostatná DC sběrnice; fyzikální replay v uzlovém modelu. 8760h testy AC tarifního posunu a DC FVE větve jsou doplněny. DC profil musí být předán jako samostatná, nepřekrývající se alokace výroby; detailní MPPT a bezpečnostní návrh zůstávají mimo tento dispatch.
- Fyzikální model nádrže podporuje jemnější vnitrohodinové podkrokování vedení, ztrát, topného výkonu a vztlakového promíchání. Nestabilní bloky se slučují metodou PAVA, která zachovává energii a vrací stabilní monotónní profil. Detailní proudění kolem spirály a CFD zůstávají mimo model; optimalizační LP zatím používá stabilní hodinový stav.
- Víceuzlový model stratifikace vody je napojen na oemof/HiGHS dispatch: samostatné teplotní stavy vrstev, vedení s identickými numerickými podkroky, UA ztráty, teplotní limity, zákaz souběžného nabíjení/vybíjení a povinný fyzikální replay. 8760h integrační test prošel na Pythonu 3.11 a 3.13; hydraulika a produktová validace zůstávají otevřené.
- Nový PV elektrický kontrolní modul ověřuje teplotně korigované Voc/Vmp, MPPT rozsah, provozní a zkratové proudy a počet paralelních stringů podle zadaných datasheetů.
- DC výkonová větev FVE má samostatný alokační model pro odporový ohřev a střídač. Respektuje pracovní napěťové okno, proudový a výkonový limit DC/DC větve, účinnost převodu a samostatnou účinnost/limit střídače; vykazuje ztráty, omezení výkonu a DC bilanční reziduum.
- PV geometrie umí agregovat více obdélníkových rovin s vlastním sklonem a azimutem; polygonové překážky a skutečné stínění zůstávají dalším krokem.

### Rozpracováno / neuzavřeno
- Reálné katalogové datasheety a produktové ceny.
- PV polygonový layout, překážky, více střešních rovin, stínění, stringy a střídače.
- Integrace DC alokace s kompletní I–V/MPPT regulací konkrétních panelů, regulátorů a střídačů; současný modul pracuje s explicitním výkonem a napětím společné DC sběrnice.
- Stratifikace s hydraulickými vstupy/výstupy, výměníkem, průtoky a potrubními ztrátami.
- Písková materiálová kalibrace konkrétní šarže a úplná nezávislá energetická bilance.
- Produktové teplotní/účinnostní mapy baterie, koncový SOC/rolling horizon, sizing a ekonomika výměny.
- Detailní výkonové mapy TČ, biomasy a palivových zdrojů.
- Model budovy, EV flexibilita, tarify a časově přesná orchestrace.
- Napojení ekonomického porovnání tří variant na výsledky 8760h dispatch, katalogové CAPEX/OPEX, degradaci, výměny, citlivost cen a automatizaci. Základní NPV a návratnost s explicitními vstupy již existují.

## 7. Bezprostřední pořadí realizace

1. Dokončeno: propojení víceuzlové vodní nádrže s 8760h dispatch, fyzikální replay a CI na Pythonu 3.11/3.13. Zbývá nezávislá validace hydrauliky a konkrétní instalace.
2. Opravit a rozšířit geometrii vodní nádrže (plocha vík po izolaci, teplotně závislá lambda, tepelný odpor pláště, mosty).
3. Rozšířit PV elektrický model o souhrnný DC limit všech MPPT, počet MPPT, stringové jištění/kabely a následně vícepolygonové rozmístění.
4. Založit jednotný katalogový datový kontrakt a migrovat stávající katalogy bez ztráty původu dat.
5. Projít pískový model podle devítibodového plánu, auditovat nezávislé bilance a validaci.
6. Doplnit výrobní teplotní/účinnostní mapy baterie, koncový SOC/rolling horizon, sizing a víceletou ekonomiku výměny.
7. Doplnit TČ/zdroje tepla podle výrobních map a propojit s modelem budovy.
8. Zajistit časové profily, EV a tarifní model.
9. Rozšířit integrovaný dispatch na společný 8760h scénář a ověřit bilanční uzávěry.
10. Propojit existující výpočet Pareto dimenzování a ekonomiku tří variant s integrovaným 8760h dispatch a skutečnými katalogovými cenami; doplnit citlivostní analýzu.
11. Dokončit bezpečnostní, validační, dokumentační a release brány.

## 8. Definice dokončení

Bod se považuje za hotový pouze tehdy, když:
- má implementaci a českou dokumentaci;
- má testy validních i nevalidních vstupů;
- má jednotky, zdroj dat a rozsah platnosti;
- má ověřenou bilanci a nezávislou referenci tam, kde je dostupná;
- má jasně vypsané neřešené jevy a stav fyzické validace;
- prošel CI na přesném commitu.

Fyzické měření konkrétního písku, zařízení, střechy nebo lokality nelze nahradit programováním. Takové body budou vedeny jako „čeká na měření / projektová data“, nikoli falešně označeny jako dokončené.


## 9. Nadřazený optimalizátor a automatické řízení Loxone / Siemens LOGO!

Optimalizátor ESO je koncipován jako centrální plánovací mozek energetického systému. Nejde o samostatnou kalkulačku ani o náhradu lokálního PLC. Výpočetní vrstva navrhuje časově omezené cílové výkony a priority; Loxone, Siemens LOGO! nebo jiné PLC zajišťuje fyzické vykonání, lokální sekvence a bezpečnostní blokace.

### Rozdělení vrstev

1. **ESO – optimalizace:** prognóza výroby a spotřeby, ceny/NT-VT, rolling-horizon plán, požadavky na baterii, TČ, vodní a pískovou akumulaci, AC/DC spirály a EV.
2. **Integrační gateway:** validace, časová platnost, převod jednotek a protokolů, watchdog, potvrzení a audit.
3. **Loxone / Siemens LOGO! / PLC:** lokální čidla, hystereze, minimální časy sepnutí, blokace souběhů, ruční režim a fyzické výstupy.
4. **Nezávislé ochrany:** havarijní termostaty, tlakové/teplotní ochrany, jištění a další hardwarové bezpečnostní prvky. Optimalizátor je nesmí přepisovat.

### Implementovaný základ

- Přidán balíček eso/automation a safety-gated kontrakt supervisor.py.
- Každý požadavek má čas vytvoření a konec platnosti; zastaralá telemetrie nebo expirovaný požadavek se odmítne.
- Ruční režim vrací MANUAL_HOLD bez příkazu k zápisu.
- Nezdravý interlock, vypnuté zařízení, chybějící povinné teplotní čidlo nebo překročený teplotní limit vedou k definovanému FAILSAFE požadavku.
- Provozní rozsah a volitelná rychlost změny setpointu jsou kontrolovány před předáním.
- Testy pokrývají běžný požadavek, limity, zastaralá data, ruční režim, interlock, teplotu, platnost a rampu.
- Český návrh architektury a režimů READ-ONLY / SHADOW / SUPERVISED / AUTONOMOUS je v docs/AUTOMATION_INTEGRATION_CZ.md.

### Co zatím není hotovo

- Neexistuje fyzické připojení k Loxone ani LOGO! a žádný modul zatím nezapisuje do skutečného PLC.
- Je nutné určit konkrétní modely, firmware, síťové rozhraní, Modbus registry/API, datové typy, škálování a bezpečnostní konfiguraci.
- Následuje katalog zařízení, stabilní identifikátory, protokolové adaptéry, watchdog, sekvenční čísla, potvrzování příkazů a auditní log.
- Roční 8760h optimalizace musí být doplněna rolling-horizon plánováním (např. 24–48 h s pravidelným přepočtem); roční výsledek není přímo příkazem pro PLC.
- Bezpečný stav je specifický pro zařízení. Vypnutí spirály, čerpadla a protimrazové ochrany nemůže mít jeden univerzální failsafe.

**Provozní pravidlo:** začínat READ-ONLY a SHADOW režimem. Řídicí zápisy povolit až po ověření konkrétní instalace. Kritické ochrany musí fungovat lokálně i při výpadku internetu, gateway nebo optimalizátoru.


## 10. Standard české dokumentace a katalog všech zdrojových modulů

- Přidán `docs/STANDARD_DOKUMENTACE_CZ.md`: závazná pravidla, že identifikátory a zdrojový kód zůstávají anglicky, ale technické vysvětlení, uživatelská dokumentace a UI jsou česky.
- Přidán `docs/PRUVODCE_MODULY_CZ.md`: mapa všech 52 Python souborů aktuálního balíčku `eso/`, jejich účel, umístění v architektuře a typické místo použití.
- `README_CS.md` nyní odkazuje na průvodce modulů, dokumentační standard a integraci Loxone/LOGO. Čeština je výslovně hlavním vstupem pro studium a používání projektu; anglické technické podklady zůstávají jako zdroj pro vývoj.
- Každý nový významný modul musí mít české vysvětlení účelu, vstupů a jednotek, výstupů, rovnic/algoritmu, předpokladů, omezení, ověření, příkladu a návazností.
- Hodnoty musí být označeny jako měření, výrobní údaj, literatura, modelový odhad, testovací hodnota nebo neznámá. Neznámé údaje se nesmí automaticky nahrazovat typickými čísly.
- Katalog modulů je úplná navigační mapa aktuálních Python souborů, nikoli tvrzení, že každý model je fyzicky validován nebo plně integrován. Překlady jednotlivých hlubokých anglických technických podkladů se budou řídit významem pro hlavní plán; žádná dokumentace nesmí skrývat omezení.
