# Písková baterie – způsoby ohřevu a přenosu tepla

## Účel dokumentu

Tento dokument popisuje fyzická uspořádání, která musí simulátor pískové
baterie rozlišovat. Akumulační zařízení neurčuje pouze samotný písek:
ohřívač, teplonosná látka, vestavěný výměník, ventilátor, nádoba a způsob
odběru tepla určují dosažitelný výkon, ztráty i provozní limity.

Jde o technický katalog koncepcí, nikoliv o výrobní výkres, projektovou
dokumentaci nebo specifikaci zařízení.

## 1. Referenční komerční řešení – uzavřený okruh horkého vzduchu

Společnost Polar Night Energy popisuje uzavřený vzduchový teplonosný okruh.
Elektrické odporové ohřívače ohřívají cirkulující vzduch a ventilátor jej
dopravuje potrubní sítí uloženou v zrnitých akumulačních vrstvách. Při vybíjení
stejný obecný okruh odebírá teplo a předává je přes vnější výměník vodě,
páře nebo procesnímu vzduchu.

Důležitá oprava časté představy: komerční referenční řešení není jen velká
topná tyč ponořená do písku a nevyžaduje ani jednu souvislou spirálovou
trubku. Používá odporový ohřívač vzduchu a rozvedenou potrubní síť
v akumulačním médiu.

Zdroje:
- Polar Night Energy, „What Is a Sand Battery?“: https://polarnightenergy.com/news/what-is-a-sand-battery/
- Přehled produktu Polar Night Energy: https://polarnightenergy.com/sand-battery/
- Popis pilotního zařízení v Tampere od COMSOL: https://www.comsol.com/story/heating-buildings-with-solar-energy-stored-in-sand-105101
- Zpráva Chemical Engineering o instalaci Vatajankoski 8 MWh: https://www.chemengonline.com/thermal-energy-storage/

## 2. Architektury, které má simulátor rozlišovat

### A. Elektrický ohřívač vzduchu a vestavěné vzduchové potrubí

- Samostatný průmyslový odporový ohřívač ohřívá vzduch.
- Ventilátor žene vzduch potrubím nebo kanály uloženými v písku.
- Nabíjení: horký vzduch předává energii písku.
- Vybíjení: písek ohřívá vzduch; ten následně napájí vnější výměník
  vzduch–voda nebo procesní výměník.
- Lze použít uzavřený okruh; ventilátor, ventily, obtok a výměník jsou
  mimo vlastní horkou akumulační nádobu.
- Výhody: elektrický ohřívač zůstává přístupný; není nutné zakopávat
  živé elektrické topné těleso do zrnitiny; nabíjení i vybíjení mohou
  používat stejný teplonosný okruh.
- Konstrukční problémy: tlaková ztráta, vlastní spotřeba ventilátoru,
  rozdělení potrubí, tepelná roztažnost, těsnost a rovnoměrnost teplot.

### B. Vestavěný nepřímý trubkový výměník

- V písku je uložena trubková spirála, had, rozvodné potrubí nebo několik
  paralelních trubek.
- Uvnitř trubek proudí teplonosná látka – vzduch nebo vhodná kapalina či plyn
  zvolený podle teploty a tlaku.
- Teplo prochází stěnou trubky; teplonosná látka se s pískem nemísí.
- Toto uspořádání nejvíce odpovídá představě spirálové trubky.
- Jedna dlouhá úzká spirála může mít vysokou tlakovou ztrátu a nerovnoměrnou
  teplotu; vhodnější mohou být paralelní okruhy a přístupné rozdělovače.
- Model musí zohlednit geometrii trubek, materiál, tloušťku stěny, médium,
  průtok, tlakovou ztrátu a teplosměnnou plochu.

### C. Přímé odporové topné články v horké zóně

- Průmyslová odporová tělesa jsou umístěna ve speciálně navržené topné komoře
  nebo v chráněných kanálech mezi zrny či kolem nich.
