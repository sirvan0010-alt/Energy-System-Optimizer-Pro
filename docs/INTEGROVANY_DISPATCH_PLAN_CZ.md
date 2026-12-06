# Integrovaný dispatch domácnosti – realizační plán

**Stav k 6. 12. 2026:** bod 1 hlavního plánu není dokončen. Existuje oemof/HiGHS adaptér pro elektrickou spotřebu, FVE AC, síťový import, volitelné TČ s explicitní hodinovou COP, elektrickou baterii s fyzikálním lifecycle replay, víceuzlovou vodní nádrž s fyzikálním replay a AC/DC topná tělesa. V této etapě byla doplněna samostatná větrná výrobní větev. Písková akumulace, EV, export, model budovy a úplný tarifní model zatím nejsou součástí optimalizovaného dispatch.

## 1. Cíl

Jeden chronologický optimalizační problém musí v každém intervalu určit výrobu, import/export, okamžitou spotřebu, nabíjení/vybíjení, dodávku tepla, změny SOC a entalpie, ztráty, curtailment a neuspokojenou poptávku. Každá kWh musí mít jednoznačný původ, směr, účinnost a systémovou hranici.

Elektrická a tepelná energie se nikdy nesčítají přímo. Převod je možný pouze přes explicitní zařízení s účinností/COP a odpovídajícími ztrátami.

## 2. Cílová topologie

### AC elektrická sběrnice
Zdroje: výstup střídače FVE, větrná elektrárna, import ze sítě, vybíjení baterie.
Odběry: základní spotřeba domu, TČ, AC spirály, nabíjení baterie, EV a pomocná zařízení.
Export je samostatný tok ze sběrnice do sítě s vlastním limitem a cenou.

### DC FVE sběrnice
Dostupná DC výroba se smí rozdělit právě jednou mezi DC/DC topnou větev, DC vstup střídače, jiné explicitní DC spotřebiče a omezení výroby. AC a DC vstupní profily nesmějí obsahovat tutéž výrobu. MPPT, stringové proudy/napětí a účinnosti musí vycházet z produktových dat nebo označených screeningových předpokladů.

### Tepelná sběrnice
TČ dodává užitečné teplo a odebírá elektřinu i teplo z okolí. Vodní nádrž má více uzlů, vlastní ztráty, limity a fyzikální replay. Písková baterie má vlastní teplotní/entalpické uzly, proudění pracovního média, ventilátor, výměník a pomocnou spotřebu. Spirálami se elektřina převádí na teplo s explicitní účinností. Odběr budovy a TV je samostatný profil.

Vysokoteplotní písek se připojuje k nízkoteplotnímu vytápění výhradně přes výměník s explicitním výkonem, teplotami a účinností. Teplo v písku není automaticky přímo dostupné do otopné soustavy.

## 3. Jednotný datový kontrakt

- Kanonický čas: timezone-aware UTC.
- Roční běh: 8760 intervalů, přestupný rok 8784; všechny profily mají stejný index.
- Základní krok: 1 h; 15minutový krok až po ověření stability a výpočetní náročnosti.
- Výkony: kW_e a kW_th; energie: kWh_e a kWh_th; teploty °C; ceny s explicitní měnou a tarifní složkou.
- Každá řada má zdroj, kvalitu dat, časové pokrytí a jednotku.
- Měření, výrobní data, literatura a screeningové odhady jsou oddělené třídy. Chybějící data se nesmějí potichu nahrazovat nulou ani typickou hodnotou.

## 4. Modelové bloky a odpovědnosti

