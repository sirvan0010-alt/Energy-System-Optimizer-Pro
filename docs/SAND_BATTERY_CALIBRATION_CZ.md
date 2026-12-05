# Kalibrace modelu pískové baterie podle měřeného zařízení

Tento dokument stanovuje datový a validační postup pro budoucí kalibraci modelu podle skutečného zásobníku. Zatím nejde o kalibraci: nejsou k dispozici naměřená provozní data konkrétního zařízení.

## 1. Minimální měřicí sestava

| Veličina | Jednotka | Doporučené umístění / poznámka |
|---|---|---|
| Čas | UTC ISO-8601 | Synchronizované hodiny všech loggerů |
| Teplota vstupního vzduchu | °C | Před vstupem do lože |
| Teplota výstupního vzduchu | °C | Za ložem, před dalším výměníkem |
| Teplota okolí | °C | U vnější izolace, mimo přímé sálání |
| Teploty lože | °C | Více výškových a radiálních pozic |
| Hmotnostní průtok vzduchu | kg/s | Kalibrovaný průtokoměr |
| Diferenciální tlak lože | Pa | Tlakové odběry před/za ložem |
| Elektrický příkon topení | kW_e | Měřený analyzátorem výkonu |
| Příkon ventilátoru | kW_e | Samostatně, nikoli odhad z motorového štítku |
| Vlhkost materiálu | kg/kg nebo % hm. | Před plněním a po vysušení |
| Stav ventilátoru/klapek | stav / % | Pro diagnostiku průtoku |

Teplotní čidla musí mít evidovanou přesnost, kalibraci, typ, rozsah, polohu a časovou odezvu. Uvést i způsob montáže čidla a jeho případný kontakt s topným tělesem nebo stěnou.

## 2. Doporučené testovací režimy

1. **Idle / chladnutí:** bez průtoku a bez topení; odhad tepelných ztrát a časových konstant.
2. **Nízký průtok:** tlaková ztráta, rozdělení teplot a přestup.
3. **Střední průtok:** základní kalibrační režim.
4. **Vysoký průtok:** ověření tlakové ztráty, ventilátoru a rozsahu korelací.
5. **Nabíjení:** více úrovní výkonu a teploty vstupu.
6. **Vybíjení:** více teplotních úrovní zásobníku a vratné teploty.
7. **Opakované cykly:** reprodukovatelnost, hystereze a dlouhodobý drift.

Testy se provádějí pouze v bezpečných mezích konkrétního zařízení a podle jeho provozního předpisu.

## 3. Oddělení kalibrace a validace

- Rozdělit data podle celých experimentálních běhů, nikoli náhodně po jednotlivých řádcích.
- Kalibrační běhy použít pro odhad parametrů.
- Nezávislé validační běhy nechat stranou až do dokončení kalibrace.
- Parametry nefitovat všechny současně bez identifikovatelnosti: nejprve tlaková ztráta a průtok, potom přestup, poté ztráty stěnou a až nakonec efektivní vodivost/rozptyl.
- Zaznamenat rozsah parametrů, počáteční odhad, optimalizační metodu a kovarianci/nejistotu.

## 4. Hodnoticí metriky

Pro každou měřenou veličinu vykazovat:
- MAE,
- RMSE,
- střední odchylku (bias),
- maximální absolutní chybu,
- chybu časového průběhu,
- energetickou bilanci měřenou nezávislými elektroměry a kalorimetrickými údaji,
- nejistotu měření a nejistotu modelu.

Shoda celkové energie sama o sobě nestačí. Musí souhlasit i výstupní teplota, teplotní profil, poloha termokliny a tlaková ztráta.

## 5. Šablona CSV

Soubor `data/templates/sand_battery_calibration_template.csv` obsahuje základní hlavičku. Pro teploty lože se používají sloupce pojmenované podle stabilního ID senzoru, například `bed_T01_c`, `bed_T02_c`. Mapování ID na polohu se ukládá v samostatném metadatovém JSON souboru.

Všechny hodnoty musí být číselné a v deklarovaných jednotkách. Chybějící měření se ponechávají prázdná; nesmí se nahrazovat nulou. Každý experiment musí mít samostatné ID a vazbu na surový nezměněný soubor.

## 6. Materiálová charakterizace

Ke každé šarži písku evidovat:
- dodavatele a přesný produkt/šarži,
- chemické a mineralogické složení,
- zrnitostní distribuci,
- sypnou a částicovou hustotu,
- tvar a sphericitu částic,
- obsah vody před/po vysušení,
- měřené (c_p(T)) a (lambda_p(T)),
- metodu, laboratoř, rozsah teplot a nejistotu.

Bez těchto dat lze kalibrovat pouze souhrnný model konkrétního naplněného lože; nelze z toho odvozovat univerzální vlastnosti filtračního písku.


## 7. Softwarová příprava importu a vyhodnocení

Modul `eso/sand_calibration.py` nyní poskytuje:

- striktní načtení CSV podle šablony,
- kontrolu časových značek ISO-8601 včetně časové zóny,
- kontrolu monotónního času a `elapsed_s` uvnitř každého experimentu,
- zachování chybějících měření jako prázdné hodnoty (`None`), nikoli nuly,
- kontrolu nezáporných průtoků, tlaků a příkonů a rozsahu hmotnostního zlomku vlhkosti,
- detekci sloupců teplotních čidel lože podle stabilního ID,
- MAE, RMSE, bias a maximální absolutní chybu,
- kontrolu, že celé experimentální běhy kalibrace a validace jsou navzájem oddělené.

Importer zatím neprovádí automatické fitování všech fyzikálních parametrů. To je záměr: parametry musí být identifikovatelné a jejich fitování musí být oddělené podle fyzikálních mechanismů. Bez reálných dat by automatický fit vytvářel pouze falešný dojem kalibrace.

## 8. Co je potřeba dodat pro skutečnou kalibraci

- Nezměněné CSV logy se stabilním experiment ID.
- Metadata JSON se sériovými čísly a polohami čidel, kalibračními listy, přesností, nejistotou a mapováním bed_Txx_c.
- Identifikaci konkrétní šarže písku a její laboratorní charakterizaci.
- Nezávislé validační cykly, které nebyly použity při ladění parametrů.
