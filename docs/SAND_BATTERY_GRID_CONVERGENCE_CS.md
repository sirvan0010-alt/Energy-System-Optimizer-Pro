# Prostorová a časová konvergence modelu pískového lože — výsledky

Datum běhu: 5. 12. 2026  
Skript: `scripts/sand_convergence_study.py`  
CI běh: `47580373574`, commit s rozšířenou studií `37b5ed62378ff36aa5e1c7ad1b93170538b38143`.

## Proč tento test existuje

Počet axiálních výpočtových uzlů určuje, jak jemně model zachytí teplotní
frontu uvnitř písku. Nestačí porovnat pouze celkovou uloženou energii.
Výstupní teplota vzduchu může vypadat stabilně, přestože je vnitřní teplotní
profil stále výrazně závislý na počtu uzlů.

Studie nyní odděluje prostorovou a časovou chybu:
- prostorová studie používá referenční síť 2000 uzlů;
- časová studie používá pevnou síť 1000 uzlů a referenční krok 0,03125 h;
- oba referenční případy jsou pouze numerické reference, nikoliv analytické řešení nebo experimentální pravda.

## Testovaný scénář

- hmotnost písku: 500 kg;
- výška lože: 2,0 m;
- reprezentativní průměr zrna: 1,4 mm;
- pórovitost: 0,40;
- počáteční teplota písku: 100 °C;
- vstupní teplota vzduchu: 450 °C;
- hmotnostní průtok vzduchu: 0,12 kg/s;
- délka scénáře: 0,5 h;
- prostorová studie: dva kroky po 0,25 h;
- časová studie: 0,5 h při různých časových krocích;
- ztráty stěnou v tomto testu: vypnuté.

Při konstantní měrné tepelné kapacitě 0,84 kJ/(kg·K) vychází ideální
kapacita od 20 do 500 °C na 56,0 kWh. Referenční výpočet uložil
30,438 kWh, tedy přibližně 54,4 % této kapacity. Testovací lože proto
není plně nasycené.

## Prostorová konvergence

Chyby jsou vztaženy k výpočtu s 2000 uzly.

| Uzly | Max. chyba výstupní teploty vzduchu | Max. chyba profilu písku | RMSE profilu | Chyba šířky fronty 10–90 % |
|---:|---:|---:|---:|---:|
| 20 | 0,05584 °C | 126,25 °C | 51,26 °C | 0,30979 výšky lože |
| 40 | 0,000190 °C | 102,54 °C | 39,18 °C | 0,20033 výšky lože |
| 80 | 0,0000000053 °C | 87,24 °C | 28,07 °C | 0,12379 výšky lože |
| 160 | přibližně 0 °C | 62,60 °C | 18,09 °C | 0,06934 výšky lože |
| 320 | přibližně 0 °C | 35,45 °C | 9,32 °C | 0,03167 výšky lože |
| 400 | přibližně 0 °C | 27,15 °C | 6,93 °C | 0,02283 výšky lože |
| 500 | přibližně 0 °C | 19,62 °C | 4,90 °C | 0,01571 výšky lože |
| 800 | přibližně 0 °C | 8,07 °C | 1,94 °C | 0,00600 výšky lože |
| 1000 | přibližně 0 °C | 4,69 °C | 1,12 °C | 0,00341 výšky lože |
| 1500 | přibližně 0 °C | 1,17 °C | 0,275 °C | 0,000834 výšky lože |
| 2000 | 0 °C | 0 °C | 0 °C | 0 |

Maximální energetické reziduum napříč prostorovými běhy bylo řádově
(10^{-12}) kWh. Všechny kroky měly stav `OK`.

### Interpretace

1. Výstupní teplota vzduchu sama o sobě nestačí. Už při 40 uzlech je
   v tomto scénáři téměř shodná s referencí, ale vnitřní teplotní profil
   se liší o více než 100 °C.
2. Energetická bilance sama o sobě nestačí. Celková uložená energie je
   prakticky shodná, zatímco poloha a šířka teplotní fronty se mění.
3. 500 uzlů není dostatečné pro přesný profil v tomto scénáři.
4. 1000 uzlů stále vykazuje maximální profilovou chybu přibližně 4,69 °C.
5. 1500 uzlů snižuje maximální chybu na přibližně 1,17 °C; 2000 uzlů
   slouží jako jemnější numerická reference, nikoliv důkaz fyzikální správnosti.

