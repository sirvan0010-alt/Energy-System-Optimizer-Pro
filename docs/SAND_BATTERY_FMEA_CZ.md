# Písková baterie — předběžná analýza rizik (FMEA/HAZID)

**Účel:** seznam nebezpečí, která musí být řešena při návrhu reálného zásobníku. Jde o předběžný softwarový podklad, nikoli certifikovanou FMEA, HAZOP, požárně-bezpečnostní posouzení ani projekt tlakového zařízení.

## Základní pravidlo

Simulátor nesmí určovat univerzální bezpečné limity pro všechny nádoby, topná tělesa, izolace a materiály. Limity musí pocházet z návrhu konkrétního zařízení, datasheetů výrobců, výpočtu pevnosti, příslušných norem a posouzení odborně způsobilou osobou. Software může vyhodnocovat zadané limity a odhalovat nesoulad, ale nesmí být jedinou bezpečnostní ochranou.

## Předběžná FMEA

| Nebezpečí / porucha | Možná příčina | Možný následek | Detekce v modelu / měření | Požadovaná ochrana / reakce |
|---|---|---|---|---|
| Vlhký písek při vysoké teplotě | Nedostatečné vysušení, zatékání, kondenzace | Tvorba páry, lokální tlak, poškození konstrukce | Měření vlhkosti, teplotní čidla, tlak | Řízené vysušení, odvod páry, tlakové posouzení, blokace ohřevu |
| Překročení teploty písku | Porucha regulace, chybný senzor, zaseknutý stykač | Degradace materiálu, poškození pláště/izolace, požár | Více nezávislých čidel a limitní model | Nezávislý hardwarový omezovač, bezpečné odpojení |
| Přehřátí pláště nebo izolace | Tepelný most, nedostatečná izolace, lokální hotspot | Poškození izolace, požár okolních konstrukcí | Vícebodová teplotní měření | Konstrukční odstupy, vhodné materiály, teplotní ochrany |
| Přehřátí topného tělesa | Malý průtok, ztráta kontaktu, nevhodné povrchové zatížení | Selhání tělesa, elektrický oblouk, požár | Teplota pláště, proud, výkon, průtok | Samostatná ochrana tělesa, průtokové blokování, správné dimenzování |
| Výpadek ventilátoru / čerpadla | Porucha motoru, napájení, mechanické zablokování | Lokální přehřátí a ztráta přenosu tepla | Otáčky, diferenční tlak, průtok, proud motoru | Okamžité odpojení topení, bezpečný doběh/odvod tepla |
| Nadměrná tlaková ztráta | Zanesení, zhutnění, změna zrnitosti, uzavřená klapka | Přetížení ventilátoru, nedostatečný průtok, tlakové namáhání | Diferenciální tlak a průtok | Limity ventilátoru, tlaková ochrana, servisní odstávka |
| Přetlak nádoby | Ucpaný odvod, pára z vlhkosti, tepelná roztažnost plynu | Deformace nebo destrukce nádoby | Tlakové čidlo | Konstrukční tlakové posouzení, certifikovaný pojistný prvek, odvod |
| Neplatné teplotní čidlo | Přerušený vodič, drift, špatné umístění | Regulace podle chybné teploty | Plausibility check, redundantní čidla | Bezpečný stav při poruše čidla, diagnostika a výměna |
| Velký teplotní gradient | Nerovnoměrný průtok, lokální ohřev, kanálkování | Mechanické napětí a lokální degradace | Vícebodové teplotní pole | Omezení rampy, rozdělovací prvky, konstrukční validace |
| Fázová přeměna křemene | Provoz v okolí přeměny alfa/beta | Objemová změna a cyklické mechanické namáhání | Materiálová identifikace a teplotní měření | Materiálová volba, teplotní limit, cyklická zkouška |
| Ztráta napájení | Výpadek sítě, porucha měniče | Zastavení nuceného proudění a regulace | Stav napájení, průtok, teplotní trend | Bezpečné odpojení, pasivní odvod tepla, záložní napájení dle návrhu |
| Selhání izolace / pronikání vody | Stárnutí, netěsnost, mechanické poškození | Růst tepelných ztrát, vlhkost, degradace | Teplotní trend, vlhkostní čidla, inspekce | Vhodné krytí, kontrola izolace, údržba |

## Softwarové kontroly v ESO

Modul `eso/sand_safety.py` nyní vyhodnocuje zadané provozní limity a umí:
- vyhlásit TRIP při překročení limitu teploty lože, pláště, tlaku, gradientu nebo vlhkosti;
- vyhlásit TRIP při požadavku na topení bez potvrzeného průtoku/ventilátoru;
- označit neplatná čidla a vstupní hodnoty;
- vydat WARNING při neznámé vlhkosti při vysoké teplotě, neověřeném teplotním gradientu nebo provozu v oblasti přeměny křemene;
- vrátit `safe_to_operate=False`, pokud existuje jakýkoliv TRIP nebo WARNING.

Tento software pouze vyhodnocuje zadaný stav. Není zapojen do reálného hardwarového odpojování a není bezpečnostním PLC.

## Co musí dodat návrh skutečného zařízení

1. Geometrie, materiál a pevnostní výpočet nádoby.
2. Konstrukční tlak a návrh odvodu/pojistného zařízení, pokud je nádoba tlakově namáhána.
3. Datasheety izolace, těsnění, kabelů, průchodek a topných elementů pro skutečnou teplotu.
4. Výpočet teplotních polí a tepelných mostů včetně víka, dna a podpor.
5. Posouzení vlhkosti, sušení a odvodu vodní páry.
6. Nezávislé hardwarové teplotní a průtokové blokace.
7. Elektrická ochrana, uzemnění, izolace, stykače a bezpečné odpojení.
8. Požární a provozní posouzení místa instalace.
9. Zkoušky teplotních cyklů, těsnosti a provozu při poruše.
10. Plán údržby, kalibrace čidel a kontrolních intervalů.

## Stav

Předběžná softwarová kontrola existuje. Konstrukční limity, reálné materiálové zkoušky a hardwarové ochrany nejsou tímto dokumentem ani kódem potvrzeny.
