# První produkční adaptér oemof – ESO

## Účel a rozsah

Modul `eso.optimization.oemof_adapter` je první skutečné propojení datového rozhraní ESO s optimalizačním backendem oemof.solph. Přijímá chronologické hodinové profily a vrací optimalizovaný dispatch pro:

- elektrickou spotřebu,
- dostupný výkon FVE,
- import ze sítě s výkonovým limitem a časovou cenou,
- volitelné tepelné zatížení obsluhované tepelným čerpadlem s explicitní hodinovou řadou COP.

Jde o první omezený řez produkční architektury, nikoli o kompletní optimalizátor domácnosti.

## Jednotky a čas

- výkon: kW,
- energie za hodinový interval: kWh,
- cena: měna/kWh,
- čas: timezone-aware časová osa s přesně hodinovým krokem,
- délka roční simulace: 8 760 intervalů, v přestupném roce 8 784 intervalů.

Časová osa musí být jednoznačná, vzestupná, bez duplicit a bez chybějících hodin. Doporučený kanonický časový základ je UTC. Převody z lokálního času musí řešit letní a zimní čas před předáním adaptéru.

## Validace

Adaptér odmítá:
- chybějící nebo nadbytečné intervaly,
- časovou osu bez časové zóny,
- NaN a nekonečné hodnoty,
- zápornou spotřebu, dostupný výkon nebo cenu,
- neplatný limit importu,
- tepelné zatížení bez explicitní COP mapy,
- COP menší nebo rovné 1.

Po optimalizaci kontroluje elektrickou a tepelnou bilanci v každém kroku, limit importu a konečnost účelové funkce.

## Co zatím modelováno není

V této verzi nejsou optimalizovány:
- export do sítě a omezení přetoků,
- akumulace Li-ion, voda ani písek,
- omezení výkonu a teploty baterie,
- dynamika budovy a komfort,
- hydraulika, průtoky a teplotní uzly,
- odmrazování a výrobní mapy TČ,
- degradace, CAPEX, výměny zařízení a víceletá ekonomika,
- nejistota počasí ani rolling-horizon řízení.

Tyto funkce se nesmějí nahrazovat skrytými konstantami nebo zjednodušením fyzikálních modelů. Budou přidávány po samostatných datových kontraktech a ověřených testech.

## Důležité interpretační omezení

Aktuální akceptační profil je syntetický a COP je explicitní testovací vstup. Zelený test prokazuje správné sestavení a řešení dané optimalizační úlohy, nikoli přesnost předpovědi konkrétní domácnosti nebo zařízení.

Optimalizovaný plán musí být v dalších fázích přehrán v chronologických fyzikálních modelech ESO. Pokud fyzikální replay poruší teplotní, výkonové nebo bilanční limity, plán se musí odmítnout nebo znovu optimalizovat s odpovídajícími omezeními.
