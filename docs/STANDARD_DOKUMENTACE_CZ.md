# Standard české dokumentace a technického popisu projektu

## Závazné jazykové pravidlo

| Oblast | Jazyk | Co sem patří |
|---|---|---|
| Zdrojový kód | Angličtina | Názvy souborů, tříd, funkcí, proměnných, API, typů a technické komentáře v kódu |
| Technická dokumentace pro uživatele a studium | Čeština | Účel modulu, vysvětlení algoritmu, fyzikální vztahy, jednotky, příklady, předpoklady, omezení a stav ověření |
| Uživatelské rozhraní | Čeština | Popisky, nápověda, volby, chyby, výsledky, reporty a nastavení |
| Protokolové kontrakty | Anglické identifikátory + české vysvětlení | Stabilní názvy klíčů a registrů, jejich význam a jednotky popsané česky |

Angličtina v kódu není důvodem k anglickému uživatelskému vysvětlení. Český text v dokumentaci naopak nesmí měnit stabilní technické identifikátory.

## Povinná osnova dokumentu ke každému významnému modulu

1. **Účel:** jaký problém modul řeší a proč existuje.
2. **Umístění:** cesta k souboru a návazné moduly.
3. **Vstupy:** název, význam, jednotka, povolený rozsah, povinnost a zdroj.
4. **Výstupy:** význam, jednotka a interpretace výsledku.
5. **Výpočet:** rovnice, algoritmus, pořadí operací a numerické metody.
6. **Předpoklady:** co model předpokládá a proč.
7. **Omezení:** co model nepočítá a kdy výsledek nelze použít.
8. **Ověření:** testy, referenční výpočty, konvergence, fyzické měření a stav důkazů.
9. **Příklad použití:** realistický příklad s výslovně označenými testovacími nebo zdrojovými hodnotami.
10. **Návaznost:** kdo modul volá a kdo používá jeho výstupy.

## Povinné rozlišení důkazů

Každá důležitá hodnota musí být klasifikována jako jedna z následujících:

- **Naměřená:** získaná z konkrétního zařízení nebo vzorku, včetně metody, podmínek a nejistoty.
- **Výrobní údaj:** převzatý z datasheetu konkrétního výrobku a jeho varianty.
- **Literární údaj:** převzatý z identifikovatelného odborného zdroje a platného rozsahu.
- **Modelový odhad:** vypočtený z explicitních předpokladů.
- **Testovací hodnota:** syntetický vstup pro ověření algoritmu, nikoli skutečná vlastnost výrobku.
- **Neznámá:** hodnota, kterou zatím nemáme. Nesmí být potichu nahrazena typickým číslem.

## Fyzikální a numerická pravidla

- Rozlišovat elektrické veličiny a tepelné veličiny: `kWh_e` není `kWh_th`.
- Výkon je okamžitá/intervalová veličina v `kW`; energie je integrál za čas v `kWh`.
- Teplotní rozdíl lze vyjádřit v K nebo °C; absolutní termodynamická teplota musí být v K.
- Každá energetická komponenta musí mít definovanou systémovou hranici, vstupy, výstupy, změnu uložené energie a ztráty.
- Bilanční reziduum musí být přepočteno nezávisle, nikoli definováno tautologicky ze stejného výsledku.
- U interpolace a extrapolace uvést rozsah platnosti a chování mimo něj.
- U časových řad uvést časovou zónu, krok, časové značky, chybějící hodnoty a zacházení se změnou letního času.
- Výsledek optimalizátoru není automaticky fyzikálně správný; u dynamických komponent se vyžaduje replay nebo nezávislá kontrola.
- Zelené CI potvrzuje pouze to, co testy skutečně pokrývají. Nepotvrzuje bezpečnost instalace ani shodu s reálným zařízením.

## Povinná struktura testů

- běžné platné vstupy;
- hraniční vstupy a limity;
- neplatné, nekonečné, NaN a chybějící vstupy;
- zachování jednotek a rozměrové konzistence;
- energetická bilance;
- numerická konvergence, pokud jde o numerický model;
- nezávislý referenční výpočet, pokud je dostupný;
- regresní test známých oprav;
- fyzická validace jako samostatná brána, pokud je model určen pro reálné zařízení.

## Šablona českého dokumentu

Nový soubor pojmenuj například `docs/NAZEV_MODELU_CZ.md` a použij tuto osnovu:

```markdown
# Český název modelu

## K čemu modul slouží
## Kde je zdrojový kód
## Vstupy a jednotky
## Výstupy a jednotky
## Použitý fyzikální nebo matematický model
## Předpoklady a okrajové podmínky
## Omezení a jevy, které model neřeší
## Ověření a testy
## Příklad použití
## Návaznost na ostatní části programu
## Co je potřeba doplnit pro reálné použití
```

## Kontrolní seznam před dokončením změny

- [ ] Kód používá anglické identifikátory a má srozumitelný modulový docstring.
- [ ] Dokumentace je česky a odpovídá skutečnému kódu.
- [ ] Všechny fyzikální hodnoty mají jednotky a původ.
- [ ] Odhady a testovací data nejsou vydávána za měření.
- [ ] Jsou popsány předpoklady, limity a nevalidované části.
- [ ] Testy ověřují i neplatné vstupy a bilanční rezidua.
- [ ] Odkazy v README a katalogu modulů jsou aktuální.
- [ ] CI prošlo na commitu, který se označuje za ověřený.
