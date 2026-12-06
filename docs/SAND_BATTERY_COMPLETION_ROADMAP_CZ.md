# Plán dokončení pískové baterie

Aktualizováno: 6. 12. 2026  
Navazuje na výpočetní základ v PR #3–#8. Tento plán je samostatná pracovní větev navazující na PR #8; žádný z předchozích stacked PR se neslučuje automaticky.

## Cílový výsledek

Písková baterie bude dokončena jako samostatný technologický modul Energy System Optimizer Pro. Uživatel zadá potřebu tepla, dostupný zdroj a výkon nabíjení, požadovanou teplotu dodávky, prostor a provozní omezení. Program navrhne srovnatelné varianty a následně je ověří detailní fyzikální simulací. Výstup vždy rozliší dodavatelská typická data, laboratorně naměřená data konkrétní šarže, publikovaná referenční data jiného materiálu, korelace a jejich rozsah platnosti, screeningové předpoklady a chybějící údaje s nejistotami.

Program nesmí vydávat screeningový výsledek za validovaný konstrukční návrh ani bezpečnostní projekt.

## Pracovní fáze a akceptační kritéria

| Fáze | Rozsah | Akceptační kritérium | Stav |
|---|---|---|---|
| 0. Základ a audit | Zafixovat výchozí SHA, CI, rozhraní modelů, bilance a limity | Auditní zpráva s konkrétními chybami a reprodukovatelnými testy | Probíhá |
| 1. Materiálový katalog | Katalog obchodních frakcí, zdroje, rozsahy hustoty, chemie a zrnitost; oddělit cp(T), lambda částic a lambda lože | Žádná vlastnost bez zdroje; neznámé tepelné vlastnosti zůstávají None; výběr materiálu nezaměňuje typ dat | První část implementována |
| 2. Automatický návrhář | Napojit katalog a křivky do návrháře; hmotnost, objem, geometrie, izolace, teplotní okno, ztráty, topení, ventilátor a výměník | Stejné vstupy pro tři varianty; transparentní cílová funkce; návrh respektuje teplotní rozsahy a datovou jistotu | Otevřeno |
| 3. Fyzika lože | Audit ZBS, radiální/axiální vedení, sálání, přestup, disperze, teplotně závislý vzduch, vlhkost a tlakové ztráty | Analytické limity, zdrojové korelace, konvergence a nezávislé referenční případy | Částečně implementováno |
| 4. Zařízení a hydraulika | Reálná křivka ventilátoru, tlaková síť, ohřívač, potrubí, výměník a sekundární okruh | Pracovní bod v rozsahu výrobních dat; úplná bilance pomocné elektřiny a tepla | Částečně implementováno |
| 5. Dynamika a cyklování | Nabíjení/vybíjení, klidové ztráty, stratifikace/termoklina, částečné cykly, provozní strategie | 8760 h dispatch + detailní transientní kontrolní běhy; energie na hranicích systému | Otevřeno |
| 6. Bezpečnostní a konstrukční screening | Teploty, gradienty, expanze, vlhkost/pára, plášť, izolace, prostupy, elektrický ohřev a poruchové stavy | Výslovné limity, hazard register a povinné nezávislé hardwarové ochrany; žádné falešné „certifikováno“ | Částečně implementováno |
| 7. Kalibrace a validace | Laboratorní charakterizace šarže a testovacího lože, měřicí plán, oddělené validační cykly | Nezávislá data, nejistoty, MAE/RMSE/bias a reprodukovatelné reporty | Čeká na fyzická data |
| 8. Integrace do ESO | Projektový průvodce, roční orchestrátor, ekonomika, export reportu | Automatické porovnání tří variant ve stejném ročním profilu; bez dvojího započítání energie | Částečně napojeno |
| 9. Uvolnění | Dokumentace, testy, CI, reprodukovatelné příklady a omezení | Všechny software gates PASS; fyzické gates jasně označené podle dostupnosti měření | Nezahájeno |

## Konkrétní pořadí technických úkolů

### A. Materiálová data
1. Rozšířit katalog o skutečné výrobky a frakce s odkazy na dodavatele.
2. U každé položky držet částicovou hustotu, sypnou hustotu jako interval, zrnitostní distribuci, chemii a vlhkost odděleně.
3. Neodvozovat cp(T) z jedné univerzální hodnoty ani lambda(T) z jiné šarže bez explicitního štítku reference.
4. Přidat import DSC/TGA a měření efektivní vodivosti lože; uložit ID šarže, metodu, nejistotu a původní soubor.
5. Materiálový výběr musí odmítnout návrhový režim, pokud chybí kritické tepelné křivky; povolit pouze jasně označený screening.