- Kandidátní skupiny: kovové odporové články FeCrAl/NiCr, karbid křemíku
  (SiC) a disilicid molybdenu (MoSi₂).
- Přímé zasypání běžného jemného písku živým topným článkem se
  **nepovažuje automaticky za bezpečné ani vhodné**. Je nutné řešit
  kontaktní tlak, otěr, lokální přehřátí, roztažnost, elektrickou izolaci,
  výměnu článku a elektrické vzdálenosti.
- Pro první koncepci v měřítku domu je vhodnější modelovat články
  ve vyměnitelných keramických či kovových ochranných pouzdrech nebo
  v samostatné komoře pro ohřev vzduchu. Holé tyče se nesmějí bez dalšího
  předpokládat jako vhodné pro zasypání pískem.

### D. Vnější komora nebo kanály s ohřátým vzduchem

- Ohřívač zahřívá vzduch ve vnějším potrubí nebo komoře.
- Vzduch vstupuje do navržených kanálů nebo strukturovaného porézního lože,
  místo aby se spoléhalo na nekontrolované proudění velmi jemným filtračním
  pískem.
- Ohřívač může být snadněji vyměnitelný, ale je nutné modelovat rozdělení
  proudu a obtékání kanálů.
- Toto řešení je třeba odlišit od předpokladu rovnoměrného proudění celým
  zrnitým ložem.

### E. Kombinované a hybridní řešení

- Odporový ohřívač vzduchu slouží k nabíjení, vestavěná potrubní síť
  k akumulaci a odběru tepla.
- Alternativně může nabíjení zajišťovat chráněný přímý ohřívač a odběr
  tepla samostatný trubkový okruh.
- Výkony nabíjení a vybíjení se zadávají samostatně a nemusejí být stejné.

## 3. Skupiny topných článků a příklady z katalogů

Katalog zařízení musí oddělovat:
1. údaje publikované výrobcem;
2. odvozené příkladové výpočty;
3. obecné modelové typy.

Teplota topného článku není totéž co teplota písku nebo užitečná výstupní
teplota vzduchu.

### Karbid křemíku (SiC) – průmyslové pecní články

Referenční výrobce: Kanthal Globar.

- Kanthal uvádí pro svou řadu SiC teplotu článku až 1 625 °C.
- Standardní rodiny zahrnují tyče a trubky kruhového průřezu i vícezávitová
  provedení; dostupné průměry závisí na konkrétní řadě.
- Standardní průměry Globar SG/SR: 12–54 mm; zakázkové rozměry mohou být
  dostupné až do 75 mm.
- Kanthal uvádí, že SiC článek nemá jeden univerzální jmenovitý výkon.
  Přípustný výkon závisí na požadované teplotě, atmosféře, provozním cyklu
  a plošném zatížení článku.
- Pro SG/SR Kanthal uvádí obvyklé plošné zatížení přibližně 3–8 W/cm²,
  vždy podle konstrukce pece a požadované životnosti.

**Ilustrační odvozený výpočet – nejde o katalogový výkon Kanthalu:**
- průměr aktivní horké části: 25 mm;
- délka aktivní horké části: 1 000 mm;
- povrch: π × 2,5 cm × 100 cm ≈ 785 cm²;
- při 3–8 W/cm² vychází odvozené elektrické zatížení přibližně
  2,36–6,28 kW na jeden článek.

Skutečné přípustné zatížení se musí zvolit z křivek výrobce pro konkrétní
článek, atmosféru, teplotu pece a provozní cyklus.

Zdroje:
- https://www.kanthal.com/products/furnace-products-and-heating-systems/electric-heating-elements/silicon-carbide-heating-elements/
- https://www.kanthal.com/en/products/furnace-products/electric-heating-elements/silicon-carbide-heating-elements/element-grades/globar-sg-and-sr/
- https://www.kanthal.com/globalassets/kanthal-global/downloads/silicon-carbide-heating-elements-globar-sg-and-sr_b_eng_lr.pdf

