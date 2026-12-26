"""All pieces in one list."""
from road import ROAD
from papers import PAPERS
from notes import NOTES
from shops import SHOPS
from maps import MAPS
from cora import CORA
from walls import WALLS
PIECES = ROAD + PAPERS + NOTES + SHOPS + MAPS + CORA + WALLS
ids = [p["id"] for p in PIECES]
assert len(set(ids)) == len(ids), [i for i in set(ids) if ids.count(i) > 1]
