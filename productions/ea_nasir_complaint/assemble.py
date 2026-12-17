# Ea-nasir complaint edit (shared Big Head Tales assembler: studio/toon3d/bht_assemble.py).
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
from bht_assemble import assemble, YELLOW, WHITE
assemble(__file__,
         cap_y={'04': 1500, '07': 1550, '12': 1500},
         titles=[('01', 0.4, 'C. 1750 BC', 'big', YELLOW, 230),
                 ('02', 'Ur,', 'UR', 'huge', YELLOW, 200), ('02', 'Iraq.', '(TODAY: IRAQ)', 'mid', WHITE, 420),
                 ('03', 'Nanni', 'NANNI', 'mid', WHITE, 230), ('03', 'Ea-nasir', '+ EA-NASIR', 'mid', YELLOW, 320),
                 ('04', 0.6, '"FINE QUALITY!"', 'big', YELLOW, 230),
                 ('05', 'bad,', 'BAD COPPER', 'big', WHITE, 230),
                 ('07', 'who', '"WHO AM I...?"', 'big', YELLOW, 230),
                 ('08', 'money', 'REFUND!', 'huge', YELLOW, 220),
                 ('09', 'house,', "EA-NASIR'S HOUSE?", 'mid', YELLOW, 230),
                 ('11', 'Another', 'MORE COMPLAINTS', 'mid', YELLOW, 230),
                 ('12', 'British', 'BRITISH MUSEUM', 'big', YELLOW, 230), ('12', 'oldest', 'WORLD RECORD', 'mid', WHITE, 380),
                 ('13', 'bad', 'BAD COPPER.', 'big', YELLOW, 230)],
         hits=[('01', 0.2, 'drum'), ('05', 'bad,', 'clink'), ('06', 0.3, 'drum'), ('08', 'money', 'boom'), ('09', 'twist.', 'drum'),
               ('11', 'Another', 'pop'), ('12', 'oldest', 'boom')], key=57)
