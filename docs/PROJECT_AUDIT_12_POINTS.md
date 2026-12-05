# Nezávislý audit projektu – 12 bodů

**Datum:** 5. 12. 2026  
**Revidované repozitářové stavy:** `main`, `feat/multi-technology-storage-core` a navazující otevřené draft PR #3 až #7.  
**Účel:** nezávislé technické a produktové posouzení; nejde o certifikaci fyzikálních modelů ani o potvrzení, že otevřené PR jsou součástí vydané verze.

## 1. Celkové hodnocení

Projekt má smysluplný a odlišitelný záměr: bezplatný, otevřený a česky použitelný nástroj pro návrh domácího energetického systému, který propojí elektřinu, teplo, akumulaci, tarify a řízení domu. Vize je hodnotná, ale současný rozsah je příliš široký pro malý vývojový tým. Hlavním rizikem není nedostatek technologií v katalogu, nýbrž předčasné spojování mnoha modelů, jejichž přesnost a datový původ nejsou stejně dobře ověřené.

**Závěr:** pokračovat, ale řídit vývoj po ověřitelných vertikálních řezech. Nejdříve důvěryhodný hodinový model FVE + spotřeba + síť + baterie + jednoduché teplo, potom další technologie. Písková baterie má zůstat samostatným výzkumným modulem, dokud nebude ověřena experimentálními daty.

## 2. Skutečný stav repozitáře

### Veřejná výchozí větev `main`

- Veřejný repozitář, MIT.
- Základní Python balíček a Streamlit konfigurátor.
- `pyproject.toml` ve výchozí větvi obsahuje jako runtime závislost pouze Streamlit.
- Pokročilý chronologický dispatch, PVGIS, pvlib, pokročilé úložiště a detailní pískový model nejsou součástí `main`.
- Dokumentace architektury na `main` stále popisuje roční a záměrně jednoduchý screening.

### Vývojová větev `feat/multi-technology-storage-core`

Na této větvi je výrazně více práce, ale je předmětem otevřeného draft PR #1, který není sloučen do `main`:

- sdílený kontrakt modelů a bilance;
- hodinový dispatch elektřiny a tepla;
- baterie, lumped písek a voda;
- tepelné zdroje včetně tepelného čerpadla, elektrického kotle a LPG;
- větrná křivka a první pvlib PVWatts model;
- archivované PVGIS TMY pro referenční Prostějov;
- první laboratorní UI a testy.

### Písková větev a navazující PR

- PR #3 přidává transientní 1D packed-bed model, vzduchový ohřev, topné architektury, výměník, tlakové ztráty a ventilátor. Je otevřený draft.
- PR #4 až #7 jsou navazující draft PR, nikoli součást `main`.
- PR #5 řeší adaptivní podkroky, ochranu ohřevu bez průtoku, teplotní limity, tlakové ztráty a sféricitu.
- PR #6 řeší status při nízkém Reynoldsově čísle a konvergenční studii.
- PR #7 přidává trasovatelný datový základ cp(T) a entalpie, ale výslovně jej zatím nepřipojuje k vlastnímu časovému řešiči pískového lože.
- Při kontrole PR #3 byl nalezen syntaktický problém s escapovanými znaky nového řádku v importu `eso/sand_battery.py`. Oprava byla zapsána do headu PR #3 jako commit `feaba0fc2aca6f4f30ef1fd0358e836a00b7a7dc`. Nový CI běh pro tento commit se při auditu nepodařilo potvrdit; poslední doložený běh před opravou selhal při sběru testů. Opravu proto nelze označit za CI ověřenou.
- PR #4–#7 jsou založené na starších head SHA před opravou PR #3. Opravy je nutné přenést/rebaseovat do navazující větve, jinak se v posledním řetězci nemusí projevit.

**Zásadní pravidlo:** otevřené PR, zelené CI ani energetická bilance samy o sobě neprokazují fyzikální správnost.

