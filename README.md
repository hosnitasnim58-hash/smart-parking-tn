# Application de pointage d'un parking intelligent (Plaques Tunisiennes)

Application Python avec interface graphique *Tkinter* permettant de gérer automatiquement les entrées et sorties d'un parking via la détection de véhicules et la reconnaissance optique (OCR) des plaques d'immatriculation tunisiennes.

## Fonctionnalités
- *Détection de voiture :* Capture vidéo/image via caméra et détection de présence avec encadrement.
- *Lecture de plaque (OCR) :* Localisation de la plaque tunisienne, prétraitement de l'image et extraction du numéro d'immatriculation.
- *Pointage automatique :* Enregistrement de l'heure d'entrée et de sortie, vérification de présence dans le parking et calcul automatique de la durée de stationnement.

## Installation et exécution
```bash
pip install opencv-python pytesseract pillow
python main.py
