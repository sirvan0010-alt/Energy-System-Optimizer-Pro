# Model degradace elektrické baterie

**Implementace:** `eso/battery_aging.py`  
**Stav:** transparentní screeningový model s povinnými vstupními koeficienty; integrace do ročního optimalizátoru a produktová validace zůstávají otevřené.

## Vstupy
- jmenovitá kapacita baterie v kWh;
- roční energie vybitá na DC straně baterie v kWh;
- průměrná teplota článků v každém roce;
- kalendářní pokles kapacity za rok při referenční teplotě;
- cyklický pokles kapacity na jeden ekvivalentní plný cyklus (EFC);
- referenční teplota a teplotní násobitel na každých 10 °C;
- mez konce životnosti (výchozí hodnota v datové třídě je pouze parametr, ne univerzální záruka);
- zdroj dat a úroveň jejich kvality.

## Výpočet
Roční EFC = DC energie vybitá v daném roce / aktuální kapacita na začátku roku.

Teplotní násobitel kalendářního stárnutí:

`f_T = a_{10}^{(T_{avg}-T_{ref})/10}`

Roční cyklický a kalendářní pokles se aplikují na zbývající kapacitu. Model uvádí oba příspěvky odděleně, stav zdraví (SOH), kapacitu a první rok dosažení zadaného limitu.

## Datová politika

Modul neobsahuje žádné automatické koeficienty pro LFP, NMC ani jiné chemie. Koeficienty musí pocházet z datasheetu, měření, literatury nebo být výslovně označeny jako screeningový předpoklad. Bez zdroje se výpočet odmítne.

## Omezení

Jde o zjednodušený roční model. Nezohledňuje hloubku jednotlivých cyklů, SOC dwell, C-rate, teplotní průběh v čase, nabíjecí strategii, mechanizmy růstu SEI, kalendářní/cyklické interakce, rozdíly článků, BMS limity, záruku ani skutečný výrobní model degradace. Není to predikce životnosti ani záruka výrobce.

Další krok je napojení na hodinový battery dispatch, teplotní model a výměnu baterie v ekonomickém hodnocení.
