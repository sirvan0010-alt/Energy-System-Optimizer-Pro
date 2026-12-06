# Vývojový plán před GUI — Energy System Optimizer Pro

**Účel dokumentu:** závazný pracovní plán technického vývoje backendu před zahájením finálního grafického rozhraní. Tento dokument je průběžně aktualizovaný stavový plán; nezaškrtnutý bod se nepovažuje za hotový jen proto, že existuje část kódu.

**Pravidlo dokončení:** každá technologie musí mít popsané rovnice a jednotky, dohledatelný původ dat, validaci vstupů, limity, energetickou bilanci, analytické/regresní testy a jasně uvedená omezení. CI musí projít na přesném aktuálním commitu. Syntetické testovací křivky nejsou důkazem vlastností skutečného materiálu.


## Společné uživatelské zadávání a automatické dimenzování všech technologií

**Závazný požadavek na výsledné GUI:** stejný princip jednoduchého dotazníku jako u automatického návrháře pískové baterie se použije pro všechny technologie a hlavní položky programu. Uživatel zadá srozumitelné potřeby, dostupné zdroje, prostor a omezení. Program dopočítá technické parametry, které lze spolehlivě odvodit. Dotazník bude specifický pro danou technologii, nikoli jeden univerzální formulář se zbytečnými poli.

- [x] Definován společný metadata-driven katalog českých vstupních sekcí pro nemovitost, spotřeby, síť/tarif, FVE, vítr, tepelné čerpadlo, další zdroje tepla, akumulace, elektromobil, automatizaci a cíle.
- [x] Přidán samostatný český projektový průvodce s rozšířeným nastavením skrytým v nepovinných sekcích.
- [x] Přidány testy jedinečnosti ID polí, platnosti výchozích hodnot a pokrytí technologických oblastí.
- [x] Napojit první společnou vrstvu vstupů na verzovaný projektový datový model `ProjectEnvelope`; zachovat všechny odpovědi a původ každého pole (`illustrative_default`, `user_input_unconfirmed`, `user_confirmed`).
- [ ] Doplnit úplnou persistenci a načítání projektů napříč relacemi; nyní je k dispozici relace Streamlit + JSON export.
- [x] Písková baterie vrací tři varianty: ekonomickou, kompromisní a energeticky výhodnou (větší kapacita s nižšími relativními ztrátami na kWh kapacity v tomto screeningovém modelu).
- [ ] U každé další technologie doplnit automatický návrh nejméně tří srovnatelných variant: ekonomická, energeticky výhodná a kompromisní.
- [x] Napojit podporovanou část průvodce na stávající `ProjectConfig` a roční screening `analyze_project`; UI výsledek výslovně označuje jako zjednodušenou roční bilanci.
- [ ] Napojit jednotlivé technologie na jejich fyzikální modely a stavové reporty; dosud není společný orchestrátor všech modelů.
- [ ] Přidat import faktur, měřených profilů, technických listů a potvrzení polohy/weather resource dat.
- [ ] Sjednotit ukládání projektu, export/import a report všech předpokladů, nejistot a chybějících dat.

## Pořadí 13 hlavních vývojových bodů

