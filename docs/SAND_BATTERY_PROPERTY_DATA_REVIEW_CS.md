# Tepelné vlastnosti písku – rešerše a podklady pro výpočtový model

Datum rešerše: 5. 12. 2026

## Hlavní závěr

Současný model používá konstantní měrnou tepelnou kapacitu
0,84 kJ/(kg·K). Jde o orientační předpoklad pro předběžné výpočty,
nikoliv o ověřenou křivku konkrétního filtračního písku.

Tepelná kapacita křemičitých materiálů se mění s teplotou. Pro věrohodnější
výpočet proto potřebujeme materiálově specifickou funkci cp(T) a výpočet
uložené energie přes měrnou entalpii. Není správné nahradit dosavadní
konstantu jinou jedinou konstantou a vydávat ji za univerzální hodnotu.

## 1. Zdroj NREL – konkrétní písek silica type 460

Ma, Z. (2023), *Economic Long-Duration Electricity Storage by Using Low-Cost
Thermal Energy Storage and High-Efficiency Power Cycle (ENDURING)*,
NREL/TP-5700-84728, září 2023.

Zdroj: https://www.nrel.gov/docs/fy23osti/84728.pdf

Zpráva popisuje konkrétní vysoce čistý produkt silica type 460 od společnosti
Covia. Uvádí mimo jiné:
- průměrnou velikost částic přibližně 450 µm;
- skutečnou hustotu zrn 2 650 kg/m³;
- objemovou hustotu částicového lože 1 543 kg/m³;
- tepelnou vodivost lože 1,402 W/(m·K);
- obsah SiO₂ 99,65 %;
- teplotně závislou tepelnou kapacitu podloženou zdroji NIST a měřením DSC
  na přístroji Netzsch STA 449 F3 Jupiter;
- průměrnou tepelnou kapacitu vyšší než 1,1 kJ/(kg·K) v rozsahu
  300–1 200 °C.

Křivka zahrnuje oblast alfa–beta přeměny křemene přibližně při 573 °C.
Údaje se vztahují ke konkrétnímu produktu a nelze je automaticky přenést
na libovolný bazénový či filtrační písek.

## 2. Zdroj H32 – slévárenský křemičitý písek

Xin Wang (2014), *Thermal physical and mechanical properties of raw sands and
sand cores for aluminum casting*, diplomová práce, Montanuniversität Leoben.

Zdroj: https://pure.unileoben.ac.at/ws/portalfiles/portal/1913494/AC12180044n01vt.pdf

Příloha A-16 obsahuje graf tepelné kapacity písku H32. Orientační odečty
z grafu jsou přibližně 1,24 kJ/(kg·K) u 0 °C, 1,34 při 200 °C,
1,55 při 400 °C a 1,63 při 500 °C. Jde o přibližné hodnoty odečtené
z grafu, nikoliv o přesnou strojově čitelnou tabulku. Materiál je určen
pro slévárenský kontext, nikoliv jako univerzální náhrada filtračního písku.

## 3. Co z toho plyne pro náš program

1. Dosavadní konstantní cp ponecháme jako režim orientačního výpočtu
   kvůli zpětné kompatibilitě.
2. Každá materiálová křivka musí mít uvedený druh a jakost materiálu,
   zdroj, metodu měření, teplotní rozsah, nejistotu a kvalitu dat.
3. Hustota zrna, objemová hustota lože a pórovitost musí zůstat oddělené
   veličiny.
4. U teplotně závislé kapacity budeme počítat měrnou entalpii:

   `h(T) = ∫ cp(T) dT`

   Uložená energie uzlu, přenos tepla i energetická bilance musí používat
   tutéž funkci entalpie. Teplotu z entalpie budeme získávat omezenou
   numerickou inverzí.
5. Mimo doložený teplotní rozsah se křivka nesmí tiše extrapolovat.
6. Oblast alfa–beta přeměny křemene nesmíme vyhladit běžnou interpolací
   tak, aby zmizel její vliv na tepelnou kapacitu a entalpii.
7. Křivku pro konkrétní písek bude vhodné ověřit laboratorním měřením.

## 4. Stav implementace

V navazující větvi je implementován základní datový typ pro křivky cp(T), jejich
původ a kvalitu dat. Základ podporuje lineární interpolaci, integraci
entalpie a zpětný výpočet teploty. Zatím se tím nemění výchozí výpočet
pískového lože: ten nadále používá konstantní cp.

Hodnoty odečtené z grafu budou v programu vždy označeny jako přibližné.
Naměřená data konkrétního výrobku budou oddělena od odhadů a obecných
předpokladů.

## 5. Co tyto zdroje nedokazují

Zdroje nedokazují, že všechny filtrační písky mají stejné chemické složení,
tepelnou kapacitu, tvar zrn, pórovitost, roztažnost nebo životnost při
opakovaném ohřevu. Nepotvrzují ani experimentální přesnost našeho
výpočtového řešiče. Pro skutečný návrh je potřeba znát konkrétní materiál
a ověřit jeho vlastnosti.
