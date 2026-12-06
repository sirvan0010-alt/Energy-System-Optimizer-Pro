# Elektrické topné spirály ve vodní nádrži

**Implementace:** eso/optimization/electric_heaters.py, eso/optimization/oemof_adapter.py  
**Tepelná autorita:** eso/water_tank_stratified.py přes eso/optimization/water_tank.py  
**Jednotky:** kW_e, kW_th, kWh, °C, měna/kWh.

## Co model umí

Model podporuje libovolný počet nezávisle definovaných elektrických topných těles v jedné stratifikované nádrži. Každé těleso má vlastní:
- název a druh napájení;
- výkon v kW_e;
- index teplotního uzlu nádrže (odspodu, index 0);
- výslovně zadanou celkovou účinnost převodu vstupního elektrického výkonu na teplo dodané do příslušného uzlu;
- volitelný hodinový profil dostupnosti 0 až 1.

Jsou podporovány dvě oddělené napájecí cesty:

| Typ | Elektrická sběrnice | Zdroj | Chování |
|---|---|---|---|
| DC_PV | samostatná DC-PV sběrnice | pv_dc_available_kw | DC výkon může spotřebovat pouze DC topné těleso |
| AC_GRID | společná AC sběrnice | AC FVE a distribuční síť | Optimalizátor rozhoduje mezi AC FVE a sítí podle dostupnosti a hodinové ceny |

Topné těleso může být v libovolném uzlu nádrže. Lze tedy modelovat například spodní DC spirálu pro přebytky FVE, prostřední AC spirálu a horní AC spirálu pro rychlý dohřev. Tepelný výkon každého tělesa vstupuje přímo do vybraného uzlu fyzikálního modelu; neztrácí se informace o výšce tělesa.

## Zadání tarifů

Nízký a vysoký tarif se zadává hodinovou řadou grid_import_price_per_kwh. Pro jednoduchý dvoutarifní režim se do ní vloží cena nízkého tarifu v příslušných hodinách a cena vysokého tarifu v ostatních hodinách. Stejné rozhraní podporuje i dynamické hodinové ceny.

Cena se vztahuje na odběr ze sítě. AC topné těleso může využít také dostupnou AC výrobu FVE, která má v tomto modelu nulový mezní náklad. Pokud není dostatek AC výroby, může optimalizátor odebrat elektřinu ze sítě v mezích grid_import_limit_kw. Tepelné těleso je plynule modulovatelné od nuly do dostupného výkonu; minimální výkon, hystereze, spínací životnost a stykačová logika zatím modelovány nejsou.

## DC FVE a zákaz dvojího započítání

pv_available_kw představuje výkon FVE dostupný na AC sběrnici po střídači. pv_dc_available_kw představuje samostatně vyčleněný výkon na DC vstupu DC topné větve. Tyto profily musí popisovat **nepřekrývající se části výroby**. Nesmí se do obou řad vložit stejný výkon panelů.

Optimalizátor drží DC a AC sběrnici odděleně. DC zdroj je připojen pouze k DC topným tělesům, takže DC výkon nemůže současně napájet AC spotřebu. AC bilance se počítá samostatně a kontroluje se proti součtu AC FVE, sítě, baterie, spotřeby, tepelného čerpadla a AC spirál. DC bilance se kontroluje proti DC topným tělesům.

V aktuálním kontraktu je pv_dc_available_kw výkon dostupný na vstupu modelované DC topné větve. Ztráty MPPT/DC regulátoru, kabeláže a dalších výkonových prvků proto musí být již zahrnuty do tohoto profilu, případně do výslovně doložené celkové účinnosti tělesa. Program zatím nepočítá stringy, napětí, proudy, pracovní bod panelů, MPPT rozsah ani dynamiku regulátoru. Tyto kontroly patří do samostatného PV elektrického návrhu a musí být doplněny před konkrétní realizací.

## Fyzikální vazba na nádrž

Elektrický příkon tělesa se násobí jeho explicitně zadanou účinností a vzniklý tepelný výkon se přičte do zvoleného uzlu. Optimalizační stavová rovnice používá tento výkon ve stejném uzlovém modelu jako vedení mezi vrstvami a UA ztráty. Po výpočtu se celý plán přehraje fyzikální funkcí simulate_stratified_water_tank. Výsledek se odmítne při nesouladu teplot, odmítnutém nabíjení, neuspokojeném odběru nebo bilanční chybě.

