# Prostorová konvergence modelu pískového lože – výsledky

Datum běhu: 5. 12. 2026  
Skript: `scripts/sand_convergence_study.py`

## Proč tento test existuje

Počet axiálních výpočtových uzlů určuje, jak jemně model zachytí teplotní
frontu uvnitř písku. Nestačí porovnat pouze celkovou uloženou energii.
Výstupní teplota vzduchu může vypadat stabilně, přestože je vnitřní teplotní
profil stále výrazně závislý na počtu uzlů.

Původní dlouhý nabíjecí scénář lože téměř nasytil a potlačil rozdíly v energii.
Byl proto nahrazen půlhodinovým nabíjením a skript nyní odmítne referenční
případ, který je příliš blízko nasycení nebo má téměř rovnoměrnou teplotu.

## Testovaný scénář

- hmotnost písku: 500 kg;
- výška lože: 2,0 m;
- reprezentativní průměr zrna: 1,4 mm;
- pórovitost: 0,40;
- počáteční teplota písku: 100 °C;
- vstupní teplota vzduchu: 450 °C;
- hmotnostní průtok vzduchu: 0,12 kg/s;
- délka scénáře: 0,5 h, dva kroky po 0,25 h;
- ztráty stěnou v tomto testu: vypnuté;
- referenční síť: 500 uzlů.

Při konstantní měrné tepelné kapacitě 0,84 kJ/(kg·K) vychází ideální
kapacita od 20 do 500 °C na 56,0 kWh. Referenční výpočet uložil
30,438 kWh, tedy přibližně 54,4 % této kapacity. Testovací lože proto
není plně nasycené.

## Výsledky

Chyby jsou vztaženy k výpočtu s 500 uzly. Ten je pouze nejjemnější dostupnou
numerickou referencí, nikoliv analytickým řešením nebo experimentální pravdou.

| Uzly | Max. chyba výstupní teploty vzduchu | Max. chyba profilu písku | RMSE profilu | Chyba šířky fronty 10–90 % |
|---:|---:|---:|---:|---:|
| 20 | 0,0558 °C | 111,43 °C | 48,43 °C | 0,2941 výšky lože |
| 40 | 0,00019 °C | 94,35 °C | 35,56 °C | 0,1846 výšky lože |
| 80 | 0,0000000053 °C | 70,80 °C | 23,96 °C | 0,1081 výšky lože |
| 160 | přibližně 0 °C | 44,62 °C | 13,54 °C | 0,05363 výšky lože |
| 320 | přibližně 0 °C | 16,17 °C | 4,48 °C | 0,01596 výšky lože |
| 400 | přibližně 0 °C | 7,57 °C | 2,05 °C | 0,00712 výšky lože |
| 500 | 0 °C | 0 °C | 0 °C | 0 |

## Co z výsledků vyplývá

1. **Výstupní teplota vzduchu sama o sobě nestačí.** Od 40 uzlů se
   v tomto scénáři výstupní teplota prakticky shoduje s referencí, ale
   chyba vnitřního profilu písku zůstává desítky stupňů.
2. **Energetická bilance sama o sobě nestačí.** Uložená energie se mezi
   jemnějšími sítěmi liší jen nepatrně, přestože tvar teplotní fronty
   se stále mění.
3. **Výchozích 20 uzlů je pouze orientační rozlišení.** Pro tento scénář
   neposkytuje dostatečně přesný vnitřní teplotní profil.
4. **Ani 400 uzlů není totožných s referencí 500 uzlů.** Maximální rozdíl
   profilu je stále přibližně 7,57 °C.
5. **500 uzlů není důkaz konvergence.** Je to limit současné konfigurace
   modelu a pouze referenční síť. Pro silnější závěr by bylo nutné povolit
   jemnější síť a porovnat další úrovně, případně použít analytické nebo
   experimentální referenční údaje.

Maximální energetická bilanční odchylka 500uzlového výpočtu byla přibližně
5 × 10⁻¹³ kWh. To potvrzuje numerické uzavření účetní bilance v tomto
scénáři, nikoliv fyzikální správnost teplotního profilu.

## Dopad na další vývoj

- Nepovažovat 20 uzlů za obecně konvergované nastavení.
- V dalších testech sledovat současně výstupní teplotu, celý teplotní profil,
  polohu a šířku teplotní fronty i uloženou energii.
- Prověřit vliv časového kroku a kombinace prostorového a časového rozlišení.
- Před použitím modelu pro optimalizaci celého domu doplnit experimentální
  validaci na skutečném zařízení.
- Výsledky tohoto jediného scénáře nepřenášet automaticky na jiné hmotnosti,
  průměry zrn, průtoky, geometrie ani teplotní režimy.
