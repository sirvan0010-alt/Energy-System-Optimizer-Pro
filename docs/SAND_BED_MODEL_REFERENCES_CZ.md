# Písková baterie — odborné zdroje a rozhodnutí k fyzikálním modelům

Tento dokument eviduje zdroje pro vývoj bodu 1 v `PLAN_VYVOJE_PRED_GUI_CZ.md`. Zdroje nejsou automatickým potvrzením, že konkrétní korelace platí pro každý písek nebo geometrii. Rozhodující je rozsah experimentů, geometrie, teplota, porozita, rychlost proudění a vlastnosti konkrétního materiálu.

## 1. Efektivní tepelná vodivost lože

### Díaz-Heras, Belmonte, Almendros-Ibáñez (2020)
**Effective thermal conductivities in packed beds: Review of correlations and its influence on system performance.** Applied Thermal Engineering, 2020, článek 115048. DOI: https://doi.org/10.1016/j.applthermaleng.2019.115048

Závěr důležitý pro ESO:
- Je nutné rozlišovat stagnující efektivní vodivost, axiální vodivost při proudění a radiální vodivost.
- Publikované korelace axiální vodivosti se mohou lišit až o řád.
- Vliv vedení může být pro některé režimy malý proti konvekci, ale při malých průtocích může být významný.
- Kontaktní vedení, vedení plynem, radiační přenos a proudění jsou odlišné mechanismy; nesmí se bez kontroly započítat dvakrát.

**Rozhodnutí:** neimplementovat jedinou univerzální hodnotu `lambda_eff`. Model musí explicitně pojmenovat směr, režim a korelaci a vracet varování mimo doložený rozsah.

### ZBS rovnice — přesný tvar použitý v kódu

V `eso/sand_thermal_conductivity.py` je implementována stagnující ZBS rovnice reprodukovaná v technické literatuře o packed-bed reaktorech:
- https://www.fischer-tropsch.org/DOE/DOE_reports/95717546/de95717546_sec2.pdf (rovnice 2-17, str. 28)
- exponent tvarového parametru v kódu je (10/9); pro kulové částice (C=1.25).

Kód vrací (lambda_e^0) (stagnující efektivní vodivost). Není to axiální disperze při proudění a není v ní automaticky zahrnuto sálání. ZBS parametrizace je citlivá na geometrii a kontakt částic; pro nepravidelný písek je zatím screening.

### van Antwerpen, du Toit, Rousseau (2010)
**A review of correlations to model the packing structure and effective thermal conductivity in packed beds of mono-sized spherical particles.** Nuclear Engineering and Design 240 (2010), 1803–1818. DOI: https://doi.org/10.1016/j.nucengdes.2010.03.009

Přehled modelů pro náhodně uspořádaná monodisperzní kulová zrna. Rozebírá porozitu, kontaktní geometrii, vedení pevnou fází, vedení plynem a sálání.

**Rozhodnutí:** ZBS (Zehner–Bauer–Schlünder) je vhodný kandidát pro referenční screening model, ale jeho původní předpoklady o kulových částicích a kontaktní struktuře musí být zobrazeny uživateli. Pro reálný písek je nutná nejistota nebo kalibrace.

### ZBS model — referenční formulace
ZBS rodina modelů popisuje přenos v elementární buňce lože a kombinuje vedení plynem, vedení mezi částicemi a kontaktní příspěvek; vysokoteplotní varianty přidávají radiační příspěvek. Rovnice a varianty se liší podle předpokladů a definic parametrů.

Přístupný technický přehled a příklad rovnic:
- https://www.mdpi.com/1996-1073/13/17/4298
- https://repositum.tuwien.at/bitstream/20.500.12708/4367/2/Pichler%20Mario%20-%202018%20-%20Effect%20of%20particle%20contact%20point%20treatment%20on%20the%20heat...

**Rozhodnutí:** nejdříve zvolit přesnou publikovanou variantu, zkontrolovat všechny bezrozměrné parametry a limity, potom implementovat. Nekombinovat členy z různých variant ZBS.

## 2. Sálání mezi zrny

### Mariani a Barreto (2024)
**Effects of radiation on the effective thermal conductivity in packed beds.** International Journal of Thermal Sciences 195 (2024), 108668. DOI: https://doi.org/10.1016/j.ijthermalsci.2023.108668

Publikace analyzuje vícevrstvý model přenosu vedením a sáláním v loži s šedými neprůhlednými částicemi a neparticipujícím plynem. Ukazuje, že radiační příspěvek závisí na teplotě, emisivitě, geometrii a uspořádání částic.

### Breitbach a Barthels (1980)
**The Radiant Heat Transfer in the High Temperature Reactor Core After Failure of the Afterheat Removal Systems.** Nuclear Technology 49 (1980), 392–399. DOI: https://doi.org/10.13182/NT80-A17687