Aktuální lineární optimalizační omezení zachovává stabilní pořadí vrstev v každém kroku. Spirála v dolní vrstvě proto může mít omezený výkon, pokud by lokální ohřev obrátil teplotní pořadí. Fyzikální simulátor sice umí sousední inverzní vrstvy promíchat, ale optimalizační LP zatím nemá ekvivalentní konvektivní směšovací formulaci. Pro spolehlivou optimalizaci dolního tělesa bude potřeba doplnit tuto nelineární/piecewise vazbu; do té doby je nutné výsledek ověřit fyzikálním replayem a nepovažovat každý zadaný výkon spirály za automaticky využitelný.\n\nNádrž lze provozovat i bez tepelného čerpadla: hodinový heat_demand_kw může být kryt vybíjením nádrže a její nabíjení může zajišťovat AC/DC topné těleso. Pokud je současně zadáno heat_pump_cop, zůstává k dispozici i tepelné čerpadlo.

## Jemnější fyzikální replay spodní spirály

Fyzikální simulátor nyní nabízí parametr `mixing_substeps_per_timestep`. Při hodnotě vyšší než 1 se lokální tepelný výkon aplikuje po menších částech a po každé části se vyhodnotí nestabilní teplotní pořadí a gravitační promíchání. Tím lze ověřit citlivost teplotního profilu na časové rozlišení a omezit artefakt, kdy se celý hodinový příkon vloží do spodního uzlu a promíchání nastane až na konci hodiny.

Jde stále o víceuzlový screeningový model. Neřeší detailní konvekční proud kolem konkrétní geometrie spirály. Optimalizační LP nadále používá hodinový lineární stav a stabilní pořadí vrstev; jemnější fyzikální podkrokování je dostupné pro nezávislou simulaci a konvergenční kontrolu, nikoli jako automaticky ekvivalentní optimalizační omezení. Výsledky obou modelů se nesmějí zaměňovat.

## Příklad konfigurace

    from eso.optimization.electric_heaters import ElectricHeaterSpec

    heaters = [
        ElectricHeaterSpec(
            name="spodni_dc_fve",
            supply_type="DC_PV",
            node_index=0,
            rated_power_kw=1.5,
            efficiency=0.97,
        ),
        ElectricHeaterSpec(
            name="horni_ac_sit",
            supply_type="AC_GRID",
            node_index=2,
            rated_power_kw=2.0,
            efficiency=0.99,
        ),
    ]

    # DispatchInput receives:
    # pv_available_kw: AC generation after inverter
    # pv_dc_available_kw: separate DC allocation for the DC heater branch
    # grid_import_price_per_kwh: hourly low/high tariff or spot price
    # electric_heaters: heaters

Hodnoty v příkladu jsou pouze ukázkou syntaxe, nikoli doporučením pro skutečné zařízení.

## Navazující DC a dimenzovací moduly\n\n- `eso/pv_dc_diversion.py` rozděluje dostupný výkon společné DC sběrnice mezi odporovou topnou větev a střídač, respektuje napěťový/proudový/výkonový limit, účinnosti a vykazuje omezený výkon a ztráty.\n- `eso/optimization/tank_heater_sizing.py` provádí předběžné energetické dimenzování objemu a příkonu z uživatelem zadané denní potřeby, teplotního rozsahu, nabíjecího okna a účinnosti.\n- `docs/PV_DC_DIVERSION_CZ.md` a `docs/WATER_TANK_HEATER_SIZING_CZ.md` popisují předpoklady a hranice těchto výpočtů.\n\n## Co zatím není zahrnuto

- Elektrický návrh DC větve: napětí, proudy, stringy, MPPT, DC odpojování, jištění, obloukové poruchy a kabelové ztráty.
- Přímé propojení PV stringů s regulátorem konkrétního výrobce ani jeho regulační charakteristika.
- Automatické rozdělení jedné fyzické FV elektrárny mezi DC ohřev a AC střídač. Rozdělení musí být vstupem a nesmí se překrývat.
- Minimální výkon, diskrétní stupně, PWM, hystereze, teplotní čidla, spínací životnost a poruchové režimy spirál.
- Bezpečnostní termostaty, havarijní odpojení, stykače, proudové chrániče, DC odpojovače, jištění, ochrana proti chodu nasucho a certifikace.

Model není elektroprojektem ani bezpečnostním řídicím systémem. Skutečná instalace musí mít nezávislé certifikované ochrany a být navržena a ověřena kvalifikovanou osobou. Testy s umělými profily ověřují software, nikoli konkrétní spirálu, regulátor, FV string nebo nádrž.