| # | Oblast | Výstup před GUI |
|---:|---|---|
| 1 | Písková baterie | Ověřitelný materiálový, tepelný, proudový, výměníkový a bezpečnostní model |
| 2 | Elektrické baterie | Chronologický model SOC, výkonu, účinnosti, teploty, degradace a životního cyklu |
| 3 | Vodní a další tepelné akumulace | Víceuzlová stratifikovaná nádrž, tepelné ztráty, výměníky; následně PCM/pevná média |
| 4 | Fotovoltaika | Výroba podle počasí, geometrie, zastínění, teploty, střídače a ověřených vstupů |
| 5 | Vítr a mikro-voda | Časové profily zdroje, výkonové křivky, omezení, účinnost a validace |
| 6 | Zdroje tepla | Tepelná čerpadla, elektrokotle, LPG, dřevo a pelety včetně výkonových map a palivových bilancí |
| 7 | Budova a distribuce tepla | Tepelné ztráty, setrvačnost, vnitřní teplota, TUV, hydraulické okruhy a teplotní limity |
| 8 | Spotřeba a elektromobil | Časové profily spotřebičů, EV, nabíjecí okna, SOC a řízené zátěže |
| 9 | Společné simulační jádro | Jednotný kontrakt komponent, časové intervaly, stavy, diagnostika a bilance |
| 10 | Dispečer a automatizace | Rozdělování energie, priority, tarify, predikce, provozní limity a bezpečné integrační rozhraní |
| 11 | Scénáře a optimalizace | Reprodukovatelné porovnání variant a vícekriteriální optimalizace |
| 12 | Ekonomika | CAPEX/OPEX, cash-flow, NPV, IRR, LCOS/TCO a citlivostní analýza |
| 13 | Data, API a výstupy backendu | Verze projektů, importy, provenience, stabilní API/CLI, reporty a kontrola připravenosti pro GUI |

---

# Bod 1 — Dokončení fyzikálního modelu pískové baterie

**Aktuální větev:** `feat/sand-enthalpy-node-integration`  
**Navazující PR:** #3–#8 jsou stacked; před slučováním je nutné zkontrolovat jejich základní větve a merge-base.  
**Aktuální klasifikace:** experimentální výpočetní model, nikoli certifikovaný návrh nádoby, topení ani bezpečnostního systému. Rešerše fyzikálních korelací a zdrojů: [SAND_BED_MODEL_REFERENCES_CZ.md](SAND_BED_MODEL_REFERENCES_CZ.md). Materiálové důkazy a chybějící údaje konkrétní šarže: [SAND_BATTERY_MATERIAL_DATA_CZ.md](SAND_BATTERY_MATERIAL_DATA_CZ.md). Přehled technického dokončení a otevřených validačních bran: [SAND_BATTERY_COMPLETION_STATUS_CZ.md](SAND_BATTERY_COMPLETION_STATUS_CZ.md).

## 1.1 Materiál a dohledatelnost vlastností

- [x] Datový objekt materiálové křivky `cp(T)`, integrace entalpie a inverze teplota–entalpie.
- [x] Kvalitativní štítky dat: měřený zdroj, digitalizovaný graf, screeningový předpoklad.
- [x] Ilustrační zrnitostní presety; jejich hodnoty jsou výslovně označeny jako předpoklady, nikoli certifikát dodavatele.
- [x] Striktní importer naměřených křivek cp(T), intrinsické λp(T) a efektivní λeff(T) se zachováním vzorku, šarže, jednotek, metody, zdroje, kvality dat a nejistoty; připravena prázdná CSV šablona.
- [ ] Definovat konkrétní kandidátní materiály a požadovanou specifikaci: chemické složení, čistota SiO₂, minerální fáze, zrnitostní křivka, tvar zrn, sypná/částicová hustota, vlhkost a nečistoty.
- [ ] Získat primární datasheety nebo laboratorní DSC/TGA měření pro každý materiál a teplotní rozsah.
- [ ] Zaznamenávat zdroj, verzi, datum, metodu měření, nejistotu, rozsah platnosti a hash původních dat.
- [ ] Nepoužívat křivku čistého alfa-křemene jako automatickou náhradu za bazénový filtrační písek nebo směsný minerální materiál.
- [ ] Doplnit materiálové testy monotonicity, konečnosti, pokrytí teplotního rozsahu a bezpečné extrapolace (výchozí chování: extrapolaci odmítnout).

## 1.2 Tepelná vodivost lože — `lambda_eff(T)`

