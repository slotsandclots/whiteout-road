"""All pieces in one list."""
from road import ROAD
from papers import PAPERS
from notes import NOTES
from shops import SHOPS
from maps import MAPS
from cora import CORA
PIECES = ROAD + PAPERS + NOTES + SHOPS + MAPS + CORA
assert len({p['id'] for p in PIECES}) == len(PIECES)
