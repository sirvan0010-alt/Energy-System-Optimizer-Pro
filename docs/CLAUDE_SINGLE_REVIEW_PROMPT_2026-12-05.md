# Jediný externí kritický review — Energy-System-Optimizer-Pro

Jsi nezávislý seniorní reviewer energetického modelování, fyzikálních simulací, Python/Windows distribuce a open-source licencí. Nechci potvrzení našeho plánu. Chci najít jeho slabiny a doporučit lepší postup.

## Repo a aktuální stav
- Repo: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro
- Větev: feat/multi-technology-storage-core
- PR #1: https://github.com/sirvan0010-alt/Energy-System-Optimizer-Pro/pull/1 (open, draft; neslučovat)
- Aktuální head při přípravě zadání: e8a7072d1754e1beca0322f83c27317108b0f24e
- Zásadní dokument: docs/TECHNICAL_INTEGRATION_PLAN.md\nNový konsolidovaný audit a rozhodnutí: docs/ENGINE_AUDIT_DECISIONS_2026-12-05.md
- Detailní předání: docs/AI_HANDOFF.md
- Audit: docs/ENGINE_INTEGRATION_AUDIT_2026-12-05.md
- POC výsledky: integrations/sam/POC_RESULTS.md, integrations/sam/PVWATTS_POC_RESULTS.md, docs/BREOS_POC_RESULTS_2026-12-05.md

## Cíl produktu
Bezplatná, open-source, vendor-neutral Windows desktop aplikace pro návrh a optimalizaci energetických systémů rodinných domů, chat, malých provozů a off-grid objektů. Uživatel nemá instalovat Python ani vývojářské nástroje. Aplikace má kombinovat FVE, baterie, tepelná čerpadla, elektrickou a tepelnou akumulaci, řízení, ekonomiku a chronologickou autonomii. Jádro musí zůstat lehké a použitelné offline; těžké výpočtové enginy mohou být volitelné. Vodík je výslovně a trvale mimo rozsah projektu — nenavrhuj jej ani jako alternativu.

## Dosavadní ověřené skutečnosti
- Hlavní CI (testy + Ruff), volitelný BREOS smoke test a volitelný SAM/PySAM smoke test pro aktuální head f58b597b90b996f4c22ea07a647a83372ec92c8b skončily úspěšně. To potvrzuje běh testů a instalaci/spuštění na Windows runneru, nikoli fyzikální validaci.
- NLR-PySAM 8.0.0: Windows x64 / CPython 3.11.9. Běží rezidenční bateriový model a PVWatts V8. Bateriový SOC diagnostický test měl MAE 0,69193 procentního bodu, ale účinnost ESO byla odvozena z RTE SAM — výsledek je kalibrovaná diagnostika, nikoli nezávislá validace. PVWatts test používal syntetické počasí, nikoli skutečný TMY.
- BREOS 0.8.1: Windows x64 / CPython 3.11.9. Smoke test PV + baterie proběhl pro DC i AC coupling na 168 h syntetických dat. Kontroly účetních energetických bilancí prošly, ale nejde o ověření fyzikální přesnosti.
- ESO deklaruje Python >=3.10, BREOS vyžaduje >=3.11.5. BREOS proto nesmí bez rozmyslu zvýšit minimální verzi jádra.
- Současný vlastní model vody je jednouzlový; písek je lumped model. Tyto modely jsou jen baseline, nikoli detailní fyzikální návrh.
- EnergyPlus nabízí stratifikovaný vodní zásobník; Modelica Buildings má stratifikované tanky a vyžaduje kompilátor/solver nebo FMU runtime.
- Modelica Sand má deklarovanou závislost na Buildings 9.0.0 a je nutné ověřit kompatibilitu i relevanci pro domácí stacionární nízkoteplotní zásobník.
- OpenTerrace má konflikt licence: LICENSE.txt obsahuje GPL-3.0, pyproject.toml/PyPI uvádí MIT. Je blokován pro distribuci do vyjasnění autorem.
- Žádný externí engine zatím není schválen pro produkční distribuci.

