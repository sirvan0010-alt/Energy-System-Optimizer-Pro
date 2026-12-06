# Elektrická kontrola FV stringů a MPPT střídače

**Implementace:** `eso/pv_electrical.py`  
**Stav:** první kontrolní výpočet; vyžaduje výrobní datasheety a projektové ověření.

## Vstupy panelu
- Pmax, Voc, Vmp, Isc a Imp při STC;
- teplotní koeficienty Voc a Vmp jako relativní změna na °C (např. -0,0028 = -0,28 %/°C);
- výrobce/model a přesný zdroj dat.

## Vstupy střídače / MPPT
- maximální DC napětí;
- rozsah pracovního napětí MPPT;
- maximální provozní proud a zkratový proud na MPPT;
- maximální počet paralelních stringů na MPPT;
- výrobce/model a datasheet.

## Kontroly
- korekce Voc na minimální teplotu článku;
- korekce Vmp na maximální i minimální teplotu článku;
- rozsah stringového napětí proti rozsahu MPPT;
- provozní a zkratový proud paralelních stringů;
- počet paralelních stringů;
- výsledný DC výkon připojený k danému MPPT.

Minimální a maximální teplotu článku musí dodat lokalitní návrhové podmínky nebo uživatel. Program je nesmí zaměnit za průměrnou teplotu vzduchu.

## Omezení

První verze nekontroluje celý střídač jako zařízení: souhrnný DC výkon všech MPPT, rozdílné orientace, nezávislost MPPT, zpětné proudy, jištění stringů, kabely, konektory, obloukovou ochranu, SPD, uzemnění, síťové limity, anti-islanding, normové požadavky ani skutečné teplotní chování modulu mimo lineární koeficient výrobce. Nejde o elektroprojekt ani potvrzení bezpečnosti instalace.

Kontrola je pouze tak spolehlivá jako zadaný datasheet. Pokud chybí parametr nebo je uveden v jiné jednotce, výpočet se nesmí označit za ověřený.
