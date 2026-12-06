# Rozdělení DC výkonu FVE mezi odporový ohřev a střídač

**Implementace:** `eso/pv_dc_diversion.py`  
**Jednotky:** kW DC, kW AC, V, A.  
**Stav:** deterministický model rozdělení výkonu na společné DC sběrnici; nikoli model MPP panelu nebo dynamiky MPPT.

## Vstupy

- hodinový dostupný výkon na společné DC sběrnici;
- skutečné/namodelované napětí této sběrnice;
- požadovaný výkon na svorkách topné větve;
- účinnost DC/DC převodu a proudové, minimální/maximální napěťové a výkonové limity topné větve;
- účinnost a maximální DC příkon střídače;
- zdroj parametrů převodníků.

## Priorita a bilance

Funkce `allocate_pv_dc_link_power` přiděluje DC výkon nejprve topné větvi. Příkon DC/DC převodníku je omezen požadavkem na výstupu, účinností, maximálním vstupním výkonem a součinem napětí a proudu. Zbytek je nabídnut střídači, jehož vstup omezuje vlastní maximální DC výkon. Pokud napětí leží mimo pracovní okno DC/DC převodníku, topná větev se vypne. Zbytek se vykáže jako omezený/nevyužitý DC výkon.

V každé hodině platí:

`P_DC,dostupný = P_DC,topná + P_DC,střídač + P_DC,omezený`

Ztráty DC/DC a střídače jsou vykázány odděleně. AC výstup střídače se nikdy nesčítá s jeho DC vstupem jako další zdroj.

## Důležité hranice modelu

- Vstupní výkon a napětí jsou hodnoty na společné DC sběrnici za FV stringovým pracovním bodem. Nejde automaticky o součet jmenovitých výkonů panelů.
- Elektrickou kompatibilitu stringu a MPPT kontroluje samostatný modul `eso/pv_electrical.py` na základě datasheetů.
- Model zatím nepočítá I–V křivky, sledování MPP, rychlost regulace, dynamiku střídače, izolaci, obloukové poruchy ani síťové ochrany.
- Vstupy musí popisovat jeden společný zdroj DC výkonu. Nelze do samostatného AC profilu znovu vložit tutéž část výroby.
- Účinnosti a limity jsou povinné explicitní parametry. Testovací hodnoty nejsou doporučením pro konkrétní zařízení.

Tento výpočet není elektroprojektem. Skutečné zapojení DC větve vyžaduje návrh a ověření kvalifikovanou osobou a nezávislé certifikované ochrany.