### B. Automatický návrhář
1. Nahradit duplicitní hard-coded materiály v sand_autodesign.py katalogem.
2. Umožnit volbu automaticky / upřednostnit / povinně / již instalováno / vyloučit.
3. Pro každou variantu dopočítat užitečnou kapacitu z entalpie a dostupného teplotního okna, nikoli z univerzálního cp.
4. Zahrnout objemovou geometrii lože, sypnou hustotu a interval nejistoty.
5. Navrhnout izolaci po vrstvách a vyčíslit stacionární i přechodové ztráty.
6. Dimenzovat topný výkon, průtok, ventilátor, tlakovou ztrátu a výměník.
7. Definovat varianty ekonomická / kompromisní / vysoká autonomie matematicky, ne pouze násobením autonomie 0,5×/1×/2×.
8. Vysvětlit neproveditelnost, pokud nabíjecí výkon, prostor, teplotní limit nebo výměník nesplní zadání.

### C. Fyzikální jádro a nezávislé kontroly
1. Nezávisle zkontrolovat jednotky, znaménka a hranice všech bilancí.
2. Oddělit elektrický příkon, teplo dodané do písku, energii uloženou v loži, teplo dodané do domu, ztráty a pomocnou spotřebu.
3. Zajistit, aby bilanční reziduum nebylo tautologicky odvozeno ze stejných interních členů.
4. Doplnit teplotně závislé vlastnosti vzduchu lokálně pro každý uzel a časový krok.
5. Oddělit radiální stagnující vodivost, axiální disperzi, vedení pevné fáze a radiaci; zamezit dvojímu započtení.
6. Doplnit vliv široké zrnitostní distribuce, sphericity, kanálkování a obtoku jako nejistotu, dokud není validovaný detailní model.
7. Ověřit Ergun/Wakao korelace v jejich doložených rozsazích a přidat varování mimo ně.
8. Segmentovat výměník při výrazné změně cp/teploty a ověřit pinch.
9. Provést časovou a prostorovou konvergenci na více geometriích, zrnitostech, průtocích a cyklech.
10. Ověřit roční model proti detailní transientní simulaci na vybraných obdobích.

### D. Bezpečnost a reálná stavba
1. Zpracovat hazard register pro přehřátí, ztrátu průtoku, poruchu ventilátoru, zkrat topení, ztrátu čidel, vlhkost a páru.
2. Oddělit softwarové varování od hardwarového bezpečnostního řetězce.
3. Uvést, že tlaková nádoba, elektrická instalace, požární ochrana, izolace, podpěry a prostupy vyžadují odborný návrh a příslušné posouzení.
4. Žádné automatické doporučení provozu nad materiálovými limity nebo bez ověřených ochranných prvků.

## Definition of Done

**Softwarově dokončeno:** všechny výše uvedené výpočty a integrace jsou implementovány, mají testy, CI běží na přesném SHA, výsledky jsou reprodukovatelné a výstupy obsahují původ dat a nejistotu.

**Materiálově ověřeno:** existují laboratorní křivky konkrétního materiálu/šarže v celém provozním teplotním rozsahu a měřená efektivní vodivost naplněného lože.

**Experimentálně validováno:** model je kalibrován na jedné sadě cyklů a ověřen na oddělených nezávislých cyklech; souhlasí teplotní profily, výkon, průtok, tlaková ztráta a nezávislá energetická bilance.

Tyto tři úrovně se nesmějí sloučit do jediného zeleného štítku „hotovo“. Software může být připraven k použití pro screening, i když čeká na fyzické měření, ale musí to uživateli jasně ukázat.


---

## Rozšíření společné metodiky: vodní akumulace a fotovoltaika

Písková baterie zůstává samostatným technologickým modulem, ale její metodika dat, dimenzování a validace se bude sdílet s dalšími částmi ESO. Vodní nádrž a fotovoltaika nesmějí vzniknout jako duplicitní paralelní výpočty, pokud už v projektu existuje použitelný základ.

### E. Akumulační nádrž vody

**Existující základ:** `eso/advanced_storage.py` již obsahuje `WaterTank`, `size_water_tank` a hodinovou simulaci `simulate_water_tank`. `eso/thermal_insulation.py` obsahuje výpočet radiálního prostupu vícevrstvou válcovou izolací. Nový modul `eso/water_tank_design.py` tyto části rozšiřuje o geometrii svislé válcové nádrže a samostatné ztráty pláště, horního a spodního víka.