| Blok | Optimalizační reprezentace | Povinné fyzikální ověření |
|---|---|---|
| FVE AC/DC | Dostupný výkon, rozdělení DC, limity měniče | pvlib/PVGIS, string/MPPT a DC bilance |
| Vítr | Samostatný zdrojový profil z výkonové křivky | simulate_wind_generation, dostupnost a ztráty |
| Elektrická baterie | SOC, charge/discharge, binární vyloučení souběhu, derating | simulate_battery_lifecycle |
| Vodní nádrž | Uzlové teploty, nabíjení/vybíjení, ztráty | simulate_stratified_water_tank, PAVA a energetická bilance |
| Písková baterie | Entalpické uzly, průtok, nabíjecí výkon a výměna tepla | simulate_sand_bed, teploty, tlaková ztráta, ventilátor a nezávislá bilance |
| TČ | Elektrický příkon a užitečné teplo | Produktová mapa COP/výkonu, odmrazování a limity |
| AC/DC spirály | Elektrický tok → tepelný tok do určeného uzlu | Účinnost, elektrické limity a tepelný replay |
| Budova | Tepelné stavové uzly a komfortní meze | Dynamický model budovy a tepelná bilance |
| EV | SOC, dostupnost, energie při odjezdu | Energie do baterie, účinnost EVSE a limity vozidla |
| Síť a tarif | Import/export, limity, ceny, NT/VT a distribuční složky | Tarifní kalendář, měřicí hranice a zákaz arbitráže |
| Automatizace | Výstupní plán a časově omezené setpointy | Supervisor, interlock, lokální PLC a audit |

## 5. Pořadí realizace

### Fáze A – elektrická sběrnice
1. Ověřit FVE AC/DC bez překryvu výroby.
2. Integrovat vítr. Větev je nově přidána do adaptéru; čeká na CI a nezávislý 8760h test.
3. Doplnit export, exportní limit, cenu výkupu, curtailment a zákaz současného importu/exportu.
4. Doplnit flexibilní EV nabíjení s dostupností, energií do odjezdu, výkonem EVSE a SOC.
5. Ověřit elektrickou bilanci v každém intervalu a roční součty.

### Fáze B – tepelné zdroje a úložiště
1. Převést pískovou baterii z fyzikálního simulátoru do optimalizačního kontraktu. Zachovat teplotně závislou entalpii, axiální uzly, tlakové ztráty a ventilátor. Pro LP/MILP použít doloženou kusově lineární aproximaci; každý plán projde původním nelineárním replayem.
2. Napojit písek na tepelnou sběrnici přes výměník s explicitním výkonem, teplotami a účinností.
3. Rozšířit TČ z hodinové COP řady na produktovou výkonovou/COP mapu včetně pomocné spotřeby a odmrazování.
4. Doplnit hydrauliku vodní nádrže a energeticky konzervativní zachycení PAVA/promíchání v optimalizaci.
5. Ověřit společnou tepelnou bilanci: výroba + vybíjení = odběr + nabíjení + ztráty + změna uložené energie.

### Fáze C – spotřeba a komfort
1. Přidat dynamický model budovy s tepelnou kapacitou, ztrátami, větráním a komfortními mezemi.
2. Oddělit základní elektrickou spotřebu, řízené spotřebiče, TV, EV a pomocnou spotřebu.
3. Časově sladit směny, víkendy, dovolené a odjezdy EV.
4. Predikce označit původem a nejistotou.

### Fáze D – tarify a akceptace
1. Tarifní engine: NT/VT, dynamické ceny, distribuční a systémové složky, fixní platby, rezervovaný příkon a výkup.
2. Oddělit tvrdá technická omezení od preferencí.
3. Vytvořit scénáře economy / balanced / autonomy se stejnými vstupy a reprodukovatelnou cílovou funkcí.
4. Každý roční plán fyzicky přehrát; při nesouladu plán odmítnout nebo znovu optimalizovat.
5. Výstup: hodinový dispatch, SOC/teploty/entalpie, import/export, curtailment, neuspokojená poptávka, náklady a všechna bilanční rezidua.

## 6. Povinné akceptační testy

1. Analytický případ se známým optimem (FVE + vítr + zátěž + síť).
2. Elektrická bilance v každém kroku: PV_AC + wind + grid_import + battery_discharge = load + HP + AC_heaters + EV + battery_charge + grid_export + explicitní ztráty.
3. DC bilance: DC výroba = DC ohřev + DC vstup střídače + curtailment + explicitní ztráty.
4. Tepelná bilance: dodané teplo + vybíjení zásobníků = odběr + nabíjení + ztráty + změna entalpie.
5. SOC/entalpie bez překročení kapacity, teplot, výkonů a minimálního stavu.
6. Zákaz současného nabíjení a vybíjení stejného zásobníku.
7. Fyzikální replay každého optimalizovaného profilu původním modelem.
8. Roční kontinuita a explicitní počáteční/koncové stavy.
9. Nezávislá analytická nebo externí reference pro každou novou vazbu.
10. CI a lint na přesném commitu.

