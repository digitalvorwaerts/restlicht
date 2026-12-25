# Restlicht

Egoshooter im Browser, auch als Web-App für den Home-Bildschirm. Eine verlassene, überwucherte Großstadt, drei Störsender und Wachmaschinen, die außer Kontrolle geraten sind. Steuerung mit Maus und Tastatur, Gamepad oder Touch.

**Spielen:** https://digitalvorwaerts.github.io/restlicht/

**Auf dem iPhone installieren:** Seite in Safari öffnen, „Teilen“ antippen, dann „Zum Home-Bildschirm“.

## Aufbau

Im Hauptordner liegt das fertige Spiel. Der Quellcode und die Bauskripte liegen in `quelle/`. Neu bauen: im Ordner `quelle` den Befehl `bash build/alles.sh` ausführen (Node und Python mit NumPy, OpenCV, scikit-image und cairocffi nötig).

## Verwendete Werke

- Himmel „Spruit Sunrise“: Poly Haven
- Bäume und Boden: [ez-tree](https://github.com/dgreenheck/ez-tree)
- 3D-Bibliothek: [three.js](https://threejs.org)
- Schriften: Barlow und Barlow Condensed

Gebäude, Fahrzeuge, Waffen, Maschinen, Baustoffe und Klang sind eigens für dieses Spiel erzeugt.
