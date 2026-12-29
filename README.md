# ChemCam-missionen

Et 3D-spil på dansk til mellemtrinnet. Eleverne kører Mars-roveren Curiosity rundt i Gale-krateret, skyder på sten med ChemCam-laseren, aflæser spektret og bestemmer seks materialer: basalt, lersten, gips, kobbermalm, jernmeteorit og is.

## Filer

- `index.html` er hele spillet i én fil. 3D-motoren og skrifttyperne ligger inde i filen, så siden henter ikke noget fra andre servere.
- `laerer/` har plakaterne (PDF) og 3D-blokkene (ZIP), som der linkes til under "Til læreren" i spillet.
- `vaerktoej/lav-materialer.py` laver plakater og 3D-blokke ud fra tallene i `index.html`. Kør den igen, hvis et materiale bliver ændret.
- `.nojekyll` får GitHub Pages til at vise filerne, præcis som de er.

Spillet kan også køre uden internet: Hent `index.html`, og åbn den i en browser.

## Opdatering

Når GitHub Pages er slået til for `main`, bliver siden opdateret på samme adresse, hver gang en ændring bliver flettet ind i `main`.

## Tredjepart

- [three.js](https://threejs.org/) r169, MIT-licens
- Skrifttyperne Atkinson Hyperlegible, Martian Mono og Saira Stencil One fra Google Fonts, SIL Open Font License
