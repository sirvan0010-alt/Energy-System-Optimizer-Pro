# Materiálová data křemičitého filtračního písku – stav důkazů

## Závěr

Pro bazénový filtrační písek nelze bez identifikace konkrétního výrobku a laboratorního měření vytvořit důvěryhodnou křivku λ(T). Veřejné technické listy filtračních písků obvykle uvádějí zrnitost, chemickou čistotu, hustotu a vlhkost, nikoli vysokoteplotní tepelnou vodivost. V repozitáři proto nejsou žádné syntetické body označovány jako naměřené vlastnosti.

## Co lze doložit z veřejných zdrojů

| Zdroj | Doložené údaje | Co z něj nelze převzít |
|---|---|---|
| EVERS – filtrační křemičitý písek | Obvyklé frakce 0,4–0,8 až 3,15–5,6 mm, SiO₂ přibližně 97 %, částicová hustota přibližně 2,65 g/cm³, sypná hustota 1400–1600 kg/m³ | Neobsahuje vysokoteplotní λ(T) konkrétní šarže |
| Covia AQUAQUARTZ TDS | Typické zrnitostní rozdělení, subúhlový tvar zrn, měrná hustota 2,65 g/cm³; uvedené hodnoty jsou typické průměry, nikoli specifikace | Není to univerzální certifikát jiného výrobce ani měření vodivosti |
| NPL Report CMMT(A)110 – Thermal conductivity quartz or silica sand | Přehled experimentálních vysokoteplotních měření několika křemičitých písků; výsledky se liší podle zrnitosti, hutnosti, složení a metody. Uvádí minimum v oblasti přibližně 400–600 °C a rozdíly mezi písky řádově desítky procent | Není to charakterizace bazénového filtračního písku, který bude použit v našem zařízení |
| Verheijen (2003), TU/e, PhD thesis, §4.5.1, Eq. 4.41 | Naměřená efektivní vodivost silica-sand bed s objemovou/sypnou hustotou 1605 kg/m³: λ_eff = 0,235 + 3,07×10⁻⁴·T, T v K; zdroj uvádí rozsah přibližně 273–1273 K | Jde o konkrétní laboratorní šarži, nikoli bazénový filtrační písek; λ_eff lože, nikoli intrinsická vodivost zrna. Používáme jen jako referenční benchmark |
| Kiyohashi, Sasaki, Masuda (2003) | Experimentální efektivní vodivost suchého lože křemičitého písku při 25, 45, 65 a 85 °C; publikované hodnoty 0,17–0,46 W/(m·K) pro testované zrnitosti a porozity | Rozsah a vzorky nelze extrapolovat na stovky °C ani na jinou šarži |
| VZJ 2012 – Temperature Dependence of Thermal Properties of Sands | Měření vodivosti a difuzivity konkrétních křemičitých písků při 30–70 °C; závislost na vlhkosti a hutnosti | Nejde o vysokoteplotní data pro bazénový filtr |

### Odkazy

- EVERS: https://www.evers.de/en/products/everzitr-filter-materials/filtration/quartz-sand-and-quartz-gravel/
- Covia AQUAQUARTZ TDS: https://www.coviacorp.com/media/a4rdx3e2/aquaquartz_tds_chardon_821_0719_wtr_eng.pdf
- NPL Report CMMT(A)110: https://eprintspublications.npl.co.uk/976/1/CMMT110.pdf
- Verheijen, O. S. (2003), Thermal and chemical behavior of glass forming batches, TU/e PhD thesis: https://doi.org/10.6100/IR565202 (measured silica-sand-bed fit, Eq. 4.41; PDF: https://pure.tue.nl/ws/portalfiles/portal/2075516/200311763.pdf)
- Kiyohashi et al. (2003): https://www.oldcitypublishing.com/journals/hthp-electronic-archive-home/hthp-electronic-archive-issue-contents/hthp-volume-35-36-number-2-2003-2007/hthp-35-36-2-p-179-192/
- VZJ 2012: https://acsess.onlinelibrary.wiley.com/doi/full/10.2136/vzj2012.0033

## Povinné údaje pro konkrétní šarži

1. Výrobce, obchodní název, výrobní šarže a technický list.
2. Prosévací křivka: hmotnostní podíl na jednotlivých sítech, nikoli pouze deklarace „0,4–0,8 mm“.
3. Částicová hustota, sypná hustota, porozita a způsob hutnění.
4. Sphericita/tvar zrn, obsah SiO₂, Fe₂O₃ a dalších příměsí.
5. Vlhkost před sušením a po sušení.
6. cp(T) a λp(T) materiálu zrn, pokud je to pro zvolený model nutné.
7. Efektivní vodivost naplněného lože λeff,r(T) a axiální disperze λeff,a(T,Re,Pr), měřené při známé porozitě, zrnitosti a tlaku.
8. Emisivita a optické/extinkční parametry pro radiační model.
9. Metoda, laboratoř, kalibrační návaznost, rozsah teplot, počet opakování a nejistota měření.

## Doporučený laboratorní program

- Prosévací analýza a měření hustoty/porozity na skutečné šarži.
- TGA pro vlhkost, ztrátu hmotnosti a případné změny materiálu při ohřevu.
- DSC pro měrnou tepelnou kapacitu a případné tepelné přechody.
- Hot-wire / transient plane source nebo radiální ustálená metoda na reprezentativně naplněném vzorku pro λeff(T).
- Měření více stupňů hutnění a nejméně tří velikostí částic, pokud se má porovnávat zrnitost.
- Samostatné stanovení axiální disperze; radiální vodivost se nesmí automaticky dosadit do axiálního směru.
- Vysokoteplotní testy provádět pouze v laboratoři s odpovídajícími ochrannými a ventilačními opatřeními.

## Stav v programu

- Vlastnosti v SandMaterialPreset jsou pouze screeningové výchozí hodnoty.
- Syntetické křivky v testech jsou výslovně označeny ASSUMED_SCREENING a slouží pouze k testování numeriky.
- Žádná veřejná hodnota z jiného písku není vydávána za naměřenou hodnotu našeho filtračního písku.
- Import naměřené křivky musí uchovat zdroj, šarži, metodu, jednotky a nejistotu; extrapolace mimo rozsah měření je zakázána.


## Import naměřených materiálových křivek

- Prázdná šablona: `data/templates/sand_material_characterization.csv`.
- Importer: `eso/sand_material_data.py`.
- Podporované křivky: měrná tepelná kapacita (c_p(T)), intrinsická vodivost zrna (lambda_p(T)) a efektivní vodivost naplněného lože (lambda_{eff}(T)).
- Každá křivka musí mít ID vzorku, výrobní šarži, frakci, jednotku, zdroj, metodu měření, kvalitu dat a nejistotu.
- Importer kontroluje jednotky, shodu metadat, monotónnost teplot a chybějící údaje. Nepřidává body, nedoplňuje chybějící hodnoty a nepovoluje extrapolaci při následné interpolaci.
- `to_particle_conductivity_curve()` lze použít pouze pro intrinsickou vodivost zrn. Naměřená efektivní vodivost lože se nesmí vydávat za intrinsickou vodivost zrn ani ji dosadit do ZBS jako (lambda_p).