### Disilicid molybdenu (MoSi₂) – články pro velmi vysoké teploty

- Kandidátní skupina pro teploty pecí nad obvyklým provozním rozsahem
  pískové baterie.
- Pro domácí akumulaci při 200–600 °C nejde o výchozí volbu; zpravidla
  by šlo o zbytečně vysokoteplotní článek s náročnějším řízením náběhu
  a oxidace.
- V programu zůstane jako volitelný typ pro výzkumné a průmyslové scénáře,
  nikoliv jako doporučený výchozí prvek.

### Kovová trubková odporová tělesa a vysokoteplotní ohřívače vzduchu

**Watlow – vysokoteplotní trubková řada** (publikovaná stránka prodejce,
která reprodukuje specifikace Watlow):
- průměr pláště 9,52 nebo 10,9 mm;
- maximální uváděná délka pláště 275 palců, přibližně 6,99 m;
- plášť ze slitiny Alloy 600;
- uváděné aplikace s procesním vzduchem nad 704 °C a maximální teplota
  pláště přibližně 983 °C;
- zakázkové tvary, výkon a napětí se specifikují podle konkrétní aplikace;
  nelze z toho odvodit jeden univerzální výkon v kW.

**OhmEx LEH-A – průmyslový elektrický ohřívač vzduchu:**
- dostupné výkony až 5 000 kW;
- provozní teploty až 600 °C;
- standardní napájení 230/400 V, zvláštní varianty až 690 V;
- popisovaná nerezová topná tělesa a pláště z rodiny Incoloy.

Jde o rozsáhlou průmyslovou produktovou řadu, nikoliv o automaticky
vhodnou velikost pro domácí instalaci.

Zdroje:
- https://www.zesta.com/Products/Heaters/Tubular-Heaters/High-Temperature-Tubular-Heaters
- https://ohmex.de/assets/Datenblaetter-Engineering-Produkte/Lufterhitzer-LEH-A.pdf

## 4. Jak evidovat výkon a rozměry

Katalogový záznam nesmí obsahovat pouze údaj „ohřívač = 6 kW“. Musí evidovat:
- výrobce, přesnou řadu/modelu, URL katalogového listu, datum získání
  a typ důkazu;
- materiál článku a materiál pláště;
- geometrii: tyč, trubka, U, W, spirála, patrona nebo potrubní/přírubový
  ohřívač;
- průměr, délku aktivní horké části, délku studených konců a celkovou délku;
- jmenovité napětí, počet fází, odpor a jmenovitý výkon, pokud jsou zveřejněny;
- plošné zatížení (W/cm²) a teplotní/atmosférické podmínky, pro které platí;
- maximální teplotu článku/pláště, maximální teplotu média a doporučený
  provozní rozsah jako oddělená pole;
- povolenou atmosféru, tlak, průtok a montážní orientaci;
- způsob regulace, polohu termočlánku, ochranu proti přehřátí a vyměnitelnost;
- zda jde o údaj výrobce, odvozený výpočet, předpoklad nebo neznámou hodnotu.

Simulátor má počet článků a souhrnný výkon počítat až po výběru konkrétní
řady a přípustného plošného zatížení. Nesmí odvozovat jmenovitý výkon výrobce
pouze z geometrie.

## 5. Vstupy a výstupy simulátoru

### Vstupy ohřívače

- architektura: ohřívač vzduchu / nepřímý vestavěný výměník / chráněný
  přímý článek / kanálový ohřívač / hybrid;
- skupina článku a případný katalogový model;
- počet článků;
- jmenovité napětí, počet fází a elektrický výkon;
- průměr článku a délka ohřívané části;
- plošné zatížení;
- účinnost ohřívače (pro převod odporové elektřiny na teplo blízko 1,
  pomocné elektrické spotřeby se vedou samostatně);
- vstupní teplota vzduchu, hmotnostní průtok a cílová výstupní teplota;
- maximální teplota článku/pláště a regulační limit.

### Tepelné a hydraulické výstupy