- [x] Implementována samostatná funkce základní stagnující efektivní vodivosti podle ZBS cell-modelu (bez nucené disperze a bez sálání); funkce má jednotkové testy.
- [x] Přidán explicitní šedý radiační příspěvek s uživatelsky zadanou mezerou a view factorem; lze jej volitelně přičíst k ZBS vodivosti a použít v radiálním modelu.
- [x] Přidána funkce `packed_bed_effective_conductivity_at_temperature`: λ_eff(T) se počítá z dodané dohledatelné křivky vodivosti částic a teplotně závislé vodivosti vzduchu.
- [x] Napojena λ_eff(T) na samostatný ustálený radiální model pískového lože + vícevrstvé izolace.
- [x] Kvazistacionární radiální odpor lože a vícevrstvé izolace je propojen s dynamickými axiálními uzly; ekvivalentní boční UA se aktualizuje podle okamžitého teplotního profilu.
- [x] Přidány dvě varianty axiální disperze plynu (Wakao–Kagei a piecewise fluid-phase); dynamický řešič koeficient aktualizuje podle teploty, průtoku, Re a Pr. Axiální vodivost pevné fáze zůstává samostatný explicitní vstup, Rosselandův radiační člen je volitelný pouze při potvrzeném opticky tlustém režimu.
- [ ] Nahradit ekvivalentní UA plným 2D osově-symetrickým modelem a experimentálně určit axiální i radiální parametry; doplnit kapacitu stěny, tepelné mosty a koncové ztráty.
- [ ] Oddělit příspěvek vedení přes kontakty zrn, vedení plynem v pórech a radiační přenos.
- [ ] Zohlednit porozitu, velikost a tvar zrn, kontaktní tlak/strukturu a teplotní rozsah.
- [ ] Uvést použité korelace a jejich rozsah platnosti; mimo něj vracet varování nebo odmítnout výpočet.
- [ ] Zavést interval nejistoty nebo scénáře nízká/střední/vysoká vodivost, pokud chybí měření.
- [ ] Ověřit limity proti analytickým případům a publikovaným experimentálním datům.
- [ ] Umožnit pozdější kalibraci z měření teplotního pole reálného zásobníku.

## 1.3 Sálání mezi zrny

- [x] Implementován samostatný šedý povrchový model radiačního přenosu mezi dvěma zrny/povrchy s emisivitou, view factorem a explicitní délkou mezery; jde zatím o screeningový pár, nikoliv hotový model porézního lože.
- [x] Přidán volitelný Rosselandův opticky tlustý radiační člen s explicitním Rosselandovým extinkčním koeficientem; vyžaduje potvrzení opticky tlustého předpokladu.
- [ ] Nahradit párový screening plně homogenizovaným a experimentálně validovaným radiačním modelem porézního lože (optická tloušťka, geometrie a vícečetné view factors); ověřit, že se radiace nezapočítává dvakrát.
- [ ] Zahrnout emisivitu, charakteristickou velikost zrn, teplotu v kelvinech a optickou/porézní strukturu.
- [ ] Vyhnout se prostému přičtení radiačního členu bez kontroly dvojího započítání v `lambda_eff`.
- [ ] Ověřit nízkoteplotní limit, vysokoteplotní trend a citlivost na emisivitu.
- [ ] Porovnat model s experimentálními nebo odbornými referenčními daty.

## 1.4 Vzduch a proudění

