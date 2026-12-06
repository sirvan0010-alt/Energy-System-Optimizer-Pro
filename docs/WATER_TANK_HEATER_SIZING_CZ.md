# Předběžné dimenzování vodní nádrže a topných spirál

**Implementace:** `eso/optimization/tank_heater_sizing.py`  
**Jednotky:** kWh_th, kW_e, litry, K.

## Vstupy

Uživatel zadá denní potřebu užitečného tepla, použitelný teplotní rozsah nádrže, dostupné hodiny pro nabíjení, účinnost topné větve, rezervu, počet spirál a případné limity existující nádrže či elektrického příkonu. Hustota a měrná tepelná kapacita vody jsou explicitní vstupy; výchozí hodnoty představují běžné referenční vlastnosti vody, nikoli data konkrétní nádrže.

## Výpočet

Potřebná akumulační energie:

`E = Q_den × (1 + rezerva)`

Využitelná energie na litr:

`e_l = ρ × cp × ΔT / 3 600 000`

Potřebný objem:

`V_l = E / e_l`

Potřebný elektrický příkon při nabíjení:

`P_e = E / (t_nabíjení × η)`

Příkon na jedno těleso je celkový příkon dělený zadaným počtem stejně dimenzovaných těles.

## Výběr z katalogových velikostí

Funkce `enumerate_tank_heater_designs` přijímá seznam dostupných objemů nádrží, jmenovitých výkonů spirál a počtů těles. Vrátí pouze kombinace, které splní energetickou kapacitu a požadované nabíjecí okno. Z nich ponechá Pareto frontu podle objemu nádrže a instalovaného elektrického výkonu. Nezavádí vlastní cenové váhy ani nepředstírá, že větší nádrž nebo vyšší příkon jsou vždy ekonomicky lepší.

Pro skutečný výběr se musí dodat katalogové rozměry, ceny, přípustné výkony, elektrické limity a hydraulická kompatibilita.

## Omezení

Jde o první energetické dimenzování. Nezohledňuje nevyužitelný objem, stratifikaci, teplotní spád výměníku, hydrauliku, souběh odběrů, stojaté ztráty, výkonovou regulaci ani skutečnou výkonovou křivku topného tělesa. Výsledek proto není automatickým výběrem výrobku ani potvrzením, že se zařízení vejde do konkrétní nádrže a elektroinstalace.

Pro konečný návrh musí následovat hodinová simulace, geometrická kontrola, elektrická kompatibilita a ověření konkrétních výrobních dat.