**Implementace v ESO:** `radiative_gap_conductivity_w_m_k` počítá ekvivalentní vodivost dvou šedých povrchů z přesné linearizace (sigma(T_1^4-T_2^4)), s emisivitou, view factorem a uživatelem zadanou mezerou. Jde o párový screeningový model, nikoliv o samostatně validovanou homogenizovanou vodivost lože. Funkce `packed_bed_effective_conductivity_with_radiation_at_temperature` jej může explicitně přičíst k ZBS stagnující vodivosti; parametr mezery a view factor musí dodat uživatel.

**Rozhodnutí:** radiační přenos budeme modelovat pouze při explicitních předpokladech emisivity, absolutní teploty, optické tloušťky a geometrie. Prosté přičtení `4 sigma T^3 d_p` bez vysvětlení geometrického faktoru a kontaktů není přijatelný univerzální model.

## 3. Přestup tepla vzduch–částice

### Wakao, Kaguei, Funazkri (1979)
**Effect of fluid dispersion coefficients on particle-to-fluid heat transfer coefficients in packed beds: Correlation of Nusselt numbers.** Chemical Engineering Science 34 (1979), 325–336. DOI: https://doi.org/10.1016/0009-2509(79)85064-2

Publikovaná korelace:
`Nu = 2 + 1.1 Re_p^{0.6} Pr^{1/3}`
pro uvedený soubor dat v rozsahu `15 <= Re_p <= 8500`.

**Rozhodnutí:** stávající kód uvádí stejnou formu a screeningový interval. Před dalším použitím musíme ověřit definici Reynoldsova čísla, použití povrchové rychlosti, vlastnosti vzduchu a rozsah geometrie. Korelace nebude extrapolována bez varování.

## 4. Tlaková ztráta — Ergun

### Přehled závislosti na geometrii částic
**Packed bed pressure drop dependence on particle shape, size distribution, packing arrangement and roughness.** Powder Technology (2013). Dostupný záznam: https://www.sciencedirect.com/science/article/pii/S0032591013004312

Zdroje zdůrazňují, že tlaková ztráta závisí nejen na průměru, ale také na tvaru, distribuci velikostí, uspořádání a drsnosti částic. Původní Ergunova korelace nemá jednu univerzální platnost pro libovolné lože; původní data se vztahovala k omezenému rozsahu Reynoldsova čísla a různým tvarům částic.

**Rozhodnutí:** zachovat Ergunův model jako screening, dokumentovat sphericitu a ekvivalentní průměr a ověřit ho nezávislými případy. Pro širokou zrnitostní distribuci přidat ekvivalentní průměr definovaný přes povrch/objem nebo uživatelsky dodané měření tlakové ztráty.

## 5. Vlastnosti vzduchu

### Natural Resources Canada / CanmetENERGY (2021)
**Modelling the Heat Transfer, Lading Response, and Pressure Relief of Crude Oil Rail Tank Cars in a Fire.** Transport Canada report TP 15499E, 20. 8. 2021, Appendix B, Table B.1. PDF: https://publications.gc.ca/collections/collection_2023/tc/T44-3-26-2021-1-eng.pdf

Tabulka B.1 uvádí při atmosférickém tlaku hustotu, měrnou tepelnou kapacitu, dynamickou viskozitu a tepelnou vodivost vzduchu v rozsahu 300–1200 K. Jde o sekundárně sestavenou tabulku uvedenou v technické zprávě, nikoli o certifikaci pro konkrétní provozní plyn.

### National Bureau of Standards (1955)
Hilsenrath et al., **Tables of Thermal Properties of Gases**, NBS Circular 564. https://www.govinfo.gov/content/pkg/GOVPUB-C13-89baf9f9b4a43e5f25820bd51b0f3f11/pdf/GOVPUB-C13-89baf9f9b4a43e5f25820bd51b0f3f11.pdf

Obsahuje tabulky termodynamických a transportních vlastností vzduchu a dalších plynů, včetně metod a nejistot.

**Implementace v ESO:** `eso/air_properties.py` obsahuje tabulku NRCan/CanmetENERGY 300–1200 K, lineární interpolaci a hustotu přepočtenou s předpokladem ideálního plynu. Mimo rozsah se bez explicitního povolení clamping odmítá; v packed-bed modelu se pro mírně nižší teploty pod 300 K používá 300 K a přidá se varování, zatímco nad 1200 K se výpočet odmítá. To je dočasné screeningové řešení; NBS Circular 564 je evidována jako kandidát pro rozšíření nízkoteplotního rozsahu. cp, viskozita a vodivost se tlakem neškálují.

