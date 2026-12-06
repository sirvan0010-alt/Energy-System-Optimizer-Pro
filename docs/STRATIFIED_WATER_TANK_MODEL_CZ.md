# Víceuzlový model stratifikované vodní nádrže

**Implementace:** `eso/water_tank_stratified.py`  
**Stav:** fyzikální screeningový model je napojen na 8760h oemof/HiGHS dispatch přes `eso/optimization/water_tank.py`; automatické fyzikální replay a CI prošly na Pythonu 3.11/3.13. Validace konkrétní nádrže a hydraulické části stále čekají.

## Model

Nádrž je rozdělena na stejně velké hmotnostní uzly ve svislém pořadí odspodu nahoru. Každý uzel má vlastní teplotu a tepelnou kapacitu. Model přijímá samostatný tepelný nabíjecí a vybíjecí výkon pro každý uzel.

Zahrnuté jevy:
- tepelná kapacita vody;
- tepelná ztráta každého uzlu do okolí pomocí samostatného UA;
- vedení tepla mezi sousedními uzly;
- gravitační promíchání při nestabilním teplotním pořadí (teplejší spodní uzel než sousední horní), řešené metodou slučování sousedních nestabilních bloků (PAVA) pro přesné zachování entalpie;
- omezení minimální a maximální teploty;
- evidence odmítnutého nabíjení a neuspokojeného odběru;
- energetická bilance každého kroku.

Pořadí uzlů: index 0 je dno, poslední index je horní část nádrže. Stabilní stratifikace má teplotu neklesající směrem vzhůru.

## Numerická stabilita

Vedení je integrováno explicitní metodou s automatickým podkrokováním podle Fourierova kritéria pro jednorozměrnou difuzi. Nový parametr `mixing_substeps_per_timestep` navíc rozdělí každý vstupní interval na menší fyzikální kroky; v každém kroku se provede vedení, ztráty, nabíjení/vybíjení a gravitační promíchání. Umožňuje ověřit citlivost výsledku na časové rozlišení při lokálním ohřevu spodní spirálou. Výchozí hodnota 1 zachovává dosavadní chování. Pokud by bylo nutné více než 10 000 podkroků v jednom intervalu, výpočet skončí chybou a požádá o menší časový krok nebo realističtější vodivost.

## Rozhraní

- `StratifiedWaterTankSpec`: objem, počet uzlů, teplotní limity, počáteční teplotní profil, hustota a měrná tepelná kapacita vody, UA jednotlivých uzlů a vodivost mezi uzly.
- `simulate_stratified_water_tank()`: chronologické simulace s per-node nabíjecími a vybíjecími výkony.

Všechny výkonové vstupy jsou kW_th, energie kWh_th, teploty °C a UA/vodivost W/K.

## Omezení

Promíchání je zjednodušené uzlové vyrovnání sousedních nestabilních bloků se stejnou hmotností. Algoritmus PAVA vrací konečný monotónní profil a zachovává součet teplotních entalpií uzlů. Jemnější časový krok omezuje závislost na délce intervalu, ale nenahrazuje CFD, přirozenou konvekci kolem povrchu spirály ani model vztlakového proudu a strhávání okolní vody. Parametr podkrokování je numerická citlivostní volba, nikoli kalibrovaná konstanta zařízení.\n\nToto ještě není hydraulický model. Neřeší hmotnostní průtoky, rychlostní pole, geometrii difuzorů, skutečné vstupní teploty a entrainment, spirály/výměníky, recirkulaci, tlakové ztráty, potrubí, tepelné mosty, teplotní závislost vlastností, vnitřní konvekci, hygienu TV, Legionellu ani ochranu proti opaření. Per-node výkonové porty jsou abstraktní hranicí pro budoucí připojení hydraulického modelu.

UA musí být zadáno z geometrie a doložených materiálových dat, nebo výslovně označeno jako screening. Model nepředstavuje certifikovaný návrh tlakové nádoby.

## Testy

Testy pokrývají stabilní teplotní pořadí, inverzní promíchání při zachování energie, limity teplot, odmítnuté nabíjení, neuspokojený odběr, vedení s podkrokováním a validaci rozměrů vstupních řad.
