#!/bin/bash
# Baut Restlicht aus den Quellen: im Ordner "quelle" ausführen, Ergebnis liegt in Restlicht-App/
# Nötig: Node, Python mit numpy, opencv-python-headless, cairocffi
set -e
# --- Bibliotheken
[ -f package.json ] || npm init -y >/dev/null
npm i --no-audit --no-fund three@0.187.0 meshoptimizer @gltf-transform/core @gltf-transform/extensions @fontsource/barlow @fontsource/barlow-condensed >/dev/null
# --- gemeinsame Dateien aus dem Schwesterspiel Morgenring (Himmel, Bäume, Blätter, Boden)
R=https://raw.githubusercontent.com/digitalvorwaerts/morgenring/a49efe2bfe23f64b78a9d54b6598d967d1aa1e1e
for f in asphalt.jpg asphalt_n.jpg bark.jpg dirt.jpg env.png grass.jpg leaf_ash.webp leaf_aspen.webp leaf_oak.webp noise.png sky.jpg trees.json trees_data.json; do curl -sfL -o site/$f $R/$f; done
# --- Asphalt etwas heller und wärmer als auf der Rennstrecke
python3 -c "
import cv2,numpy as np
a=cv2.imread('site/asphalt.jpg').astype('f4')*np.array([1.16,1.24,1.30],'f4');cv2.imwrite('site/asphalt.jpg',a.clip(0,255).astype('u1'),[1,88])"
# --- Baustoffe berechnen
for t in concrete brick plaster slabs rust road rubble ivy; do python3 build/tex.py $t; done
# --- Autos aus „Car Concept“ (Eric Chadwick, CC BY 4.0)
mkdir -p dl; curl -sfL -o dl/CarConcept.glb https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CarConcept/glTF-Binary/CarConcept.glb
node build/autos.mjs
# --- Hände: fertig aus dem Hauptordner; neu bauen siehe build/haende/basis.py
cp ../haende.json ../haut.webp ../haut_n.webp site/
python3 build/pwa.py