## Plán, který máš zkritizovat
1. Ověřit SAM/PySAM a BREOS pro PV a baterie.
2. Ověřit EnergyPlus a Modelica Buildings pro vodní nádrž.
3. Ověřit Modelica Sand a OpenTerrace pro písek.
4. Provést reprodukovatelné benchmarky se stejnými vstupy, jednotkami, časem a hranicemi energetických toků.
5. Teprve poté navrhnout ESO-owned normalizované adaptéry.
6. Nad adaptéry postavit vlastní chronologický dispatch, optimalizaci, ekonomiku a uživatelské rozhraní.
7. Těžké enginy držet mimo povinné závislosti a pro Windows distribuci změřit velikost, výkon, paměť a provoz bez internetu.

## Tvoje jediná hlavní otázka
**Je tento technický a produktový plán správně navržený, v jakých bodech je chybný nebo zbytečně složitý a jaký je nejkratší bezpečný a technicky obhajitelný postup od současného stavu k funkční bezplatné Windows aplikaci?**

Odpověz jako jeden ucelený nezávislý audit. Konkrétně:
1. Zhodnoť, zda má smysl integrovat SAM i BREOS, nebo zvolit jeden engine; odděl PV, bateriovou fyziku, dispatch a ekonomiku.
2. Zhodnoť, zda je vhodnější EnergyPlus, Modelica Buildings, nebo jiný existující open-source model pro domácí stratifikovanou vodní nádrž. Posuď headless Windows provoz a distribuci.
3. Zhodnoť relevanci Modelica Sand pro stacionární zásobník a OpenTerrace pro packed-bed. U OpenTerrace neobcházej licenční konflikt.
4. Prověř, zda je pořadí prací správné. Navrhni konkrétní rozhodovací brány a co lze bezpečně odložit.
5. Navrhni nejmenší realistický benchmark, který přinese skutečný důkaz kvality — nikoli jen další smoke test. Uveď přesná vstupní data, hranice, metriky a předem stanovené tolerance.
6. Navrhni jednoduchou, ale dlouhodobě stabilní integrační architekturu a verzovaný kontrakt mezi jádrem a volitelnými enginy. Upozorni na jednotky, časové značky, stavové proměnné, intervalové vs okamžité výkony, chybové stavy a reprodukovatelnost.
7. Kriticky zhodnoť Windows instalátor pro uživatele bez Pythonu. Co má být součástí balíčku, co oddělený worker a co volitelné stažení?
8. Uveď licence a redistribuční rizika jen podle konkrétních primárních zdrojů a přesných verzí/commitů.
9. Dej závěrečné rozhodnutí ADOPT / ADAPT / REFERENCE_ONLY / REJECT pro každý engine.
10. Sepiš konkrétní roadmapu na 3–5 následujících technických iterací. Každá iterace musí mít měřitelný výstup a kritérium dokončení.

## Pravidla pro review
- Needituj repozitář a netvrď, že jsi něco spustil, pokud jsi to skutečně nespustil.
- Rozlišuj source inspection, publikovanou validaci a vlastní numerický test.
- U každého důležitého tvrzení připoj primární zdroj, verzi a pokud možno immutable commit/tag.
- Nepřidávej další knihovny jen proto, že existují. Uveď jejich konkrétní přínos a cenu v komplexitě.
- Nezaměňuj roční energetickou bilanci za hodinovou autonomii.
- Nezaměňuj tepelnou energii (kWh_th) s elektrickou (kWh_e).
- Nepovažuj shodu dvou modelů za důkaz správnosti, pokud oba nemají nezávislou referenci.
- Pokud jsou podklady nedostatečné, napiš přesně co chybí a navrhni nejmenší ověřovací experiment.
- Buď přísný. Lepší je doporučit zjednodušení nebo vyřazení kandidáta než rozšiřovat projekt bez důkazu.

Výstup má být v češtině nebo angličtině, strukturovaný, s jednoznačným doporučením a bez obecných marketingových frází.

## Přístup ke zdrojům — důležité pro Claude
Claude v tomto pracovním prostředí nemá přístup do GitHub repozitáře. Uživatel proto musí do Claude nahrát tyto tři soubory jako přílohy: `docs/CLAUDE_REVIEW_BUNDLE_2026-12-05.md`, `docs/CLAUDE_SINGLE_REVIEW_PROMPT_2026-12-05.md` a `docs/ENGINE_AUDIT_DECISIONS_2026-12-05.md`. Nežádej Claude, aby tvrdil, že četl live GitHub. Má kontrolovat dodané snapshoty a audit; pokud v balíčku něco chybí, musí to označit jako neověřené a vyžádat přesný soubor/commit.
