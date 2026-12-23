# Big Head Tales: "The First Dentist in History Might Have Been an Ivory Carver" (storyboard film: every shot is described in episode.json).
#   python productions/hesy_ra_dentist/film.py list | still <shot> [t ...] | shot <shot> [f0 f1]
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', 'studio', 'toon3d')))
import storyboard
storyboard.main(HERE)