**Rozhodnutí:** pro implementaci teplotně závislých vlastností použít reprodukovatelnou tabulku s dohledatelným původem a interpolací uvnitř rozsahu. Hustotu při jiném tlaku upravovat pouze s jasně uvedeným předpokladem ideálního plynu; cp, viskozitu a vodivost neškálovat prostě tlakem. Mimo rozsah nepoužívat tichou extrapolaci.

## 6. Co zdroje zatím nedokazují

- Neexistuje zde laboratorní charakterizace konkrétního bazénového filtračního písku.
- Korelace pro kulové částice nejsou automaticky přesné pro nepravidelná zrna písku.
- Teoretický výpočet `lambda_eff(T)` nenahrazuje měření efektivní vodivosti skutečně naplněného lože.
- Přesná ventilátorová křivka musí pocházet od výrobce konkrétního ventilátoru.
- Souhrnný koeficient prostupu tepla není dostatečný pro konstrukční návrh vícevrstvé vysokoteplotní izolace.
- Model LMTD je použitelný jen při správně definovaných koncových teplotách a uspořádání proudů; u silně proměnného teplotního pole může být potřeba segmentovaný model.

## 7. Implementační pořadí vycházející z rešerše

1. Zavést teplotně závislé vlastnosti vzduchu s verzovanou zdrojovou tabulkou.
2. Oddělit stagnující `lambda_eff`, axiální disperzi/vedení a radiační příspěvek.
3. Vybrat a testovat jednu přesnou variantu ZBS; alternativní korelace držet jako samostatné modely.
4. Přidat vedení mezi sousedními uzly do dynamického řešiče a samostatné testy časové/prostorové konvergence.
5. Ověřit Ergun a Wakao korelaci proti jejich rozsahům platnosti a definicím bezrozměrných čísel.
6. Přidat ventilátorovou mapu a úplné započtení pomocné elektřiny.
7. Implementovat vícevrstvou izolaci a segmentovaný LMTD/pinch výměník.
8. Připravit experimentální validační protokol a měřicí datový formát.


## 8. Výměník — LMTD a pinch

ESO přidává `eso/heat_exchanger.py` pro jednofázový ustálený výměník s konstantními tepelnými kapacitními toky. Tepelný výkon se numericky řeší z rovnice:

`Q = UA × LMTD`

kde pro protiproud a souběh jsou koncové teplotní rozdíly definovány podle příslušného uspořádání. Řešič používá omezené bisekční hledání a respektuje minimální koncové teplotní přiblížení (pinch), maximální výkon a termodynamický limit.

**Rozsah:** jednofázové médium, konstantní cp a UA, ustálený stav. Zatím není modelována změna cp s teplotou, fázová změna, tlaková ztráta, tepelná kapacita stěny ani prostorové rozložení v loži. Výměník zatím není napojen na `SandThermalPlant`, protože jeho aktuální rozhraní neobsahuje primární průtok a tepelnou kapacitu primárního média.

**Akceptační testy:** obě strany mají nezávislou energetickou bilanci; protiproud a souběh nejsou považovány za ekvivalentní; minimální přiblížení a maximální výkon se nesmějí překročit.


## 9. Křivka vodivosti částic a λ_eff(T)

`eso/sand_properties.py` nyní obsahuje `SandThermalConductivityCurve` s teplotními body, zdrojem, metodou měření, kvalitativním štítkem a zákazem extrapolace. `eso/sand_thermal_conductivity.py` nabízí `packed_bed_effective_conductivity_at_temperature`, která kombinuje tuto křivku s teplotně závislou vodivostí vzduchu a ZBS korelací.

**Důležité omezení:** v repozitáři zatím není ověřená křivka tepelné vodivosti konkrétního filtračního písku. Jednotkové testy používají syntetickou křivku `ASSUMED_SCREENING`; výsledky se nesmí vydávat za materiálovou charakteristiku skutečného písku. Funkce zatím počítá stagnující ZBS vodivost, nikoli kompletní směrově závislou axiální disperzi při proudění.

## 10. Vícevrstvá válcová izolace

`eso/thermal_insulation.py` obsahuje ustálený radiální model válce: logaritmický tepelný odpor každé soustředné vrstvy a vnější konvekční odpor. Vypočítá tepelné ztráty, teploty na rozhraních a energetické reziduum.

**Omezení:** proměnné křivky vrstev se řeší iterativně při střední teplotě každé vrstvy; předepsaná vnitřní povrchová teplota. Model je bez čelních ztrát, tepelného mostu, kontaktního odporu, vnějšího sálání a tepelné kapacity stěny. Zatím není přímo spojen s λ_eff(T) pískového lože.


## 11. Ventilátorová charakteristika

`eso/fan_performance.py` zavádí zdrojově označenou křivku průtok–tlak–celková účinnost a bisekční řešení pracovního bodu proti tlakové ztrátě lože podle Ergunovy rovnice a dalším zadaným ztrátám.

