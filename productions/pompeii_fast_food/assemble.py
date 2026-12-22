# Pompeii fast food edit (shared Big Head Tales assembler: studio/toon3d/bht_assemble.py). Music mood: episode.json.
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
from bht_assemble import assemble, YELLOW, WHITE
assemble(__file__,
         cap_y={'03': 1550, '07': 1600, '08': 1550},
         titles=[('01', 'fast', 'FAST FOOD', 'huge', YELLOW, 220),
                 ('02', 'thermopolium.', 'THERMOPOLIUM', 'big', YELLOW, 220), ('02', 'Pompeii,', 'POMPEII', 'mid', WHITE, 380),
                 ('05', '79', '79 AD', 'huge', YELLOW, 220),
                 ('06', '2019,', '2019', 'huge', YELLOW, 220),
                 ('08', 'duck,', 'DUCK  FISH  PORK  SNAILS', 'mid', YELLOW, 230),
                 ('09', 'wine.', 'WINE', 'big', YELLOW, 230),
                 ('10', 'eighty', '~80 SNACK BARS', 'big', YELLOW, 220)],
         hits=[('01', 0.2, 'pop'), ('05', 'erupted', 'boom'), ('06', '2019,', 'drum'), ('08', 'duck,', 'pop'), ('08', 'fish,', 'pop'),
               ('08', 'pork,', 'pop'), ('08', 'snails.', 'pop'), ('09', 'wine.', 'clink'), ('10', 'eighty', 'drum')])
