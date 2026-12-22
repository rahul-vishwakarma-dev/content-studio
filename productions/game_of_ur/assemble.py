# Royal Game of Ur edit (shared Big Head Tales assembler: studio/toon3d/bht_assemble.py). Music mood: episode.json.
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
from bht_assemble import assemble, YELLOW, WHITE
assemble(__file__,
         cap_y={'03': 1550, '05': 1550, '07': 1550},
         titles=[('01', 0.3, '4,500 YEARS OLD', 'big', YELLOW, 220),
                 ('02', 'Ur,', 'UR (TODAY: IRAQ)', 'mid', YELLOW, 230),
                 ('04', 'rules.', 'RULES: ???', 'big', YELLOW, 230),
                 ('06', '177', 'C. 177 BC', 'big', YELLOW, 220),
                 ('07', 'rosette', 'ROSETTE = SAFE + ROLL AGAIN', 'mid', YELLOW, 230),
                 ('09', 'Kochi,', 'KOCHI, INDIA', 'big', YELLOW, 220), ('09', '1950s.', 'UNTIL THE 1950s', 'mid', WHITE, 380),
                 ('10', 'British', 'BRITISH MUSEUM', 'big', YELLOW, 220)],
         hits=[('01', 0.2, 'pop'), ('04', 'nobody', 'drum'), ('06', 'explained', 'pop'), ('07', 'roll.', 'pop'), ('08', 'twist:', 'boom'), ('10', 'British', 'drum')])
