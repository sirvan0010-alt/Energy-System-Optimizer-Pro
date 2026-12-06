# Napojení optimalizátoru na Loxone, Siemens LOGO! a PLC

## Architektura

Energy System Optimizer Pro (ESO) je nadřazený plánovací a optimalizační systém. Z ročních a klouzavých simulací vytváří časově omezené provozní požadavky. Loxone, Siemens LOGO! nebo jiné PLC zůstává lokální vykonávací a bezpečnostní vrstvou.

```text
Měření a předpovědi
  elektroměr, FVE, baterie, teploty, počasí, tarify
                 |
                 v
       ESO – energetický optimalizátor
       plán / cílové výkony / priority
                 |
        časově omezené setpointy
                 |
                 v
     integrační gateway (Modbus / MQTT / API)
                 |
                 v
       Loxone / Siemens LOGO! / PLC
       lokální sekvence a interlocky
                 |
                 v
       stykače, relé, měniče, ventily
```

Optimalizátor není náhradou PLC. PLC musí samostatně zajistit havarijní vypnutí, teplotní a tlakové limity, ochranu proti chodu nasucho, jištění, blokace souběhů a bezpečný stav při ztrátě komunikace. Kritické ochrany nesmí záviset na cloudu, internetu ani běhu Pythonu.

## Rozdělení odpovědností

| Vrstva | Odpovědnost |
|---|---|
| ESO optimalizátor | Předpověď, 8760h simulace, rolling-horizon plán, ekonomické priority a požadované výkony |
| Integrační gateway | Převod datových kontraktů na konkrétní Modbus registry, MQTT témata nebo podporované API; autentizace, watchdog a audit |
| Loxone / LOGO! / PLC | Čtení lokálních čidel, fyzické výstupy, interlocky, ruční režim, hystereze, minimální časy sepnutí a failsafe |
| Hardwarové ochrany | Nezávislé odpojení při nebezpečném stavu; nejsou přepisovatelné optimalizátorem |

## Datový kontrakt

ESO předává pro každé zařízení identifikátor, požadovanou hodnotu, jednotku, čas vytvoření a konec platnosti. Gateway současně čte časově označenou telemetrii, stav ručního režimu, povolení zařízení a nezávislé bezpečnostní interlocky.

První implementovaný základ je eso/automation/supervisor.py:

- odmítá zastaralou nebo časově neplatnou telemetrii a setpointy;
- respektuje ruční přepnutí a při něm nevydává žádný zápis;
- při chybě interlocku, chybějícím povinném teplotním čidle, překročení teplotního limitu nebo neplatném požadavku vrací definovaný bezpečný požadavek;
- omezuje požadavek na provozní rozsah zařízení a volitelnou rychlost změny;
- vrací neutrální rozhodnutí APPLY, LIMITED, FAILSAFE nebo MANUAL_HOLD.

Tento modul zatím nekomunikuje s fyzickým Loxone ani LOGO!. Je to testovatelná bezpečnostní hranice před budoucími protokolovými adaptéry. Skutečné registry, adresy, datové typy, škálování, autentizace a chování při výpadku musí vycházet z konkrétního hardwaru a jeho dokumentace.

## Provozní režimy

1. **READ-ONLY:** sběr telemetrie a porovnání s návrhy ESO bez zápisu.
2. **SHADOW:** ESO počítá požadavky, PLC je nevykonává; porovnávají se očekávané a skutečné stavy.
3. **SUPERVISED:** povolené setpointy se předávají do PLC, které je může omezit nebo odmítnout.
4. **AUTONOMOUS:** pouze po ověření konkrétní instalace, watchdogu, bezpečnostních analýz a ručního převzetí.

## Další integrační kroky

- Definovat katalog zařízení a stabilní ID pro FVE, baterii, TČ, AC/DC spirály, vodní nádrž, pískovou baterii, EV a řízené spotřebiče.
- Doplnit rolling-horizon optimalizaci (např. 24–48 h s pravidelným přepočtem), nikoli posílat celý roční plán jako neměnný příkaz.
- Implementovat oddělené adaptéry Modbus TCP/RTU, MQTT a konkrétní Loxone/LOGO! rozhraní až po ověření přesných modelů, firmware a dostupných rozhraní.
- Přidat watchdog, sekvenční číslo, idempotenci, potvrzení příkazu, limity četnosti zápisu, auditní log a detekci výpadku.
- Ověřit chování při výpadku napájení, sítě, gateway, Python procesu, čidla a PLC.
- Zachovat lokální ruční ovládání a možnost fyzického odpojení.

## Bezpečnostní upozornění

Ukázkový failsafe výstup není náhradou analýzy rizik ani projektové dokumentace. Bezpečný stav závisí na konkrétním zařízení: u topné spirály může být vypnutí vhodné, ale u oběhového čerpadla nebo protimrazové ochrany může být správný stav odlišný. Hodnota failsafe_value proto musí být určena pro každé zařízení samostatně a ověřena projektantem/technickou dokumentací. Modul neprovádí SIL/PL certifikaci.