## 3. Silné stránky

1. **Rozsah problému je praktický:** domácnost potřebuje propojit FVE, spotřebu, baterii, ohřev vody, tepelné čerpadlo, tarify a řízení.
2. **Vendor-neutral přístup:** vhodný pro porovnávání různých výrobců a technologií.
3. **Správné oddělení elektřiny a tepla:** projekt již výslovně rozlišuje kWh_e a kWh_th.
4. **Chronologický základ:** na vývojové větvi existuje hodinový dispatch, což je podstatně lepší než roční poměrová bilance.
5. **Energetické reziduum:** modely vykazují bilanční odchylku; to usnadňuje hledání účetních chyb.
6. **Práce s reálnými daty:** archivace PVGIS TMY a hashů je dobrý základ reprodukovatelnosti.
7. **Nezávislé referenční nástroje:** SAM/PySAM, EnergyPlus a Modelica jsou posuzovány jako reference, nikoli bezmyšlenkovitě přidávané runtime závislosti.
8. **Bezpečnostní hranice:** dokumentace správně ponechává ochrany a bezpečnostní interlocky v certifikovaném zařízení a lokálním řízení.
9. **Důraz na dohledatelnost:** materiálové vlastnosti a nejistoty se začínají oddělovat podle původu.
10. **Cílový produkt je jasný:** bezplatná samostatná Windows aplikace bez nutnosti instalovat Python.

## 4. Slabiny a nedostatky

### Produktové

- Záběr zahrnuje příliš mnoho domén: FVE, vítr, baterie, voda, písek, vytápění, tarify, EV, PLC/HEMS, off-grid a optimalizaci.
- Není ještě uzavřen jeden kompletní uživatelský scénář od zadání domu po ověřený report.
- Streamlit laboratoře nejsou finální desktopové rozhraní.
- Není dokončen import spotřebních profilů, tarifikace a uživatelský projektový workflow.

### Modelové a datové

- PVGIS TMY pro jeden referenční bod není víceletý klimatický soubor ani validace pro libovolnou adresu.
- Porovnání pvlib–SAM s rozdílem přibližně 1,99 % je diagnostika dvou modelů, nikoli ověření proti měřenému FV systému.
- Bateriové chemické předvolby jsou ilustrativní; nejsou výrobkovým modelem ani modelem stárnutí.
- Voda je zatím v hlavní větvi především jedno-uzlová; chybí stratifikace, směšování a reálné porty.
- Lumped písek v dispatchi není totéž co transientní packed-bed model.
- Pískový model potřebuje experimentální teplotní profily, materiálová data konkrétního písku, tlakové ztráty celého okruhu, teplotně závislé vlastnosti vzduchu a ověření konvergence.
- NIST cp(T) je referenční čistý α-křemen, nikoli certifikát bazénového filtračního písku. NREL zveřejňuje DSC křivku komerčního silica sand, ale ne plnou surovou numerickou tabulku.
- Roční a hodinové simulace zatím nejsou propojeny do validovaného víceletého plánování s výpadky a degradací.
- Ekonomika, výměny zařízení, degradace, servisní náklady a citlivost cen nejsou dostatečně kompletní.
- Část roadmapy je označena jako hotová na úrovni prototypu, ale ne na úrovni nezávisle validovaného modelu.

### Kvalita kódu a release

- Některé starší části mají nekonzistentní formátování a příliš kompaktní zápis.
- Ne všechny modely mají stejnou strukturu metadat, časových intervalů, stavů a chyb.
- CI je nutné posuzovat podle přesného SHA; výsledek staršího commitu se nesmí přenášet na novější.
- Chybí hotová Windows instalace otestovaná na čistém počítači.
- Je nutné hlídat kompatibilitu a licence všech knihoven a externích enginů.

## 5. Konkurence a alternativy

