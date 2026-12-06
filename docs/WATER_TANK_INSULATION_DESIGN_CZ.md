# Návrh izolace akumulační nádrže vody

## Co již projekt obsahuje

- `eso/advanced_storage.py`: objemové dimenzování, jednouzlový model teploty, nabíjení, odběr a základní ztráty.
- `eso/thermal_insulation.py`: vícevrstvá radiální tepelná vodivost válcových vrstev.
- `eso/water_tank_design.py`: první geometrický výpočet stojatých ztrát válcové nádrže přes boční plášť, horní víko a spodní dno.

## Výpočet

Pro válcovou nádrž se vnitřní poloměr odvodí z objemu a výšky:

`r_i = sqrt(V / (pi H))`

Boční plášť používá válcový tepelný odpor více vrstev a vnější konvekci. Horní a spodní víko se počítají jako rovinné vrstvy s vedením a vnější konvekcí. Celková ztráta je součtem tří částí.

Výstup obsahuje:
- rozměry nádrže před a po boční izolaci;
- tepelnou ztrátu bokem, horním víkem a dnem;
- celkovou ztrátu ve W;
- ekvivalentní součinitel ztráty W/K.

## Omezení první verze

Jde o ustálený screening při jedné teplotě vody. Nezahrnuje plášť a jeho tepelnou kapacitu, tepelné mosty, podpěry, potrubí, příruby, vnitřní přestup, radiaci, stratifikaci ani přechodové ochlazování. U teplotně závislých vlastností víka se používá zjednodušené vyhodnocení při střední teplotě vrstvy. Výsledky nejsou náhradou štítkových ztrát ani certifikace nádrže.

## Další vývoj

1. Katalog skutečných izolačních produktů a jejich lambda(T), teplotní limity, vlhkost, mechanické vlastnosti, stárnutí a cena.
2. Iterativní výpočet všech vrstev včetně proměnné plochy víka a tepelného odporu stěny.
3. Tepelné mosty, prostupy, podpěry a potrubí.
4. Víceuzlová stratifikace a časový pokles teploty po nabití.
5. Optimalizace ceny izolace proti roční ztrátě a prostorovým omezením.
6. Validace proti výrobním štítkům a měření reálné nádrže.

Žádné katalogové hodnoty lambda ani ceny se nesmějí doplňovat odhadem bez označení `ASSUMED_SCREENING`.