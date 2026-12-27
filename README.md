# Gozdni sadovnjak

Spletna stran: https://foodforest.fotra.net (`index.html`, 3D model v `model.html`).

Zasnova gozdnega sadovnjaka (gozdnega vrta) na dejanski parceli, prikazana v interaktivnem 3D modelu.

Primer: parceli 856/1 in 856/2, k. o. 1432 Korita (skupaj 3.956 m², 354–402 m n. m., naklon 33 %, jugovzhodna lega).
Objavljen model: https://claude.ai/artifact/UpHUAZ2riVSnde1rKVB5Ev

## Datoteke

| Datoteka | Kaj je |
| --- | --- |
| `parcel.json` | Meja parcele v D96/TM (EPSG:3794), iz PIS (GURS) |
| `dem2.txt` | LiDAR DMR (ARSO), povprečen na mrežo 2 m; vsaka celica 2 znaka base36 = decimetri nad 340 m |
| `analyze.py` | Površina, naklon in lega parcele |
| `plan.py` | Razporeditev visokih in nizkih dreves ter grmovnic po plastnicah |
| `assign.py` | Vrste po višinskih pasovih in senci, jarki, začimbnice; izvozi `data.json` |
| `sadovnjak.src.html` | Predloga 3D strani (Three.js r160) |
| `rastline.js` | Izris rastlin (listi, veje, plodovi, cvetovi); nespremenjena kopija `src/rastline.js` iz repozitorija `novogradnja` |
| `build.py` | Vstavi `data.json` in `rastline.js` v predlogo in naredi `sadovnjak.html` in `model.html` |

## Gradnja

```bash
python3 plan.py
python3 assign.py
python3 build.py
```

## Funkcije 3D strani

- realistične rastline po vrstah (enak izris kot na novogradnja.fotra.net), napisi, seznam s kljukicami za prikaz posameznih vrst
- sloji (visoka in nizka drevesa, grmovnice, začimbnice, živa meja, gilde, jarki)
- rast od 1. do 20. leta, sonce po urah, pogled »Samo teren« z izohipsami
- označevanje več območij sadovnjaka, ponovna razporeditev znotraj njih in »Zgradi znova« za novo različico

Orodje je delovna (demo) verzija.