| Projekt | Silná stránka | Co z toho plyne pro ESO |
|---|---|---|
| HOMER Pro | Komplexní návrh mikrosítí, optimalizace, dispatch, ekonomika a citlivosti | Přímý konkurent pro hybridní/off-grid systémy; ESO nemá soutěžit šíří funkcí před validací. |
| NREL REopt | Optimalizace velikosti a hodinového dispatch DER, ekonomika a odolnost při výpadcích; dostupné web/API/open-source cesty | Významná bezplatná reference pro FVE, vítr, baterie a resilience. |
| NREL SAM | Detailní techno-ekonomické modely PV a baterií, degradace a výměny | Vhodný benchmark pro PV/baterie, ne nutně runtime jádro ESO. |
| PyPSA | Otevřený optimalizační framework pro více energetických nosičů, úložiště, síťová omezení a scénáře | Kandidát na optimalizační backend po stabilizaci ESO modelového API. |
| oemof.solph | Otevřený generátor LP/MILP modelů energetických systémů | Alternativa pro optimalizaci, nikoli hotové domácí UI a fyzikální modely všech komponent. |
| Akkudoktor EOS | Domácí energetika, baterie, tepelné čerpadlo, spotřebiče a automatizace | Blízký konkurent v domácím EMS; ESO může být více zaměřen na návrh celého systému a tepelnou akumulaci. |
| PVGIS / pvlib | Solární zdroje a výpočet PV výkonu | Referenční data a knihovny, nikoli kompletní návrhový produkt. |

**Konkurenční závěr:** nelze vyhrát počtem funkcí. Reálná šance je v jednoduchém českém workflow, transparentních předpokladech, lokálních tarifech, propojení elektřiny a tepla, možnosti porovnat různé technologie a ve srozumitelném reportu. Písková baterie může být odlišovací modul, ale jen po validaci.

## 6. Reálná konkurenční výhoda

Doporučené odlišení:

- český jazyk, české distribuční tarify NT/VT a lokální ekonomika;
- snadné porovnání FVE + baterie + tepelné čerpadlo + TUV + EV;
- jednotné srovnání elektrických a tepelných toků;
- výslovné oddělení ověřených, odhadovaných a uživatelských dat;
- transparentní chronologické simulace a exportovatelný report;
- samostatná laboratoř pokročilé tepelné akumulace (voda, písek, PCM);
- lokální/offline použití a bezplatná distribuce.

Toto odlišení je zatím produktová hypotéza, nikoli prokázaná tržní výhoda. Je nutné ji ověřit rozhovory s uživateli a testem reálných projektů.

## 7. Doporučená technická architektura

Zachovat **modulární monolit**, nikoli předčasné mikroslužby.

1. **UI:** Streamlit pouze jako prototyp; finální desktop GUI vybrat až po uzavření datového kontraktu.
2. **Application services:** validace projektu, orchestrace scénářů, export reportů.
3. **Domain:** technologie, fyzikální limity, tarify, náklady, kompatibilita a provenance.
4. **Simulation kernel:** časové osy UTC, intervalové toky, stavové veličiny a jednotky.
5. **Component models:** samostatné moduly PV, baterie, voda, písek, tepelné zdroje a vítr.
6. **Dispatch:** oddělená elektrická a tepelná sběrnice s explicitními konverzemi.
7. **Optimization adapter:** nejprve jednoduchý ověřitelný solver; později PyPSA/oemof za stabilním rozhraním.
8. **Reference adapters:** SAM/PySAM, EnergyPlus a Modelica pro testy a golden data, ne povinné runtime závislosti.
9. **Catalog:** verzované parametry s jednotkou, zdrojem, datem, geografií, nejistotou a licencí.
10. **Persistence:** verzované JSON scénáře, hash vstupů a reprodukovatelné výsledky.
11. **Reporting:** technické a ekonomické výstupy s varováními a úrovní jistoty.
12. **Distribution:** zabalená Windows aplikace, offline core, reprodukovatelný build a SBOM.