- [x] Základní tlaková ztráta podle Ergunovy rovnice.
- [x] Screeningový přestup tepla vzduch–částice s korelací Wakao-style.
- [x] Základní kontrola intervalu Reynoldsova čísla.
- [x] Zaveden zdrojový teplotně závislý model vzduchu pro jádro packed-bed: hustota, měrná tepelná kapacita, viskozita a tepelná vodivost; lineární interpolace zdrojové tabulky a ideální plyn pro korekci hustoty tlakem.
- [x] Proměnné vlastnosti vzduchu jsou použity také v externím elektrickém ohřívači vzduchu; výstupní teplota se počítá inverzí integrované entalpie cp(T).
- [x] Přidána integrace cp(T) vzduchu a inverze entalpie; hlavní packed-bed řešič aktualizuje výstupní teplotu z entalpické bilance a elektrický vzduchový ohřívač používá stejnou entalpickou funkci.
- [ ] Zpřesnit lokální výpočet Nu/Pr/Cdot po jednotlivých uzlech místo jedné střední teploty filmu na celý krok.
- [ ] Rozlišit povrchovou a intersticiální rychlost a důsledně dokumentovat použitou definici v Reynoldsově čísle.
- [ ] Ověřit Ergunův model na analytických mezních případech a nezávislých datech.
- [ ] Prověřit korelaci přestupu tepla podle Reynoldsova, Prandtlova a geometrického rozsahu.
- [ ] Vyhodnotit vliv kanálkování, nerovnoměrného rozdělení průtoku a obtoku lože; zatím uvádět jako omezení, dokud nebude validovaný model.

## 1.5 Ventilátor a pomocná spotřeba

- [x] Základní hydraulický výkon `Δp · V̇` a účinnostní přepočet na elektrický příkon.
- [x] Přidán model výrobcem zadané křivky ventilátoru tlak–průtok–účinnost a řešení průsečíku s Ergunovou charakteristikou lože.
- [x] Provozní bod ventilátoru podle výrobní křivky je napojen do hodinové provozní simulace; mimo rozsah křivky se průtok nastaví na nulu a stav se označí.
- [ ] Doplnit řízení otáček, dynamiku potrubní sítě a tlakové ztráty všech konkrétních filtrů/armatur.
- [ ] Započítat tlakové ztráty lože, potrubí, filtrů, armatur a výměníků bez dvojího započtení.
- [ ] Ověřit výpočet pomocné energie v kWh_e a její zahrnutí do systémové bilance.
- [ ] Ošetřit nulový průtok, mimořádný odpor, uzavřenou klapku a poruchu ventilátoru.

## 1.6 Izolace a tepelné ztráty

- [x] Základní souhrnný součinitel prostupu tepla stěnou.
- [x] Přidán samostatný ustálený radiální model vícevrstvé válcové izolace s vedením v jednotlivých vrstvách a vnější konvekcí.
- [x] Vícevrstvá izolace podporuje konstantní i zdrojově označené teplotně závislé křivky vodivosti vrstev.
- [ ] Doplnit kontaktní odpory, tepelné mosty, víko/dno, vnější sálání a přechodovou tepelnou kapacitu stěny.
- [x] Napojen radiální odpor lože vypočtený z λ_eff(T) na vícevrstvou izolaci ve steady-state válcovém modelu.
- [x] Ustálený radiální odpor lože a vícevrstvé izolace je každým časovým krokem přepočítán podle teplot jednotlivých axiálních uzlů a převeden na ekvivalentní boční UA pro dynamický model.
- [ ] Nahradit ekvivalentní UA plným 2D osově-symetrickým modelem s radiálními uzly, tepelnou kapacitou stěny, víkem/dnem a tepelnými mosty.
- [ ] Vedení přes plášť, víko, dno, podpěry a tepelné mosty.
- [ ] Vnější konvekce a sálání do okolí.
- [ ] Teplotně závislá vodivost izolačních materiálů.
- [ ] Přechodový model stěny, pokud jeho význam pro časovou konstantu nelze zanedbat.
- [ ] Analytické ověření rovinné/válcové/sférické stěny podle použité geometrie.

## 1.7 Výměník a dodávka tepla