## 7. Úkoly pro paralelní AI

Každá AI pracuje v samostatné větvi/PR. Nesmí měnit hlavní oemof adapter, pokud to není výslovně přiděleno. PR se neslučují automaticky.

### AI-1 – Písková baterie: fyzikální optimalizační adaptér
- Prostudovat eso/sand_battery.py, sand_properties.py, packed_bed_transport.py, sand_air_plant.py, heat_exchanger.py a související testy.
- Navrhnout hodinový dispatch kontrakt zachovávající teplotně závislou entalpii a fyzikální limity.
- Připravit LP/MILP kusově lineární aproximaci průtoku/tepelného výkonu; nepoužívat konstantní cp, pokud existuje cp(T).
- Implementovat replay původním modelem a odmítnutí plánu při překročení teploty, tlaku, výkonu nebo bilančního rezidua.
- Dodat českou dokumentaci, analytické testy a 8760h acceptance scénář.
- Nepředstírat, že testovací materiálové hodnoty jsou měřením konkrétního písku; neupravovat hlavní adapter.

### AI-2 – EV a flexibilní spotřeba
- Navrhnout EVOptimizationSpec: kapacita, počáteční SOC, cílový SOC při odjezdu, příjezd/odjezd, výkon EVSE, účinnost a dostupnost.
- Oddělit pevnou domácí spotřebu od EV nabíjení.
- V2H/V2G povolit jen jako explicitní režim s doloženými limity vozidla a EVSE; výchozí režim je jednosměrný.
- Testovat přes půlnoc, opakovaná připojení, nedosažitelný cíl a 8760h kontinuitu.
- Pracovat v samostatném modulu a vlastních testech; bez změn hlavního adaptéru.

### AI-3 – Export a tarifní model
- Navrhnout import/export, limity jističe a exportního bodu, ceny nákupu/výkupu, NT/VT kalendář, distribuční a fixní složky.
- Zabránit současnému importu a exportu; otestovat záporné/dynamické ceny bez arbitrážních smyček.
- Definovat měnu, daňové zacházení jako explicitní vstup a časovou platnost tarifu.
- Nedávat neověřené české tarifní sazby jako default; připravit samostatný kontrakt a testy.

### AI-4 – TČ a dynamika budovy
- Převést produktové mapy TČ na bezpečnou interpolaci uvnitř datové oblasti; výkon a COP jsou oddělené výstupy.
- Zahrnout odmrazování, pomocnou spotřebu, limity vody a částečné zatížení pouze s doloženými daty.
- Navrhnout dynamický model budovy s tepelnou kapacitou, ztrátami, větráním a komfortem.
- Dodat replay a nezávislou referenci; nevydávat univerzální COP ani parametry domu za fakta.

### AI-5 – Nezávislý auditor bilancí
- Nezávisle zkontrolovat adapter, baterii, vodní nádrž a novou větrnou větev.
- Prověřit, že PV AC a PV DC nejsou započteny dvakrát, pomocné příkony nejsou skryté a ztráty mají správnou hranici.
- Prověřit SOC indexaci, koncové stavy, UTC/DST a souběh nabíjení/vybíjení.
- Dodat reprodukovatelné protipříklady a testy, nikoli pouze stylistický review.
- Neměnit kód bez samostatného návrhu.

## 8. Kritérium uzavření bodu 1

Bod 1 je dokončen pouze tehdy, když všechny zdroje, spotřeby, převodníky a úložiště budou v jedné chronologické úloze nebo ve striktně koordinovaných optimalizačních blocích s konzistentními hraničními toky. Všechny toky projdou fyzikálním replayem, bilance se uzavřou a roční testy projdou CI. Samostatné moduly ani zelený syntetický test baterie/vody tento požadavek nesplňují.