**Další práce:**
1. Vytvořit zdrojově dohledatelný katalog izolačních materiálů: minerální a skelná vlna, PIR/PUR, elastomerické izolace a další vhodné výrobky podle teplotního rozsahu. U každého výrobku evidovat lambda(T), tloušťku, teplotní limit, nasákavost, pevnost, stárnutí, cenu a výrobní list.
2. Nezaměňovat laboratorní lambda materiálu za výsledný součinitel prostupu celé nádrže. Započítat válcovou geometrii, víka, plášť, tepelné mosty, podpěry a prostupy.
3. Přidat optimalizaci skladby a tloušťky izolace s cílovou funkcí: roční tepelné ztráty, pořizovací cena, vnější rozměry a návratnost. Bez doložených cen má být výstup pouze energetické porovnání.
4. Rozšířit jednouzlový model o víceuzlovou stratifikaci, nabíjecí/vybíjecí výměník, průtoky, směšování a potrubní ztráty.
5. Oddělit teplo uložené v nádrži od elektrického příkonu topení nebo tepelného čerpadla.
6. Zpracovat provozní limity: maximální teplota, tlak, expanze, ochrana proti opaření, hygienický režim TV a ochrana proti legionelle podle zvoleného systému.

**Akceptační kritéria:** analytické ověření válcové a deskové tepelné vodivosti, monotonicita (silnější izolace při stejných podmínkách nesmí zvyšovat vypočtené ztráty), nezávislá bilanční kontrola a porovnání se štítkovou ztrátou skutečné nádrže, pokud bude k dispozici.

### F. Fotovoltaické panely a rozmístění

**Existující základ:** `eso/pv.py` používá pvlib/PVWatts pro hodinovou výrobu a `eso/pvgis.py` zpracovává meteorologická data PVGIS. V repozitáři jsou archivované TMY podklady pro Prostějov. Model výroby je oddělený od nového geometrického modulu `eso/pv_layout.py`, který z rozměrů panelu a plochy hledá nejlepší obdélníkové rozmístění v orientaci portrait/landscape.

**Další práce:**
1. Přidat katalog konkrétních panelů: výrobce/model, délka, šířka, výkon Pmax, účinnost, teplotní koeficient Pmax, napětí/proud, bifacialita, hmotnost, mechanické limity, záruky, zdroj a datum.
2. Účinnost kontrolovat proti vztahu Pmax/(plocha × 1000 W/m²); nesoulad s výrobcem uvést jako datovou chybu, ne tiše přepsat.
3. Rozmístění rozšířit z obdélníku na více střešních rovin, překážky, zakázané zóny, okraje, servisní koridory, rozteče řad a pozemní konstrukce.
4. Optimalizovat nejen počet panelů, ale také instalovaný kWp, roční AC výrobu z PVGIS/pvlib, stínění, clipping, DC/AC poměr a ekonomiku.
5. Přidat elektrické kontroly stringů: Voc při minimální teplotě, Vmp, Isc, MPPT rozsahy, maximální DC napětí/proud, počet paralelních stringů a kompatibilitu střídače.
6. Výsledky jasně rozlišit: geometricky se vejde, elektricky kompatibilní, staticky ověřeno a povoleno k realizaci. První výsledek neznamená automaticky ostatní.
7. Pro střechu a pozemek použít odlišné limity konstrukce, sklonu, orientace, rozestupů a přístupových cest.

**Akceptační kritéria:** testy známých obdélníkových rozmístění, kontrola obou orientací, žádné překrytí modulů, dodržení odstupů, validace rozměrů a výkonu a propojení geometrického výsledku s hodinovým modelem výroby.

### G. Společný standard kvality dat

Každý katalogový parametr musí mít jednotku, zdroj, datum, typ důkazu a nejistotu. Rozlišujeme minimálně `MANUFACTURER_DATASHEET`, `OFFICIAL_DATASET`, `MEASURED_BATCH`, `LITERATURE_REFERENCE` a `ASSUMED_SCREENING`. Parametr bez důvěryhodného zdroje může být zadán uživatelem, ale nesmí se vydávat za ověřený výrobek.

### Aktuální implementační stav rozšíření

- [x] Znovu použít existující model vodní nádrže a obecný výpočet vícevrstvé válcové izolace.
- [x] Přidat první geometrii tepelné ztráty vodní nádrže: bok, horní a spodní víko.
- [x] Přidat obdélníkový layout panelů pro portrait/landscape.
- [x] Přidat základní testy monotonicity izolace a geometrického rozmístění.
- [ ] Doplnit katalog reálných izolačních výrobků z technických listů.
- [ ] Doplnit katalog FV panelů a střídačů s elektrickými parametry.
- [ ] Rozšířit geometrii o více rovin, překážky a stínění.
- [ ] Rozšířit vodní nádrž o stratifikaci a dynamické ochlazování z geometrických ztrát.
- [ ] Provést nezávislou validaci a spustit CI nad novým HEAD.
