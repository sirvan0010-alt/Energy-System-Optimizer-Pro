# Optimalizace stratifikované vodní nádrže

**Implementace:** `eso/optimization/water_tank.py` a `eso/optimization/oemof_adapter.py`  
**Fyzikální autorita:** `eso/water_tank_stratified.py`  
**Jednotky:** kW_th, kWh_th, °C, W/K.

## Propojení s optimalizátorem

`WaterTankOptimizationSpec` propojuje existující `StratifiedWaterTankSpec` s oemof/HiGHS. Nádrž se připojuje na tepelnou sběrnici společně s tepelným čerpadlem a tepelným odběrem. Každý fyzický uzel má samostatný nabíjecí sink, vybíjecí source a teplotní stavovou proměnnou v optimalizačním modelu.

Optimalizátor zohledňuje:
- samostatnou teplotu každé vrstvy od dna k horní části;
- objemovou tepelnou kapacitu vody;
- teplotní meze každého uzlu;
- tepelné ztráty každého uzlu podle jeho UA;
- vedení mezi sousedními uzly se stejnými stabilizačními podkroky jako fyzikální model;
- zachování stabilního pořadí teplotních vrstev;
- celkový limit nabíjecího a vybíjecího výkonu;
- binární zákaz současného nabíjení a vybíjení nádrže.

LP používá přesnou lineární stavovou rovnici pro uvedený rozsah modelu. Po optimalizaci se hodinové výkony jednotlivých uzlů přehrají funkcí `simulate_stratified_water_tank`. Výsledek se vrátí pouze tehdy, pokud souhlasí teploty uzlů, není odmítnuté nabíjení ani neuspokojený odběr a bilanční reziduum zůstane pod tolerancí. Nejde o volnou iteraci s aproximovaným „tepelným SOC“ – fyzikální replay je povinná akceptační brána.

## Platnost a omezení lineárního dispatch modelu

Aby stavová rovnice přesně odpovídala stávajícímu modelu, kontrakt nyní vyžaduje:
- hodinové kroky;
- okolní teplotu nejvýše rovnou minimální provozní teplotě nádrže;
- stabilně stratifikovaný počáteční profil;
- UA ztrátu v jednom kroku, která nepřekročí dostupnou energii nad minimální teplotou.

Vedení je převedeno na lineární matici odpovídající explicitním podkrokům fyzikálního modelu. LP zachovává monotónní pořadí vrstev; případný plán, který by vyžadoval inverzní promíchání, není přijat. Neznámé UA ani vlastnosti izolace se nedoplňují univerzálními odhady – vstupy musí přijít z geometrického návrhu a doložených materiálových dat, nebo být označeny jako screening.

## Co není implementováno

Tato integrace záměrně nepředstírá hydrauliku. Neřeší hmotnostní průtoky, rychlostní pole, difuzory, entrainment, spirály/výměníky, recirkulaci, tlakové ztráty, potrubí, tepelné mosty, vnitřní konvekci, hygienu TV ani ochranu proti opaření. Tyto prvky vyžadují samostatný hydraulický model a zdrojové parametry. Není zatím vynucen koncový stav nádrže na konci ročního horizontu; pro provozní plánování bude potřeba rolling horizon nebo koncová hodnota/omezení.

Testy ověřují 8760hodinový dispatch, tepelnou sběrnici, nabíjení a vybíjení, stratifikaci, UA ztráty, teplotní limity, fyzikální replay a energetickou bilanci. Syntetické testovací parametry ověřují software, nikoli konkrétní výrobek či instalaci.