- elektrický nabíjecí výkon a energie;
- výstupní teplota vzduchu a tepelný výkon;
- teplo předané pevnému loži;
- teplotní rozdíl a teplotní přiblížení;
- tlaková ztráta ohřívače, potrubí a lože;
- elektrický příkon ventilátoru;
- plošné zatížení článku a odhad teploty článku (pouze pokud existuje
  ověřená korelace nebo mapa);
- maximální teplota uzlu písku a rovnoměrnost teploty;
- tepelné ztráty, bilanční odchylka a omezující komponenta.

## 6. Bezpečnost a hranice modelování

- Maximální teplotu topného článku od výrobce nikdy nepovažovat za
  přípustnou teplotu písku.
- Nikdy nepředpokládat, že lze holý živý článek bezpečně přímo zasypat pískem.
- Ohřívač i nádoba vyžadují nezávislou ochranu proti přehřátí, vhodnou
  elektrickou izolaci, uzemnění, odpojení stykačem a bezpečnostní blokování
  podle průtoku.
- Při ztrátě průtoku musí být výkon ohřívače odpojen nebo snížen dříve,
  než se přehřeje článek či potrubí.
- V pozdějším konstrukčním návrhu je nutné řešit tepelnou roztažnost,
  případné odlehčení tlaku, teplotní limity izolace, požární oddělení
  a servisní přístup.
- Současný model pískového lože je pouze orientační; nepočítá teplotu
  topného článku, napětí v trubce, elektrické vzdálenosti ani certifikované
  bezpečnostní limity.

## 7. Doporučené pořadí vývoje

1. Přidat výběr architektury a samostatné záznamy ohřívače, výměníku
   a ventilátoru.
2. Přidat obecné modelové typy ohřívačů a výše uvedené katalogové příklady
   s doloženými zdroji.
3. Přidat fyzikální model ohřívače vzduchu z hmotnostního průtoku,
   tepelné kapacity a změny teploty a účtování elektrického příkonu.
4. Propojit výstupní vzduch z ohřívače se stávajícím modelem lože,
   zatím bez nahrazení celého systému řízení energie.
5. Přidat tlakové ztráty jádra ohřívače, rozdělovačů, potrubí a výměníku.
6. Před dimenzováním zařízení ověřit model podle křivek výrobce nebo
   malého instrumentovaného experimentálního zařízení.

## 8. Implementované orientační modely

V souboru `eso/sand_heating.py` jsou nyní tyto části:

- `HEATING_ELEMENT_CATALOG`: katalog s odkazy na zdroje pro SiC články
  Kanthal Globar SG/SR a vysokoteplotní trubková tělesa Watlow.
- `size_cylindrical_element`: počítá aktivní válcovou plochu a interval
  výkonu podle výslovně zvoleného plošného zatížení. Jde o geometrický
  odhad, nikoliv o jmenovitý výkon dodavatele.
- `ElectricAirHeaterSpec` a `heat_air_electrically`: elektrický příkon,
  účinnost převodu, hmotnostní průtok vzduchu, tepelná kapacita, maximální
  výstupní teplota, nedodané teplo a tlaková ztráta ohřívače.
- `simulate_electric_air_heated_sand_bed`: předává vypočtený profil
  výstupní teploty ohřívače do přechodového modelu lože a účtuje elektřinu
  ohřívače i kombinovanou tlakovou ztrátu ventilátoru.
- `EmbeddedTubeSpec` a `simulate_embedded_tube_sand_bed`: nepřímý
  přenos tepla z trubky do písku s axiálními uzly, kvazistacionárními
  úseky média, obrácením směru, ztrátami stěnou, orientační tlakovou ztrátou
  Darcy-Weisbach a příkonem pomocného ventilátoru/čerpadla.