Každý model musí implementovat stejný kontrakt: validace vstupů, jednotky, počáteční stav, intervalové vstupy, výstupní stav, ztráty, bilance, status a metadata modelu. Energetické reziduum je kontrola účetní uzávěrky, nikoli fyzikální validace.

## 8. Doporučený desetifázový plán

| Fáze | Cíl | Kritérium dokončení |
|---|---|---|
| 1. Základy a kontrakty | jednotky, čas, scénáře, provenance, stabilní API | validované schéma, testy a reprodukovatelný scénář |
| 2. Vstupy lokality a profilů | adresa/mapový bod, PVGIS, počasí, odběr, tarify | import 8 760 hodin a kontrola úplnosti |
| 3. PV a baterie | fyzika, SOC, limity, účinnost, degradace | analytické případy a nezávislé reference |
| 4. Tepelné systémy | TUV, stratifikace, TČ, kotle, distribuce | uzavřené bilance a porovnání s EnergyPlus/reference |
| 5. Písková akumulace | cp(T), entalpie, vzduch/tube, tlak, ztráty | experimentální porovnání a konvergenční kritéria |
| 6. Chronologický systémový dispatch | elektřina, teplo, síť, zdroje, výpadky | referenční scénáře bez skrytých energetických zdrojů |
| 7. Dimenzování a optimalizace | kapacity, výkony, CAPEX/OPEX, Pareto | ověřené malé případy a vysvětlené optimum |
| 8. Katalog a automatizace | zařízení, kompatibilita, HDO, Loxone/LOGO/HA | validované záznamy a bezpečnostní hranice |
| 9. UI a reporty | průvodce, srovnání, technický/finanční report | uživatelské testy na skutečných scénářích |
| 10. Windows release a údržba | instalátor, offline režim, licence, SBOM, aktualizace | čistá VM instalace, test odinstalace a reprodukovatelný release |

## 9. Prvních 20 prioritních úkolů

1. Zmrazit jeden referenční scénář rodinného domu v ČR (vstupy, profily, tarif, FVE, baterie, TČ, TUV).
2. Zavést verzované scenario JSON a hash všech vstupů.
3. Sjednotit časové intervaly, jednotky a stavové řady v každém modelu.
4. Přidat testy validace časových řad, chybějících hodin, přestupného roku a časových pásem.
5. Ověřit elektrickou a tepelnou bilanci na ručně spočitatelných případech.
6. Ověřit PV model proti analytickým mezním případům a nezávislým měřeným datům.
7. Rozložit rozdíl pvlib–SAM na transpozici, teplotu, DC a inverter část.
8. Porovnat baterii proti nezávislým datasheetům pro více C-rate, teplot a SOC oken.
9. Oddělit chemii článku od konstrukce článku; Li-pol není samostatná chemie.
10. Přidat teplotní a C-rate vliv na účinnost a degradaci baterie.
11. Implementovat víceuzlovou stratifikovanou vodní nádrž.
12. Porovnat vodní nádrž s EnergyPlus referenčními scénáři.
13. U pískového modelu sjednotit větev PR #3–#7 a odstranit staré syntaktické/integrační odchylky.
14. U pískového modelu dokončit digitizaci NREL DSC křivky s označením APPROXIMATE_DIGITIZED nebo získat měření konkrétního média.
15. Provést časovou a prostorovou konvergenci na několika scénářích; 400/500 uzlů označovat pouze jako numerickou referenci.
16. Ověřit nízké Reynoldsovo číslo a teplotně závislé vlastnosti vzduchu; mimo rozsah korelace vracet explicitní status.
17. Získat experimentální data teplotních průběhů packed-bed a validovat outlet, thermocline i uloženou energii.
18. Teprve po validaci připravit adaptér pískového modelu pro celý dispatch.
19. Udělat malé referenční optimalizační případy, ověřit solver a citlivost na ceny.
20. Zabalit minimální vertikální produkt do Windows instalátoru a otestovat na čisté offline VM.

