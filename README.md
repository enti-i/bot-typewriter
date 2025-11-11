# AT4 Typewriter Bot

Dieses Projekt stellt ein Skript bereit, mit dem sich die Lektionen der Plattform
[at4.typewriter.at](https://at4.typewriter.at/) automatisiert bearbeiten lassen. Das Skript
verwendet [Playwright](https://playwright.dev/), um sich anzumelden, die aktuelle Aufgabe
abzurufen und die geforderte Zeichenfolge in das Eingabefeld zu übertragen. Die Navigation
zwischen den Lektionen erfolgt anschließend automatisch.

## Voraussetzungen

1. Python 3.10 oder neuer
2. Installierte Abhängigkeiten aus `requirements.txt`
3. Playwright-Browser-Binaries (werden durch `playwright install` eingerichtet)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

## Verwendung

```bash
python -m bot_typewriter \
    --base-url https://at4.typewriter.at \
    --username dein.benutzername@example.com \
    --password DEIN_PASSWORT \
    --max-lessons 10
```

### Wichtige Optionen

- `--show-browser`: Öffnet ein sichtbares Browserfenster. Standardmäßig läuft der Bot
  headless.
- `--slow-mo`: Fügt zwischen den Aktionen eine Verzögerung in Millisekunden ein, um die
  Abläufe besser beobachten zu können.
- `--storage-state`: Pfad zu einer Playwright-`storageState.json`, falls bereits eine
  authentifizierte Sitzung wiederverwendet werden soll.
- `--max-lessons`: Bricht nach einer bestimmten Anzahl von Lektionen ab.
- `--download-dir`: Setzt das Download-Verzeichnis des Browsers (z. B. für Zip-Dateien der
  Übungen).

## Funktionsweise

1. **Login** – Der Bot ruft die Startseite auf, befüllt Benutzername und Passwort und klickt auf den
   Anmelde-Button.
2. **Texterkennung** – Über mehrere CSS-Selektoren versucht der Bot den Text zu identifizieren,
   der in der Lektion abgetippt werden soll. Die Liste der Selektoren kann in
   `bot_typewriter/config.py` erweitert oder angepasst werden.
3. **Eingabe** – Gefundene Textfelder (Textarea, Text-Input oder `contenteditable`-Elemente) werden
   mit dem Zieltext befüllt.
4. **Weiter** – Der Bot versucht, einen Button wie „Weiter“, „Next“ oder „Fortsetzen“ zu finden, um
   zur nächsten Lektion zu navigieren.

## Grenzen & Hinweise

- Je nach Aufbau einzelner Lektionen kann es notwendig sein, die Selektoren in
  `SelectorConfig` anzupassen.
- Bei umfangreichen Kursen empfiehlt sich die Option `--slow-mo`, um das Verhalten zu
  beobachten und Anpassungen vorzunehmen.
- Der Bot interagiert ausschließlich mit den HTML-Elementen. Spezielle Prüfungen wie
  Tippgeschwindigkeit oder Fehlerquote werden dadurch nicht umgangen – falls der Kurs
  zusätzliche Validierungen enthält, muss der Bot ggf. erweitert werden.

## Lizenz

Dieses Projekt steht unter der MIT-Lizenz. Siehe [LICENSE](LICENSE).
