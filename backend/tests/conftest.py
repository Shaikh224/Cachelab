import pytest

from app.cache import FIFOCache, LFUCache, LRUCache, ManualClock, RandomCache

ALL_POLICIES = [LRUCache, LFUCache, FIFOCache, RandomCache]


@pytest.fixture
def clock():
    return ManualClock(start=1000.0)


@pytest.fixture(params=ALL_POLICIES, ids=[c.name for c in ALL_POLICIES])
def cache_class(request):
    return request.param
