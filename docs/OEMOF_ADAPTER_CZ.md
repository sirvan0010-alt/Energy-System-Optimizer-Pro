# První produkční adaptér oemof – ESO

## Účel a rozsah

Modul `eso.optimization.oemof_adapter` je první skutečné propojení datového rozhraní ESO s optimalizačním backendem oemof.solph. Přijímá chronologické hodinové profily a vrací optimalizovaný dispatch pro:

- elektrickou spotřebu,
- dostupný výkon FVE AC,
- větrnou elektrárnu buď jako explicitní hodinový profil `wind_available_kw`, nebo z `WindTurbineSpec` + rychlosti větru `wind_speed_m_s` přes výrobcovu výkonovou křivku; oba způsoby nelze zadat současně,
- oddělenou FVE DC větev pro DC spirálu a volitelný DC/AC střídač; souběžné zadání stejné FVE výroby v AC a DC profilu je odmítnuto,
- import ze sítě s výkonovým limitem a časovou cenou,
- export do sítě s výkonovým limitem a výkupní cenou; import a export jsou v každém intervalu vzájemně vyloučeny,
- jednosměrné nabíjení jednoho EV podle dostupnosti a minimálního SOC při odjezdu,
- sdílenou DC FVE sběrnici pro DC spirálu a volitelný DC/AC střídač; souběžné zadání stejné výroby v AC a DC profilu je odmítnuto,
- výpočet nevyužitého výkonu FVE a větru (curtailment),
- volitelné tepelné zatížení obsluhované tepelným čerpadlem s explicitní hodinovou řadou COP; pokud může TČ nabíjet vodní nádrž, musí být zadán i jeho maximální tepelný výkon.

Adaptér vykazuje omezení výroby FVE a větru a DC přetoky/omezení. Při použití větrné výkonové křivky jsou výška měření, shear exponent, dostupnost a downstream elektrické ztráty explicitní vstupy; křivka musí pocházet z katalogu nebo být označena jako testovací. Volitelně podporuje elektrickou baterii s iterovaným fyzikálním lifecycle replay, stratifikovanou vodní nádrž s povinným replay a jednotlivá AC/DC topná tělesa. Vítr je samostatný disponibilní zdroj na elektrické sběrnici. Jde stále o postupně rozšiřovaný integrační řez, nikoli o kompletní optimalizátor domácnosti.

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
- nabíjení vodní nádrže tepelným čerpadlem bez explicitního maximálního tepelného výkonu,
- COP menší nebo rovné 1.

Po optimalizaci kontroluje elektrickou a tepelnou bilanci v každém kroku, limit importu a konečnost účelové funkce.

## Co zatím modelováno není

V této verzi nejsou optimalizovány:
- písková baterie jako optimalizované tepelné úložiště,
- flexibilní nabíjení elektromobilu (EV),
- dynamika budovy a komfort,
- hydraulika, průtoky a potrubní ztráty vodní nádrže,
- výrobní mapy TČ, odmrazování a pomocná spotřeba,
- CAPEX, sizing a víceletá ekonomika výměn zařízení,
- nejistota počasí ani rolling-horizon řízení.

EV model nezahrnuje V2G/V2H, degradaci baterie vozidla ani více současných vozidel. EVSE a palubní nabíječka jsou zatím zastoupeny jediným explicitním limitem max_charge_kw. Elektrická baterie již má v dispatch výkonové limity, teplotní derating a iterovaný replay degradace; vodní nádrž má víceuzlové teplotní stavy, hodinové limity a fyzikální replay. Tepelné čerpadlo zatím používá explicitní hodinovou COP řadu a při nabíjení nádrže explicitní limit maximálního tepelného výkonu; výrobní mapa, částečné zatížení, odmrazování a pomocná spotřeba nejsou automaticky modelovány. Tyto zbývající funkce se nesmějí nahrazovat skrytými konstantami nebo zjednodušením fyzikálních modelů. Budou přidávány po samostatných datových kontraktech a ověřených testech.

## Důležité interpretační omezení

Aktuální akceptační profil je syntetický a COP je explicitní testovací vstup. Zelený test prokazuje správné sestavení a řešení dané optimalizační úlohy, nikoli přesnost předpovědi konkrétní domácnosti nebo zařízení.

Optimalizovaný plán musí být v dalších fázích přehrán v chronologických fyzikálních modelech ESO. Pokud fyzikální replay poruší teplotní, výkonové nebo bilanční limity, plán se musí odmítnout nebo znovu optimalizovat s odpovídajícími omezeními.
