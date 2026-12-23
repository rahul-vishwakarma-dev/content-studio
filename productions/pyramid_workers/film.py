# Big Head Tales: "The Pyramids Weren't Built by Slaves" (storyboard film: every shot is described in episode.json).
#   python productions/pyramid_workers/film.py list | still <shot> [t ...] | shot <shot> [f0 f1]
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', 'studio', 'toon3d')))
import storyboard
storyboard.main(HERE)
