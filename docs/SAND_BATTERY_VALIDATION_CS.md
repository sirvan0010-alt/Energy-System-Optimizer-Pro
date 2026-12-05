# Písková baterie – záznam ověřování a validace

## Softwarové ověření versus fyzikální validace

Je nutné rozlišovat několik úrovní důkazů:

- **Softwarové ověření:** testy kontrolují aritmetiku, znaménka, energetické
  bilance, mezní případy, obrácení směru proudění, pořadí tlakových ztrát
  a numerickou konvergenci.
- **Analytický referenční případ:** jednouzlový kvazistacionární limit
  přenosu vzduch–pevná látka má uzavřené řešení, kterým lze kontrolovat
  časový integrátor.
- **Srovnání s literaturou:** publikované studie Schumannových a
  částicových loží pomáhají ověřit rovnice a identifikovat důležité jevy.
  Jejich původní experimentální časové řady však zatím nejsou v repozitáři.
- **Experimentální validace:** ZATÍM NEBYLA DOKONČENA.

## Automatické parametrické testy

Testy porovnávají časové kroky 0,10 h, 0,025 h a 0,005 h s analytickým
jednouzlovým limitem a vyžadují postupné zmenšování chyby. Dále kontrolují
5, 10, 20 a 40 uzlů pevné fáze, tři reprezentativní průměry částic a oba
směry proudění.

Úplná validační zpráva má exportovat tabulky scénářů a grafy pro:
- axiální rozložení teploty a šířku teplotní fronty;
- tepelný výkon při nabíjení/vybíjení a využitelné teplo nad zvoleným
  prahem výstupní teploty;
- tepelné ztráty stěnou při aktivním proudění i v klidu;
- tlakovou ztrátu ventilátoru, ideální příkon ventilátoru a pomocnou
  elektrickou spotřebu;
- citlivost na průměr částic, pórovitost, výšku lože, hmotnostní průtok,
  součinitel přestupu tepla, počet uzlů a časový krok.

## Referenční literatura

1. Hänchen, Brückner & Steinfeld (2011), DOI
   10.1016/j.applthermaleng.2010.10.034 – přechodový jednorozměrný
   dvoufázový model a experimentální validace v pilotním měřítku.
2. Opitz & Treffinger (2014), DOI 10.1016/j.applthermaleng.2014.07.057 –
   heterogenní model částicového lože ověřený proti dvěma literárním
   experimentům.
3. Alonso & Rojas (2022), DOI 10.1016/j.applthermaleng.2021.117835 –
   experimentální ověření a praktická doporučení pro modelování.
4. Schlipf et al. (2015), *Using Sand and other Small Grained Materials as
   Heat Storage Medium in a Packed Bed HTTESS* – kvalitativní porovnání
   křemičitého písku a křemenného štěrku.

## Kritéria před integrací do simulace celého domu

- CI testy a kontrola lint musí projít.
- Energetická bilanční odchylka musí zůstat v numerické toleranci.
- Časová konvergence musí být zdokumentována pro reprezentativní provozní
  případy.
- Musí být vybrán referenční datový soubor a zaznamenány podmínky licence
  a dalšího šíření.
- Kalibrační parametry musí být odděleny od naměřených vlastností materiálu.
- Alespoň jeden validační případ musí uvádět chybu teploty, polohy a času
  včetně nejistoty.
- Oblast platnosti modelu a jeho omezení musí být viditelné ve výstupech
  pro uživatele.

## Orientační porovnání tlakové ztráty podle zrnitosti

Reprodukovatelný výpočet podle Ergunovy rovnice pro 500 kg písku, lože
vysoké 2,0 m, pórovitost 0,40, hustotu vzduchu 1,20 kg/m³, hmotnostní
průtok vzduchu 0,05 kg/s a účinnost ventilátoru 0,60 dává:

| Reprezentativní průměr zrna | Tlaková ztráta | Elektrický příkon ventilátoru – samotné lože (η = 0,60) |
|---:|---:|---:|
| 0,6 mm (filtrační písek) | 27,1 kPa | 1,88 kW |
| 1,4 mm (hrubší písek) | 6,10 kPa | 0,424 kW |
| 3,5 mm (křemičitý štěrk) | 1,45 kPa | 0,101 kW |

Geometrie lože je udržena stejná díky shodné hmotnosti písku, výšce,
hustotě zrna a pórovitosti. Tlaková ztráta je velmi citlivá na průměr
částic; viskózní člen Ergunovy rovnice je úměrný 1/dp². U varianty 0,6 mm
je částicové Reynoldsovo číslo přibližně 10,5, tedy pod často uváděnou
dolní hranicí korelace přestupu tepla typu Wakao. Odhad součinitele přestupu
tepla je proto označen jako nejistý.

