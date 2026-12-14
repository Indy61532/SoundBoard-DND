# D&D Soundboard

Ve VS Code klikni pravým tlačítkem na `index.html` a vyber **Open with Live Server**. Otevři adresu, kterou Live Server zobrazí, obvykle [http://127.0.0.1:5500/index.html](http://127.0.0.1:5500/index.html), v desktopovém Chrome nebo Edge.

- Přes **Vybrat složku** připoj složku se zvuky. Soundboard načítá i podsložky a nastavení skupin ukládá v prohlížeči podle složky.
- Použij **Přidat zvuk** ke zkopírování místních zvukových souborů do vybrané složky. Pokud do složky přidáš soubory mimo soundboard, seznam obnovíš tlačítkem **↻**.
- Zvuk přidáš do skupiny přetažením úchytu nebo nabídkou vedle zvuku. Ve skupině zvolíš spuštění se skupinou nebo ruční spuštění, smyčku a hlasitost.
- Bílá hlavička označuje zapnutou skupinu. V horní liště je hlavní hlasitost.

## Zvuk z YouTube na Windows

1. Nainstaluj Python, Node.js a balíček `python -m pip install -U "yt-dlp[default]"`.
2. Spusť `python server.py` a otevři [místní Soundboard](http://127.0.0.1:48732/). Server stačí spustit jednou před hraním.
3. Vyber složku pro zvuky a použij **Přidat zvuk → YouTube odkaz → Stáhnout zvuk**. Po stažení se zvuk uloží do složky a seznam se automaticky obnoví.

Import z YouTube používej z místní stránky. Statická verze na Vercelu umožňuje přidávání zvukových souborů z počítače.

## GitHub a Vercel

Do kořene repozitáře vlož `index.html` a případně tento návod. Importuj repozitář do Vercelu jako statický projekt bez sestavovacího příkazu. Po prvním otevření na adrese Vercelu vyber složku se zvuky znovu. Nastavení skupin a přístup ke složce jsou uložené v prohlížeči podle adresy stránky.
