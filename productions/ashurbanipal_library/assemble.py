# Ashurbanipal's library edit (shared Big Head Tales assembler: studio/toon3d/bht_assemble.py). Music mood: episode.json.
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
from bht_assemble import assemble, YELLOW, WHITE
assemble(__file__,
         cap_y={'06': 1550, '09': 1550},
         titles=[('01', 0.3, '612 BC', 'huge', YELLOW, 220),
                 ('02', 'Nineveh,', 'NINEVEH', 'big', YELLOW, 220), ('02', 'Ashurbanipal,', 'KING ASHURBANIPAL', 'mid', WHITE, 380),
                 ('04', 'thirty', '30,000+ TABLETS', 'big', YELLOW, 220),
                 ('05', 'bakes', 'CLAY + FIRE = HARDER', 'mid', YELLOW, 230),
                 ('07', '1849,', '1849', 'huge', YELLOW, 220),
                 ('08', 'British', 'BRITISH MUSEUM', 'big', YELLOW, 220),
                 ('09', 'Gilgamesh,', 'EPIC OF GILGAMESH', 'big', YELLOW, 220)],
         hits=[('01', 0.2, 'boom'), ('05', 'fire.', 'boom'), ('05', 'bakes', 'drum'), ('07', '1849,', 'drum'), ('09', 'Gilgamesh,', 'pop'), ('10', 0.2, 'drum')])
