# Univerzální model sypkých médií pro tepelnou akumulaci

**Stav:** technický screening a návrhová metodika; nikoli certifikovaný návrh. Dokumentace je česky, zdrojový kód a API anglicky.

## Šest oblastí práce

### 1. Fyzikální vlastnosti materiálů

Katalog odděluje materiál od zrnitosti. Stejný křemičitý materiál může být filtrační písek, hrubší písek, štěrk nebo drť. Hodnoty jsou referenční přibližně při uvedené teplotě; nejsou konstantami pro celý rozsah 20–1000 °C.

První katalog zahrnuje křemičitý písek/křemen, křemenec, čedič, žulu, pískovec, vápenec, oxid hlinitý, litou žáruvzdornou keramiku a magnetit. Další kandidáti k průzkumu: olivínový písek, keramzit, šamot, slévárenský písek, keramické kuličky a průmyslové vedlejší produkty. Bez přesného složení a teplotních dat jim zatím nepřiřazujeme výchozí hodnoty.

Pro přesný model musí být cp funkcí teploty: Q = m × integrál cp(T) dT. Současný model používá konstantní cp jako screening. Křemen má alfa-beta přeměnu poblíž 573 °C a jeho tepelná kapacita se s teplotou mění. Nelze extrapolovat pokojovou hodnotu cp až do 1000 °C.

### 2. Zrnitost a proudění

Zrnitost je nezávislý vstup v metrech. Model používá Ergunovu rovnici pro tlakovou ztrátu a Wakao-style korelaci pro přestup tepla. Jemná frakce může mít vyšší povrch, ale také mnohem vyšší tlakovou ztrátu a spotřebu ventilátoru. Hrubá frakce může mít nižší tlakovou ztrátu, ale horší přestup tepla a širší teplotní frontu.

Srovnávat je třeba při stejné hmotnosti, výšce lože, pórovitosti, průtoku a teplotách. Pro reálný návrh potřebujeme D10/D50/D90, tvar zrn, podíl jemných částic a změřenou pórovitost; jediný průměr je aproximace.

### 3. Nádoba, izolace a výměník

Geometrie počítá objem částic, objem lože, průřez a vnitřní průměr válce z hmotnosti, hustoty, pórovitosti a výšky. Nezahrnuje volný prostor, podpěry, rošt, potrubí, výměník, dilatační spáry ani tloušťku stěny.

Model musí rozlišovat: (A) odporový ohřívač vzduchu + ventilátor + potrubí v loži; (B) nepřímý trubkový výměník v médiu; (C) chráněný odporový článek v samostatném kanálu; (D) externí vzduchový plénum/definované kanály. Izolace se hodnotí přes U, plochu a teplotní rozdíl. Jednouzlový exponenciální model odhaduje odstávkové ztráty. Tepelné mosty, radiální vedení, záření, dilatace, napětí, těsnění a požární ochrana zatím nejsou plně řešeny.

### 4. Dlouhodobá simulace

Stávající packed-bed solver počítá uzlové teploty při nabíjení/vybíjení a chladnutí při nulovém průtoku. Pro 24 hodin, 7 a 30 dní se použije nulový průtok a odpovídající časový krok. Výstup musí ukázat nejen zbytkovou energii, ale také teplo dosažitelné nad minimální teplotou topného okruhu. Jednouzlový odhad je screening, nikoli náhrada validovaného 1D/2D modelu.

### 5. Ekonomika

Výpočet přijímá ceny zadané uživatelem: materiál/kg, nádoba a izolace, ohřívač a výměník, životnost, diskont, servis, elektřina ventilátoru a roční skutečně využitelné teplo. Výstup zahrnuje CAPEX, anualizovaný CAPEX, OPEX a orientační náklad na kWh dodaného tepla (LCOH).

Nezahrnuje automaticky DPH, financování, dotace, cenu elektřiny pro nabíjení, záložní zdroj, výměnu komponent ani distribuční ztráty. Cena samotného písku nesmí zastínit cenu nádoby, izolace, ohřevu a výměníku.

### 6. Integrace do energetického systému

Detailní packed-bed solver nelze nahradit ideálním zásobníkem s kapacitou kWh. Dispatch potřebuje výkonové limity, vstupní/výstupní teploty, průtok, směr proudění, spotřebu ventilátoru a ohřívače a dostupnost tepla.

Další integrační krok je explicitní adaptér pro každý interval: přijmout přebytek elektřiny nebo požadavek na teplo; omezit nabíjení výkonem ohřívače a maximální teplotou; počítat příkon ohřívače a ventilátoru; při vybíjení hlídat výstupní teplotu a výkon výměníku; předat kWh_th, kWh_e, ztráty a neuspokojenou poptávku; zachovat chronologii a energetickou bilanci. Do systémové optimalizace se detailní model zapojí až po ověření proti experimentálním datům.

## Referenční hodnoty pro screening

| Médium | Hustota částic kg/m³ | cp kJ/kg/K | λ W/m/K | Teplota dat |
|---|---:|---:|---:|---:|
| Křemičitý písek | 2650 | 0,837 | 1,402 | 25 °C |
| Křemenec | 2576 | 0,818 | 5,2 | 25 °C |
| Čedič | 2768 | 0,852 | 2,1 | 25 °C |
| Žula | 2643 | 0,860 | 3,0 | 25 °C |
| Pískovec | 2482 | 0,775 | 2,7 | 25 °C |
| Vápenec | 2600 | 0,810 | 2,2 | 25 °C |
| Oxid hlinitý | 3984 | 0,759 | 33,4 | 25 °C |
| Litá keramika | 3500 | 0,866 | 1,4 | 25 °C |
| Magnetit | 4890 | 0,745 | 5,6 | 100 °C |

## Zdroje

- NREL, Economic Long-Duration Electricity Storage, report 84728: https://www.nrel.gov/docs/fy23osti/84728.pdf
- Energies 2024, 17(14), 3544, přehled vlastností hornin a keramických médií: https://www.mdpi.com/1996-1073/17/14/3544
- Georgousis et al. (2025), Comprehensive review on packed-bed sensible heat storage, Journal of Energy Storage 121, 116516: https://doi.org/10.1016/j.est.2025.116516
- Hänchen, Brückner & Steinfeld (2011), experimentálně ověřený model packed-bed: https://doi.org/10.1016/j.applthermaleng.2010.10.034

Tabulkové hodnoty slouží pro prvotní porovnání. Pro konkrétní médium je nutné znát mineralogii/složení, vlhkost, distribuci zrn, cp(T), vodivost, objemové změny a odolnost při cyklování.