- [x] Přidán samostatný jednofázový LMTD model pro protiproudé a souběžné uspořádání s UA a tepelnými kapacitními toky.
- [x] Řešič respektuje minimální teplotní přiblížení (pinch) a maximální tepelný výkon.
- [x] Ošetřeno křížení teplot, nulový UA, nulový výkon a limitní malé rozdíly teplot.
- [x] Model výměníku je oddělen od modelu samotného lože.
- [x] Přidány analytické testy energetické bilance obou stran, rozdílu protiproud/souběh a pinch limitu.
- [x] LMTD výměník je integrován do vzduchové provozní simulace při vybíjení; zadává se sekundární průtok, cp, vratná teplota, UA a pinch.
- [ ] Rozšířit o proměnné cp(T), tlakové ztráty, dynamiku výměníku a další primární okruhy.
- [ ] Doplnit teplotně závislé cp, tlakové ztráty a přechodové chování výměníku.

## 1.8 Úplná entalpická bilance

- [x] Entalpický stav každého uzlu při proudění vzduchu.
- [x] Entalpické aktualizace pro přímý elektrický ohřev a vestavěnou trubku.
- [x] Oprava importů Ruff; CI na commitu `a290289190e885010d875bf8e3ab4ec3c10c8158` prošlo: testy, prostorová konvergence i lint.
- [x] Rešerše a rozhodnutí k `lambda_eff`, ZBS, sálání, Wakao korelaci, Ergunově rovnici a vlastnostem vzduchu zaznamenány v samostatném zdrojovém dokumentu.
- [x] Základní bilance tepla do písku, ztrát stěnou a změny uložené energie v modelu lože.
- [x] Přidány nezávislé systémové bilance pro přímý elektrický ohřev, elektrický ohřev vzduchu, vestavěný výměník a vybíjení přes vzduchový okruh/LMTD.
- [ ] Doplnit bilanční adaptéry pro další zdroje, tepelné čerpadlo, hydraulické okruhy a měřená experimentální data.
- [ ] Rozdělit vstupní energii, uloženou energii, ztráty při přenosu, ztráty stěnou a pomocnou elektřinu.
- [ ] U výměníku oddělit teplo odebrané z lože od tepla skutečně dodaného sekundárnímu okruhu.
- [ ] Ověřit znaménkové konvence při nabíjení i vybíjení.
- [ ] Přidat testy saturace, vybití, nulového průtoku, obráceného toku a změny časového kroku.
- [ ] Zajistit, aby bilanční reziduum nebylo tautologickou identitou sestavenou ze stejných mezivýsledků; kontrolní bilance musí vycházet z nezávislých fyzických toků.

## 1.9 Bezpečnost a poruchové stavy

- [x] Základní omezení maximální teploty pevné fáze.
- [x] Upozornění na oblast rizika přeměny alfa/beta křemene od 550 °C v současném screeningovém modelu.
- [x] Přidán softwarový safety-check modul pro teplotní, tlakové, gradientové, vlhkostní, průtokové a senzorové stavy.
- [x] Přidána předběžná česká FMEA/HAZID tabulka nebezpečí.
- [x] Přidán přechodový model ohřevu vody, latentního tepla odpaření, přehřátí páry, zbytkové vody a kapacity odvodu páry; nevyužité teplo je explicitní výstup.
- [ ] Doplnit lokální transport vlhkosti, difuzi, kondenzaci, tlak páry a dvoufázové proudění; současný model je otevřený/odvětrávaný lumped screening.
- [ ] Bezpečnostní analýza tvorby a odvodu páry, tlaku a konstrukčních rizik.
- [ ] Limity pláště, izolace, těsnění, topných těles, kabeláže a průchodek.
- [ ] Poruchy čidel, ventilátoru, čerpadla, topného tělesa a výpadku napájení.
- [ ] Nezávislé bezpečnostní blokace popsat jako požadavky na externí certifikované řízení; simulátor je nenahrazuje.
- [x] Připravena předběžná FMEA/HAZID tabulka rizik pro referenční koncepci; nejde o certifikované posouzení.

## 1.10 Numerická konvergence a validace

