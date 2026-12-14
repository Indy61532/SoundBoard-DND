# D&D Soundboard

Ve VS Code klikni pravým tlačítkem na `index.html` a vyber **Open with Live Server**. Otevři adresu, kterou Live Server zobrazí, obvykle [http://127.0.0.1:5500/index.html](http://127.0.0.1:5500/index.html), v desktopovém Chrome nebo Edge.

- Přes **Vybrat složku** připoj složku se zvuky. Soundboard načítá i podsložky a nastavení skupin ukládá v prohlížeči podle složky.
- Použij **Přidat zvuk** ke zkopírování místních zvukových souborů do vybrané složky. Pokud do složky přidáš soubory mimo soundboard, seznam obnovíš tlačítkem **↻**.
- Zvuk přidáš do skupiny přetažením úchytu nebo nabídkou vedle zvuku. Ve skupině zvolíš spuštění se skupinou nebo ruční spuštění, smyčku a hlasitost.
- Bílá hlavička označuje zapnutou skupinu. V horní liště je hlavní hlasitost.

## Zvuk z YouTube na Windows

1. Vyber složku pro zvuky a otevři **Přidat zvuk → YouTube odkaz**.
2. Vlož odkaz na video, jehož zvuk smíš stáhnout, a klikni na **Připravit spouštěč**.
3. V Průzkumníku otevři v téže složce soubor `stahnout-youtube-….cmd`. Po dokončení obnov seznam tlačítkem **↻**.

Spouštěč používá Python, Node.js a `yt-dlp[default]` nainstalované ve Windows. Pokud balíček chybí, spusť jednou `python -m pip install -U "yt-dlp[default]"`. Zvuk se uloží jako M4A nebo WebM. Při importu neběží místní webový server.

## GitHub a Vercel

Do kořene repozitáře vlož `index.html` a případně tento návod. Importuj repozitář do Vercelu jako statický projekt bez sestavovacího příkazu. Po prvním otevření na adrese Vercelu vyber složku se zvuky znovu. Nastavení skupin a přístup ke složce jsou uložené v prohlížeči podle adresy stránky.