## 10. Technická obtížnost a hlavní rizika

| Oblast | Obtížnost | Riziko | Poznámka |
|---|---|---|---|
| Časové řady, jednotky, bilance | vysoká | vysoké | chyba v časové sémantice kontaminuje celý systém |
| PV a baterie | střední až vysoká | vysoké | mnoho vstupních předpokladů a modelových rozdílů |
| Stratifikovaná voda | střední až vysoká | střední/vysoké | míchání, porty, tepelné ztráty a výměník |
| Packed-bed písek | velmi vysoká | velmi vysoké | přenos tepla, tlak, proudění, materiál, experiment a bezpečnost |
| Optimalizace | vysoká | vysoké | optimální výsledek může být důsledkem chybného modelu |
| Tarify a ekonomika | střední až vysoká | vysoké | české regulované složky, změny ceníků a investiční horizont |
| Automatizace | vysoká | velmi vysoké | kompatibilita zařízení, kyberbezpečnost a bezpečnostní interlocky |
| Windows distribuce | střední | střední | závislosti, velikost, aktualizace, podpis a offline instalace |

Největší systémové riziko je **falešná přesnost**: program může vytvořit detailní grafy a optimalizované výsledky, které vypadají věrohodně, ale stojí na neověřených předpokladech. Každý výsledek proto musí zobrazit úroveň důvěry a citlivost na klíčové parametry.

## 11. Má smysl pokračovat?

**Ano, ale ne v současné šíři najednou.**

Doporučené MVP:
- český rodinný dům nebo chata;
- PVGIS + pvlib FVE;
- hodinová spotřeba a český tarif;
- síť, import/export a výpadek;
- LFP baterie s doložitelnými parametry;
- tepelné čerpadlo a jedno-uzlová TUV jako první baseline;
- srovnání několika scénářů a technický report.

Písek, detailní vodní stratifikace, větrník, EV/V2H, pokročilá optimalizace a PLC integrace pokračují jako samostatné moduly až po ověření předchozí vrstvy. Neznamená to jejich zrušení, ale řízení pořadí a rizika.

**Vodík zůstává mimo rozsah projektu.** Stejně tak topný olej, solární termické kolektory a kogenerace/bioplynová kogenerace; LPG zůstává povolený.

## 12. Celkové skóre a zdůvodnění

Skóre je kvalitativní expertní odhad podle aktuálně kontrolovaných artefaktů, nikoli statistické měření.

| Kritérium | Skóre / 10 | Důvod |
|---|---:|---|
| Produktová vize | 8 | reálná potřeba a dobré propojení elektřiny/tepla |
| Potenciální odlišení | 7 | české domácí workflow a tepelná akumulace |
| Stav `main` | 2 | základní prototyp, nikoli hotový návrhový nástroj |
| Stav vývojových větví | 6 | významný pokrok, ale řada draft PR a otevřených validačních bran |
| Fyzikální validace | 3 | některé analytické a cross-engine testy, málo experimentálních dat |
| Architektura | 7 | modulární monolit a oddělení domén je správný směr |
| Testovatelnost | 6 | testy a CI existují, ale CI ověřuje kód, nikoli predikční přesnost |
| Produktová připravenost | 2 | chybí kompletní workflow, instalátor a uživatelské ověření |

**Celkové skóre současné realizace: 4,5/10.**  
**Potenciál při důsledném dokončení a validaci: 7,5/10.**

Nejvyšší priorita není přidat další technologie. Je to uzavřít jeden důvěryhodný scénář, prokázat jeho správnost nezávislými daty a teprve potom rozšiřovat modely. Skóre je předběžné a mění se podle skutečného stavu konkrétního commitu; neznamená, že otevřené PR jsou již vydanou součástí programu.
