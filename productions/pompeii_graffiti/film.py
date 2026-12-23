# Big Head Tales: "Pompeii's Walls Are Full of 2,000-Year-Old Graffiti" (storyboard film: every shot is described in episode.json).
#   python productions/pompeii_graffiti/film.py list | still <shot> [t ...] | shot <shot> [f0 f1]
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', 'studio', 'toon3d')))
import storyboard
storyboard.main(HERE)