Jde o idealizované výpočty. Tabulkový příkon ventilátoru je Δp·V̇/η
a nezahrnuje ztráty vnějším okruhem. Nejde o podklad pro výběr konkrétního
ventilátoru: skutečný výsledek mohou významně změnit potrubí, síta,
rozdělovače, kolena, filtry, jádro ohřívače, nesférická zrna, distribuce
velikosti částic, způsob uložení a kanálkování proudění.

Toto je důležitý raný poznatek: jemný filtrační písek může nabídnout velkou
teplosměnnou plochu, ale protlačování vzduchu může vyžadovat značnou energii
ventilátoru. Před výběrem zrnitosti je proto nutné porovnat přímé proudění
vzduchu celým ložem s nepřímým přenosem tepla (například trubkami uloženými
v pevné vrstvě).

## Brána pro integraci do celého energetického systému

Detailní model částicového lože zatím záměrně není propojen s funkcí
`simulate_hybrid`. Stávající dispečink reprezentuje písek jako soustředěnou
energetickou zásobárnu (`sand_capacity_kwh_th`, nabíjecí/vybíjecí výkon
a relativní ztráta v klidu).

Detailní model částicového lože však pro každý interval potřebuje vstupní
teplotu vzduchu, hmotnostní průtok, směr proudění, elektrickou spotřebu
ventilátoru a omezení užitečné výstupní teploty. Nahrazení energetického
zásobníku pouze ideální kapacitou částicového lože by tyto fyzikální limity
skrylo.

Po experimentálním ověření má integrace zavést samostatný adaptér
dispečinku částicového lože, který koordinuje zdroj tepla, ohřívač vzduchu
nebo výměník, ventilátor, směr proudění a tepelnou poptávku. Do té doby
zůstává pro simulaci celého systému použita starší soustředěná abstrakce
a detailní model lože funguje jako samostatný technický simulátor.

## Průběžné ověřování modelů ohřívačů a výměníků

Aktuální větev navíc testuje:
- aktivní plochu válcového SiC článku a odhad výkonu jednoho článku
  i celé skupiny podle zvoleného plošného zatížení;
- tepelný výkon elektrického ohřívače vzduchu, omezení jmenovitým výkonem,
  maximální výstupní teplotu, nedodané teplo a ideální výpočet napájecího proudu;
- propojení vnějšího ohřívače vzduchu s modelem částicového lože a společné
  účtování tlakové ztráty ventilátoru;
- ohřev chráněným přímým odporovým článkem v kanálu, počet článků, limit
  přenosu podle teploty pláště a uzavření energetické bilance;
- nabíjení a vybíjení vestavěnou trubkou, tlakové ztráty trubky, rozdělovačů,
  výměníku a armatur, příkon pomocného čerpadla/ventilátoru a energetickou bilanci;
- vedlejší spuštění chráněného přímého ohřevu, horkého vzduchu a vestavěné
  trubky ze stejného počátečního stavu lože.

Jde o softwarové ověření. Nenahrazuje experimentální validaci, katalogové
křivky konkrétních topných článků, naměřené součinitele prostupu tepla U
ani certifikovaný elektrický a mechanický návrh.

## Regresní testy po nezávislém auditu (5. 12. 2026)

Byly přidány regresní testy pro:
- hrubé časové kroky při přenosu vzduch–pevná látka a trubka–pevná látka:
  teploty pevné látky a výstupu zůstávají při monotónní jednosměrné výměně
  mezi počáteční teplotou pevné látky a teplotou vstupního média;
- adaptivní vnitřní podkroky v obou přechodových řešičích;
- blokování elektrického ohřívače vzduchu při nulovém průtoku;
- výslovné potvrzení výzkumného přepsání limitu pro křemičité scénáře
  dosahující 550 °C;
- odmítnutí extrapolace automatické Wakao korelace mimo částicové
  Reynoldsovo číslo 15–8 500, pokud uživatel nezadá vlastní součinitel h;
- stav `PRESSURE_DROP_EXCESSIVE` při překročení výchozího limitu 5 kPa
  pro samotné lože a jasné označení rozsahu odhadu ventilátoru a kapacity.

Tyto testy jsou regresní kontroly a softwarové ochrany, nikoliv experimentální
validace. Otevřené fyzikální překážky zahrnují teplotně závislé vlastnosti,
tvar a distribuci velikosti částic, axiální/radiální vedení, sálání, skutečné
teplotní pole ohřívače a provozní křivky konkrétních výrobců.