## Časová konvergence

Pevná síť 1000 uzlů, stejná fyzická délka 0,5 h. Chyby jsou vztaženy
k časovému kroku 0,03125 h.

| Časový krok | Počet kroků | Max. chyba profilu | RMSE profilu | Max. bilanční reziduum |
|---:|---:|---:|---:|---:|
| 0,25 h | 2 | 0,02492 °C | 0,00602 °C | 8,44 × 10⁻¹³ kWh |
| 0,125 h | 4 | 0,01660 °C | 0,00401 °C | 5,37 × 10⁻¹³ kWh |
| 0,0625 h | 8 | 0 °C | 0 °C | 2,84 × 10⁻¹³ kWh |
| 0,03125 h | 16 | 0 °C | 0 °C | 1,63 × 10⁻¹³ kWh |

V tomto konkrétním scénáři se výsledky při 0,0625 h a 0,03125 h shodují
v mezích numerické přesnosti. Neznamená to, že stejný časový krok bude
dostatečný pro jiné průtoky, geometrie, teploty nebo rychlejší přechodové děje.

## Dopad na další vývoj

- Nepovažovat 20 ani 500 uzlů za obecně konvergované nastavení.
- Pro detailní profil v tomto scénáři je potřeba řádově 1500–2000 uzlů.
- Pro rychlou roční simulaci bude nutný validovaný redukovaný model; nelze
  automaticky používat 2000 uzlů pro všech 8760 hodin.
- V dalších testech sledovat současně výstupní teplotu, celý teplotní profil,
  polohu a šířku teplotní fronty, uloženou energii i časovou konvergenci.
- Před použitím modelu pro návrh reálného zásobníku doplnit experimentální
  validaci na skutečném zařízení.
- Výsledky tohoto jediného scénáře nepřenášet automaticky na jiné hmotnosti,
  průměry zrn, průtoky, geometrie ani teplotní režimy.

## Stav CI

CI běh `47580768414` na commitu `e9526f7d6fa2f83e8b72572d4e9061ead952503a`
prošel kompletně:
- 178 testů PASS;
- prostorová konvergenční studie PASS;
- časová konvergenční studie PASS;
- Ruff lint PASS.

Pytest uvedl 5 varování z existující závislosti pvlib/pandas:
`DatetimeIndex.dayofyear` je v novější verzi pandas označen jako deprecated.
Nejde o selhání testů ani o nález v novém sand modelu.


## 6. Víceparametrová konvergenční matice (CI 2026-12-06)

Rozšířený skript `scripts/sand_convergence_matrix.py` byl spuštěn v CI na aktuálním PR head. Obsahuje 18 fyzikálních scénářů:

- dvě velikosti zásobníku: 100 kg / 1 m a 500 kg / 2 m,
- tři průměry částic: 0,6 mm, 1,4 mm a 3,0 mm,
- tři hmotnostní průtoky: 0,08; 0,12 a 0,20 kg/s,
- v každém scénáři dva nabíjecí a dva vybíjecí kroky,
- prostorové sítě 20, 40 a 80 uzlů; 80 uzlů je pouze numerická reference.

### Nejhorší odchylky přes všech 18 scénářů vůči 80 uzlům

| Síť | Maximum chyby profilu | Maximum chyby výstupní teploty vzduchu | Maximum chyby uložené energie |
|---:|---:|---:|---:|
| 20 uzlů | 55,44 °C | 87,40 °C | 0,9368 kWh |
| 40 uzlů | 28,29 °C | 32,50 °C | 0,3934 kWh |
| 80 uzlů | referenční síť | referenční síť | referenční síť |

- Všech 18 scénářů a všech 54 kombinací sítě skončilo se stavem všech kroků OK.
- Nejvyšší absolutní energetický reziduál napříč maticí: 2,75×10⁻¹⁴ kWh.
- 20 a 40 uzlů nejsou pro přesné termoklinové profily dostatečně jemné; 80 uzlů je v této matici lepší reference, ale není automaticky univerzálně dostatečné.

### Interpretace

Tato matice ověřuje numerickou stabilitu a citlivost na prostorové rozlišení v daném rozsahu geometrie, zrnitosti a průtoku. Neprokazuje správnost fyzikálních korelací ani materiálových parametrů. 80uzlová síť není experimentální pravda. Pro finální návrh je nutné ověřit konvergenci konkrétního zařízení a porovnat profily s nezávislým experimentem.