**Omezení:** testovací křivky jsou syntetické. Pro reálný výpočet je nutná křivka výrobce pro konkrétní ventilátor, otáčky, hustotu a jasná definice statického/celkového tlaku. Model zatím není automaticky zapojen do časové simulace; pracovní bod lze vypočítat a předat jako hmotnostní průtok.


## 12. Enthalpická bilance vzduchu

`eso/air_properties.py` nyní integruje lineárně interpolovanou tabulku (c_p(T)) do měrné entalpie vzduchu a umí ji invertovat na teplotu. Hlavní packed-bed řešič aktualizuje teplotu vzduchu z entalpického toku a vypočítává intervalový výstup z průměrné entalpie. Externí elektrický vzduchový ohřívač používá stejnou entalpickou funkci pro limitní i skutečnou výstupní teplotu.

Nízkoteplotní rozšíření pod 300 K používá konstantní (c_p) při 300 K a musí být označeno jako screeningová aproximace. Nad 1200 K je extrapolace odmítnuta. Korelace přestupu Nu/Pr a efektivní tepelná kapacita pro výpočet účinnosti výměny zatím používají vlastnosti na střední teplotě filmu; lokální uzlové vlastnosti jsou další zpřesnění.


## 13. Spojený radiální model pískového lože a izolace

`calculate_sand_bed_cylindrical_heat_loss` v `eso/thermal_insulation.py` řeší ustálenou radiální tepelnou ztrátu přes válcovou vrstvu pískového lože, jejíž λ_eff se počítá ze ZBS modelu a z dodané křivky λ_p(T), následovanou vícevrstvou izolací a vnější konvekcí. Vnitřní teplota je předepsaná; průsečík toku ložem a izolací se řeší bisekcí. Volitelně lze do λ_eff přidat párový šedý radiační odhad s explicitní mezerou a view factorem.

**Omezení:** model je radiální a ustálený, používá jednu střední teplotu pro ZBS vodivost a konstantní vodivosti izolačních vrstev. Neřeší axiální tepelné ztráty, víko/dno, tepelné mosty, časovou kapacitu stěny ani radiální teplotní pole. Je to první fyzikálně propojený screeningový model, nikoli kompletní transientní řešič.


## Nové zdroje pro axiální disperzi a nezávislý benchmark λ(T)

### Axiální disperze plynu

- Wakao, N.; Kagei, S. (1982), *Heat and Mass Transfer in Packed Beds*, Gordon and Breach. Kniha obsahuje experimentální a modelové zpracování axiální tepelné disperze v náplňových ložích. Bibliografický záznam: https://books.google.com/books?id=Ya5hzOgC05wC
- Fernández-Torrijos, M.; Sobrino, C.; Almendros-Ibáñez, J. A. (2017), *Simplified model of a dual-media molten-salt thermocline tank with a multiple layer wall*, Solar Energy 151, 146–161, DOI: https://doi.org/10.1016/j.solener.2017.04.072. Článek uvádí dvoufázovou formulaci a vztahy pro axiální vodivost tekutiny/pevné fáze; jeho aplikační systém je roztavená sůl a křemenec, proto se vztah nepovažuje za automaticky validovaný pro vzduch a filtrační písek.
- Přehled korelací: *Effective thermal conductivities in packed beds: Review of correlations and its influence on system performance* (Applied Thermal Engineering, 2020): https://www.sciencedirect.com/science/article/pii/S135943111933532X

V kódu jsou nyní dostupné dvě oddělené cesty: piecewise fluid-phase model podle nízko-/vyššího Re a Wakao–Kagei vztah pro axiální disperzi plynu λ_ax = λ_g (7 + 0,5 Re Pr). Uživatel musí zvolit korelaci odpovídající fluidu, geometrii a rozsahu Re. Axiální vodivost pevné fáze zůstává samostatný explicitní vstup; nesmí se automaticky zaměnit s radiální ZBS vodivostí.

### Naměřená referenční křivka silica-sand bed

- Verheijen, O. S. (2003), *Thermal and chemical behavior of glass forming batches*, TU Eindhoven PhD thesis, DOI: https://doi.org/10.6100/IR565202. Sekce 4.5.1, rovnice 4.41, uvádí měřenou efektivní vodivost silica-sand bed s bulk density 1605 kg/m³: λ_eff = 0,235 + 3,07×10⁻⁴ T, T v K, v rozsahu přibližně 273–1273 K. PDF: https://pure.tue.nl/ws/portalfiles/portal/2075516/200311763.pdf

Tato křivka je v repozitáři implementována pouze jako literatura benchmark pro test korelace ZBS. Není to intrinsická vodivost částice a není to konkrétní bazénový filtrační písek.
