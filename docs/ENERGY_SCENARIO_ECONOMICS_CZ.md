# Ekonomické porovnání energetických variant

**Implementace:** `eso/energy_economics.py`  
**Měna:** jednotná uživatelem zvolená měna; všechny vstupní peněžní hodnoty musí být ve stejné měně a cenové bázi.

## Porovnávané varianty

Funkce `compare_energy_scenarios` přijímá přesně tři uživatelem definované varianty (například ekonomickou, vyváženou a autonomní). Neobsahuje automatické ani smyšlené investiční ceny. Každá varianta obsahuje investici, roční náklady na nákup elektřiny, výnos z exportu, údržbu, plánované výměny zařízení, zůstatkovou hodnotu a volitelný podíl energetické autonomie.

## Peněžní tok

Roční čistá úspora vůči výchozímu účtu:

`S = C_výchozí - C_síť + R_export - C_údržba`

Peněžní tok roku zahrnuje čistou úsporu, plánované výměny a případnou zůstatkovou hodnotu na konci období. Čistá současná hodnota diskontuje každý tok zadanou diskontní sazbou. Jednoduchá a diskontovaná návratnost jsou uvedeny jen tehdy, pokud kumulovaný tok skutečně překročí nulu.

## Interpretace

Pořadí variant je podle NPV, nikoli podle nejvyšší soběstačnosti. Autonomie je vykázána jako samostatná metrika a nemá automatickou finanční hodnotu. Pokud uživatel nedodá CAPEX, ceny, údržbu, výměny, exportní výnosy a diskontní sazbu, program je nesmí domýšlet.

## Co zatím není zahrnuto

Model nezahrnuje inflaci a eskalaci cen, daňové odpisy, financování a úroky úvěru, změny tarifů, degradaci výkonu mimo explicitní roční náklady, nejistotu cen ani pravděpodobnost poruch. Pro investiční rozhodnutí je nutná citlivostní analýza a scénáře cen. Výsledek je ekonomické porovnání vstupních předpokladů, nikoli garance výnosu.
