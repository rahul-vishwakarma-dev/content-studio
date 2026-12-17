# Egypt pregnancy test edit (shared Big Head Tales assembler: studio/toon3d/bht_assemble.py).
#   python productions/egypt_pregnancy_test/assemble.py [--preview]
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
from bht_assemble import assemble, text_center, YELLOW, WHITE


def _count(d, shot, lt):      # 0 -> 70% counter while the trays sprout
    if shot == '09' and lt > 0.3:
        u = min(1.0, (lt - 0.3) / 2.2); u = u * u * (3 - 2 * u)
        text_center(d, 220, f'{round(70 * u)}%', 190, YELLOW); text_center(d, 420, 'SPROUTED', 70, WHITE)


assemble(__file__,
         cap_y={'03': 1500, '04': 1500, '05': 1500, '09': 1450, '06': 1500, '07': 1550},
         titles=[('01', 0.3, 'ANCIENT EGYPT', 'big', YELLOW, 230),
                 ('02', 'wheat', 'WHEAT', 'mid', WHITE, 250), ('02', 'barley', '+ BARLEY', 'mid', YELLOW, 340),
                 ('04', 0.8, 'SPROUTED = PREGNANT', 'mid', YELLOW, 230),
                 ('05', 0.5, 'NOTHING = NOT PREGNANT', 'mid', WHITE, 230),
                 ('06', 0.6, '3,500 YEARS AGO', 'big', YELLOW, 230),
                 ('07', 'barley', 'BARLEY = BOY', 'mid', YELLOW, 230), ('07', 'wheat', 'WHEAT = GIRL', 'mid', WHITE, 320),
                 ('08', '1963,', '1963', 'huge', YELLOW, 220),
                 ('10', 0.5, 'HORMONES?', 'big', YELLOW, 230),
                 ('11', 'failed.', 'BOY OR GIRL: FAILED', 'mid', WHITE, 230),
                 ('12', 'Seven', '7 OUT OF 10', 'big', YELLOW, 230)],
         overlay_fn=lambda d, shot, lt, t: _count(d, shot, lt),
         hits=[('01', 0.2, 'drum'), ('04', 0.8, 'pop'), ('05', 0.6, 'clink'), ('08', '1963,', 'boom'), ('09', 0.3, 'pop'),
               ('11', 'failed.', 'drum'), ('12', 'Seven', 'boom')])