- [x] Existuje CI prostorová konvergenční studie uzlového modelu a testy energetického rezidua.
- [x] Existující studie sleduje teplotní profil, polohu/šířku termokliny, výstupní teplotu a uloženou energii.
- [x] Rozšířen skript na prostorové sítě až 2000 uzlů a samostatnou časovou konvergenci při stejném fyzickém trvání.
- [x] Přidána víceparametrová konvergenční matice pro dvě velikosti zásobníku, tři zrnitosti, tři průtoky a nabíjecí/vybíjecí cyklus.
- [ ] Spustit a archivovat kompletní matici v CI; numerická konvergence není experimentální validace.
- [x] Rozšířená prostorová a časová studie spuštěna v CI; výsledky jsou publikovány v `SAND_BATTERY_GRID_CONVERGENCE_CS.md`.
- [ ] Stanovit akceptační limity pro různé třídy použití (rychlá simulace vs detailní návrh).
- [x] Prostorová a časová chyba jsou odděleny v samostatných studiích při stejném fyzickém trvání.
- [x] Přidán skript konvergenční matice pro dvě velikosti zásobníku, tři zrnitosti, tři průtoky a kombinovaný nabíjecí/vybíjecí cyklus.
- [x] Spuštěna 18scénářová matice v CI: 2 geometrie × 3 zrnitosti × 3 průtoky × nabíjecí/vybíjecí cyklus; všechny kroky OK, max energetický reziduál 2,75×10⁻¹⁴ kWh.
- [ ] Rozšířit ji o další teplotní hladiny a porovnat s experimentálními profily.
- [ ] Zvolit kritéria přijatelné chyby podle použití modelu, ne pouze podle shody uložené energie.
- [ ] Přidat analytické benchmarky s uzavřeným řešením.
- [ ] Přidat nezávislé referenční benchmarky z publikací nebo ověřeného softwaru.
- [x] Připravena česká kalibrační metodika a CSV šablona pro měřené zařízení (teploty, průtok, tlak, výkon, vlhkost a stavy).
- [x] Implementován striktní CSV import, kontrola časových řad, zachování chybějících hodnot a metriky MAE/RMSE/bias/max.
- [ ] Implementovat identifikovatelný fitting fyzikálních parametrů a validaci na skutečných měřených bězích.
- [ ] Vést kalibrační data odděleně od validačních dat.
- [ ] Zveřejnit protokol nejistoty a seznam neověřených předpokladů.


### Stav integrace dotazníku (6. 12. 2026)

- [x] Opraven chybný výchozí select `demand_data_quality`; výchozí hodnota nyní odpovídá povolené volbě „Odhad uživatele“.
- [x] Přidán `eso/questionnaire_adapter.py` s validací typů, rozsahů, povinných a neznámých klíčů.
- [x] Přidán verzovaný `ProjectEnvelope`, který zachovává odpovědi, původ vstupů, technologické priority a stav již instalovaných technologií.
- [x] Písková baterie je napojena na společný dotazník včetně účelu, nabíjecího zdroje/výkonu, materiálové předvolby, autonomie a způsobu předávání tepla.
- [x] Průvodce převádí odpovědi do `ProjectConfig`; starší tříhodnotový výběr technologií nepřepisuje ztrátově pět uživatelských režimů, protože priorita a instalovaný stav jsou uloženy samostatně.
- [x] Přidán explicitní souhlas s potvrzením výchozích údajů; bez něj zůstávají výchozí hodnoty označeny jako ilustrativní.
- [x] Přidán export i opětovné načtení celého projektového zadání přes JSON; import ověřuje verzi a schéma a vyžaduje nové potvrzení vstupů.
- [x] Přidán registr připravenosti technologií, který rozlišuje samostatný model, skutečné napojení, předběžný model a chybějící model.
- [x] Přidán volitelný roční screening nad podporovanou částí konfigurace; UI výslovně uvádí, že nejde o hodinovou simulaci.
- [x] Přidány testy adaptéru a provenance.
- [ ] Automatické třívariantní návrhy pro ostatní technologie, trvalá databázová persistence, import faktur/technických listů a úplná orchestraci fyzikálních modelů zůstávají otevřené.