Model trubky používá celkový součinitel prostupu tepla U zadaný uživatelem.
Neodvozuje U z vodivosti stěny trubky, kontaktního odporu, vedení v loži
ani sálání. Třecí součinitel na straně média používá laminární vztah pod
Re 2 300 a turbulentní aproximaci Blasius nad touto hranicí; přechodová
oblast a složité rozdělovače vyžadují přesnější korelace. Model nyní
předpokládá jeden ekvivalentní trubkový okruh a rovnoměrné rozdělení délky
trubky mezi axiální uzly.

## 9. Důležité limity interpretace

- Funkce pro dimenzování SiC článku používá pouze aktivní válcovou plochu.
  Nezahrnuje studené konce, svorky, nosnou geometrii, křivky napětí/odporu,
  stárnutí ani závislost odporu na teplotě.
- Maximální teplota článku z katalogu není přípustnou teplotou písku,
  trubky, nádoby ani procesního média.
- Účinnost ohřívače zadává uživatel; odporový převod je blízko jednotkové
  účinnosti, ale ztráty vnějšího ohřívače, vedení a pomocných zařízení
  se automaticky nezahrnují.
- Propojený model horkého vzduchu uvádí souhrnnou tlakovou ztrátu a příkon
  ventilátoru. Pro celý okruh předpokládá jednu účinnost ventilátoru.
- Model vestavěné trubky je zjednodušená přechodová aproximace výměníku,
  nikoliv úplný sdružený model přenosu tepla nebo pevnostní výpočet trubky.
- Přímé zasypání holých živých topných článků běžným filtračním pískem
  není podporovanou bezpečnou konfigurací.
- Experimentální ověření na skutečném instrumentovaném akumulačním loži
  zůstává podmínkou pro vydání modelu jako prediktivního nástroje.

Rozpočet tlakových ztrát vzduchového okruhu je rozdělen na jádro ohřívače,
potrubí, rozdělovače, vestavěné trubky, vnější výměník a ventily/tvarovky.
Trubkový okruh samostatně přijímá ztráty rozdělovačů, vnějšího výměníku
a ventilů/tvarovek vedle výpočtu tření a místních ztrát v trubce. Dokud
nejsou k dispozici křivky konkrétních komponent nebo jejich geometrie,
jde o výslovně zadané vstupy.

## 10. Přidané modely chráněného přímého odporového ohřevu a porovnání

Kód nyní obsahuje také:

- `ProtectedDirectHeaterSpec` a `simulate_protected_direct_heater_sand_bed`:
  odporové články jsou umístěny ve vyměnitelných chráněných kanálech.
  Předané teplo je omezeno jmenovitým elektrickým výkonem a jednoduchým
  limitem přenosu `U × A × (maximální teplota pláště − střední teplota písku)`.
  Holé živé tyče zasypané volným pískem se nemodelují.
- Dimenzování skupiny článků: zadá se počet článků a vypočte se aktivní
  plocha a odhad výkonu na článek i pro celou skupinu.
- Volitelná metadata napájení ohřívače: napětí a jednofázové/třífázové
  napájení. Model elektrického ohřívače vzduchu při zadání napětí a počtu
  fází uvádí ideální jmenovitý proud odporové zátěže; skutečné zapojení,
  vodiče, jištění, ochrany a rozvod výkonu zůstávají mimo model.
- `compare_sand_heating_architectures`: spouští chráněný přímý odporový
  ohřev, ohřev horkým vzduchem a vestavěnou trubku ze stejného počátečního
  stavu lože. Vzduchový a trubkový okruh přijímají samostatné průběhy média;
  porovnávat uložené teplo, elektrickou a pomocnou energii, teplotní profil
  a tlakové ztráty lze pouze při shodných hranicích scénáře.

Model chráněného přímého ohřevu rozděluje teplo rovnoměrně mezi uzly písku
a používá uživatelem zadaný celkový součinitel U. Jde o orientační model,
nikoliv o výpočet lokální teploty článku nebo napětí v jeho plášti.
Pomocná funkce pro porovnání netvrdí, že různé průběhy médií nebo zdroje
tepla jsou ekvivalentní; pouze spouští tři nezávislé scénáře vedle sebe.
