# Restlicht

Egoshooter im Browser, auch als Web-App für den Home-Bildschirm. Eine verlassene, überwucherte Großstadt, drei Störsender und Wachmaschinen, die außer Kontrolle geraten sind. Steuerung mit Maus und Tastatur, Gamepad oder Touch, auf Wunsch mit automatischer Zielerfassung.

**Spielen:** https://digitalvorwaerts.github.io/restlicht/

**Auf dem iPhone installieren:** Seite in Safari öffnen, „Teilen“ antippen, dann „Zum Home-Bildschirm“.

## Aufbau

Im Hauptordner liegt das fertige Spiel. Der Quellcode und die Bauskripte liegen in `quelle/`. Neu bauen: im Ordner `quelle` den Befehl `bash build/alles.sh` ausführen (Node und Python mit NumPy, OpenCV und cairocffi nötig).

## Verwendete Werke

- Autos: nach „Car Concept“ von Eric Chadwick, Darmstadt Graphics Group GmbH, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Logos entfernt, vereinfacht, zu vier Karosserieformen umgeformt, verbeult und gealtert.
- Hände: freies Körpermodell von [MakeHuman/MPFB](https://github.com/makehumancommunity/mpfb2) (CC0), in Blender in Griffhaltung gebracht, mit Haut, Unterarm und Ärmel. Skripte in `quelle/build/haende/`
- Himmel „Spruit Sunrise“: Poly Haven
- Gescannte Steine: [Poly Haven](https://polyhaven.com), CC0. In Blender vereinfacht und in Texturen gebacken
- Bäume und Boden: [ez-tree](https://github.com/dgreenheck/ez-tree), Laub in Blender gerendert
- 3D-Bibliothek: [three.js](https://threejs.org)
- Schriften: Barlow und Barlow Condensed

Gebäude, Waffen, Maschinen, Baustoffe und Klang sind eigens für dieses Spiel erzeugt.
