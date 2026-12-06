# Automatický návrhář pískové baterie

## Cíl
Běžný uživatel nemá zadávat fyzikální a konstrukční parametry písku. Odpoví na krátký dotazník a ESO připraví několik předběžných variant.

## Dotazník
1. Účel: vytápění, teplá voda, nebo obojí.
2. Roční potřeba tepla na vytápění a TUV (kWh/rok).
3. Zdroj nabíjení: FVE, síť/nízký tarif, kombinace, jiný zdroj.
4. Přibližný dostupný nabíjecí výkon (kW).
5. Požadovaná autonomie v průměrných dnech.
6. Preference: nižší náklady, vyváženost, nebo delší autonomie.
7. Materiál: automatický výběr nebo zrnitostní předvolba.
8. Předávání tepla: přímo do topného systému, přes akumulační nádrž, nebo porovnat obě varianty.

Uživatel nevyplňuje cp(T), hustotu, porozitu, součinitele přestupu tepla, vodivost, geometrii ani UA výměníku.

## Výstupy
- ekonomická, vyvážená a vyšší-autonomie varianta;
- cílové dodané teplo a nominální kapacita;
- hmotnost a objem písku;
- orientační geometrie lože;
- screeningová ztráta povrchem;
- ideální doba nabíjení;
- explicitní předpoklady a varování.

## První implementovaná verze
Výpočetní modul eso/sand_autodesign.py je nezávislý na GUI. Český dotazník je v app/pages/2_Sand_Battery_Auto_Designer.py. První verze používá průměrnou denní potřebu (roční potřeba / 365), využitelný podíl 80 %, cp 0,84 kJ/(kg K), sypnou hustotu 1600 kg/m³, teplotní rozsah 80–450 °C a U izolace 0,20 W/(m² K). Všechny hodnoty jsou screeningové předpoklady, nikoli ověřené vlastnosti bazénového filtračního písku. Materiálové předvolby zatím používají stejné cp a sypnou hustotu, takže volba zrnitosti zatím nemění kapacitu. Zdroj nabíjení a způsob předávání tepla jsou zachycené ve vstupu, ale jejich řízení se v této první verzi ještě nesimuluje.

## Další vývoj
- Napojit materiálovou databázi cp(T), λ(T), hustoty, zrnitosti, emisivity a nejistoty.
- Použít entalpickou křivku místo konstantního cp, je-li dostupná.
- Dopočítat výkon a rozměry topných těles, proudění, ventilátor, výměník a pomocnou spotřebu.
- Modelovat vícevrstvou izolaci, tepelné mosty, prostupy a časově proměnnou teplotu.
- Použít sezónní a hodinové profily, nikoli jen roční průměr.
- Provést citlivostní analýzu a ukázat interval výsledků.
- Ověřit návrhy detailním simulátorem a bezpečnostními kontrolami.

## Zásadní pravidlo
Chybějící materiálová nebo konstrukční data nesmí být nahrazena předstíranou přesností. Program zobrazí odhad, nejistotu a úroveň důvěry; screeningový výsledek se nikdy nevydává za laboratorně ověřený návrh.