### Ověření aktuálního stavu (6. 12. 2026)

Aktuální HEAD větve `feat/sand-enthalpy-node-integration` je `5d3ef44a4a20e176d94638b1647d5034326a50c5`. GitHub Actions run [47641786642](https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/actions/runs/47641786642) na tomto přesném commitu dokončil všechny kroky úspěšně:
- 255 testů PASS, 5 varování od závislostí (bez selhání testů).
- Prostorová konvergenční studie PASS.
- Víceparametrová matice pískového lože PASS.
- Ruff lint PASS.

Toto potvrzuje softwarové testy a numerickou konvergenci podle existujících referenčních scénářů. **Nepotvrzuje** vlastnosti konkrétní šarže filtračního písku ani experimentální účinnost fyzického zařízení.

## 1.11 Kritéria dokončení bodu 1

Bod 1 lze označit za dokončený pouze tehdy, když:

1. Každý použitý materiálový parametr má zdroj a klasifikaci kvality.
2. Model `lambda_eff(T)`, sálání, proudění a tlakové ztráty má popsaný rozsah platnosti.
3. Ventilátor a výměník respektují skutečné výkonové/průtokové limity.
4. Izolace zahrnuje dominantní cesty tepelných ztrát.
5. Nabíjení i vybíjení mají nezávisle ověřené úplné energetické bilance.
6. Konvergence je doložena pro výstupní teplotu i teplotní profil.
7. Existují analytické a nezávislé referenční testy.
8. Jsou popsány bezpečnostní limity a poruchové stavy. Softwarové safety-checky a předběžná FMEA existují, ale nejsou bezpečnostním PLC ani konstrukčním posouzením.
9. CI projde na přesném commitu a dokumentace odpovídá implementaci.

**Aktuální stav bodu 1:** rozpracováno, nikoli fyzikálně uzavřeno. Výpočetní jádro nyní obsahuje zdrojově označené materiálové křivky, ZBS stagnující vodivost, screening mezizrnového sálání, volitelný Rosselandův radiační člen a samostatný axiální transportní model. Radiální odpor lože a vícevrstvé izolace je kvazistacionárně přepočítáván v každém kroku podle teplot axiálních uzlů a připojen k dynamickému modelu ekvivalentním bočním UA; nejde ještě o plný 2D radiální model se stěnovou kapacitou a koncovými ztrátami. Charakteristika ventilátoru řídí průtok v provozním modelu a při vybíjení je výstupní vzduch napojen na LMTD výměník se sekundárním okruhem. Přidány nezávislé systémové bilanční adaptéry pro přímý elektrický ohřev, elektrický ohřev vzduchu, vestavěný výměník a vybíjení přes LMTD. Přidán otevřený/odvětrávaný model vlhkosti a sušení, víceparametrový konvergenční skript a striktní import měřených CSV s validačními metrikami. Tyto části jsou softwarové modely a jejich testy; nejsou náhradou měření reálné nádoby. Veřejné zdroje dokládají typické složení a zrnitost filtračních písků a experimentální data jiných křemičitých písků, nikoli však vysokoteplotní λ(T) konkrétní šarže našeho materiálu. Syntetické křivky v testech zůstávají označené jako ASSUMED_SCREENING. Rozšířená konvergenční matice 18 scénářů byla spuštěna a výsledky jsou archivovány; stále jde o numerickou, nikoli experimentální validaci. Zásadní blokery před fyzikálním uzavřením: skutečná laboratorní charakterizace použitého filtračního písku, experimentální určení axiální disperze/emisivity/extinkce, plnější 2D radiální model, reálná křivka ventilátoru a kompletní tlaková síť, lokální model vlhkosti a tlaku páry, kalibrace na skutečném zařízení a nezávislá validace na oddělených cyklech. Bod 1 proto zatím nelze označit za dokončený.

---

# Bod 2 — Elektrické baterie

**Aktuální stav:** základní chronologický AC-side dispatch existuje v `eso/storage.py`; první parametrizovaný model teploty, výkonového deratingu a empirického stárnutí je nově v `eso/battery_lifecycle.py`. Detailní rovnice, jednotky a omezení jsou v [ELECTRICAL_BATTERY_MODEL_CZ.md](ELECTRICAL_BATTERY_MODEL_CZ.md). Model zatím není propojen do `simulate_hybrid` a jeho parametry nejsou validovány pro konkrétní komerční baterii.

## 2.1 Provozní stav a limity

- [x] Chronologické nabíjení/vybíjení se SOC, účinností a výkonovými limity.
- [x] AC/DC energetická bilance a reziduum po každém kroku.
- [x] Uživatelsky zadaná teplotní křivka deratingu nabíjecího/vybíjecího výkonu; lineární interpolace bez extrapolace.
- [x] Jednouzlový tepelný model s analytickým řešením a samostatnou tepelnou bilancí.
- [ ] Doplnit samostatné mapy nabíjecího a vybíjecího výkonu podle SOC, teploty a C-rate.
- [ ] Doplnit mapy účinnosti a nabíjecí akceptace podle SOC, teploty a C-rate.
- [ ] Rozšířit o napěťový/proudový model článku a oddělený model měniče.

## 2.2 Stárnutí a životnost

- [x] EFC definované z DC energetického průtoku a nominální kapacity.
- [x] Parametrizovaný cyklický úbytek kapacity podle EFC a referenčního C-rate.
- [x] Parametrizované kalendářní stárnutí s Arrheniovým teplotním faktorem.
- [x] Zachování SOC při úbytku dostupné kapacity a explicitní bilanční položka energie, která se stane nedostupnou.
- [x] Zastavení dalšího provozu při dosažení zadaného konce životnosti.
- [ ] Doplnit DoD/SOC závislost cyklického stárnutí a chemicky specifické modely až po získání zdrojových dat.
- [ ] Přidat SOH a výměnný plán do víceletého chronologického výpočtu.
- [ ] Přidat náklady výměny, zbytkovou hodnotu, servis, cash-flow, LCOS a NPV.

## 2.3 Data a nezávislé ověření

- [ ] Založit datové záznamy konkrétních bateriových systémů: článek, modul, rack, BMS a měnič; oddělit DC a AC parametry.
- [ ] Získat primární datasheety a výkonové/účinnostní mapy výrobce s verzí, datem, zdrojem a rozsahem platnosti.
- [ ] Nezávisle ověřit účinnost, derating a provozní limity pro různé teploty, C-rate a SOC.
- [x] PySAM/SAM a BREOS byly spuštěny jako integrační POC; existující SAM–ESO SOC srovnání je diagnostické, nikoli nezávislá validace.
- [ ] Připravit sadu referenčních scénářů pro více C-rate, SOC oken, teplot a náhodných dispatch profilů; porovnávat stejné hranice, jednotky a vstupy.
- [ ] Zachovat oddělení kalibrace a validace; shoda dvou softwarových enginů sama o sobě není důkaz fyzikální správnosti.

**Pravidlo:** chemické presety a koeficienty degradace bez primárního zdroje zůstávají screeningovými předpoklady. Model nesmí vytvářet zdánlivě přesné predikce životnosti z neznámých parametrů. BMS a hardwarové ochrany zůstávají autonomní.

---

## Pravidla průběžné aktualizace

- Po každé dokončené práci aktualizovat tento dokument a hlavní `docs/ROADMAP.md`.
- Stav označit jako hotový až po implementaci, testech a úspěšném CI.
- U každého bodu evidovat commit/PR, testy, zdroje dat a známá omezení.
- Pokud se objeví nová závislost nebo chyba, doplnit ji do backlogu před pokračováním.
- Nepřeskakovat na GUI, dokud není dokončeno všech 13 bodů a splněna závěrečná backendová akceptace.
