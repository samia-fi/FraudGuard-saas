import asyncio
import uuid
from datetime import datetime, timezone

from app.models import PlanType
from app.services.rate_limit_service import consume_quota, get_daily_limit


class FakeRedis:
    def __init__(self):
        self.values = {}

    async def eval(self, script, numkeys, key, limit, expiry):
        used = int(self.values.get(key, 0))
        if used >= int(limit):
            return [used, 0]
        used += 1
        self.values[key] = used
        return [used, 1]


def test_free_quota_allows_last_slot_then_rejects() -> None:
    async def run():
        redis = FakeRedis()
        org_id = uuid.uuid4()
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        redis.values[f"quota:{org_id}:{today}"] = 999

        last = await consume_quota(redis, org_id, PlanType.FREE)
        denied = await consume_quota(redis, org_id, PlanType.FREE)

        assert last.allowed is True
        assert last.used == 1000
        assert denied.allowed is False
        assert denied.used == 1000

    asyncio.run(run())


def test_quota_is_shared_by_organization_and_separate_between_organizations() -> None:
    async def run():
        redis = FakeRedis()
        organization_a = uuid.uuid4()
        organization_b = uuid.uuid4()

        a_first_key = await consume_quota(redis, organization_a, PlanType.FREE)
        a_second_key = await consume_quota(redis, organization_a, PlanType.FREE)
        b_first_key = await consume_quota(redis, organization_b, PlanType.FREE)

        assert (a_first_key.used, a_second_key.used, b_first_key.used) == (1, 2, 1)

    asyncio.run(run())


def test_plan_limits_use_existing_configuration() -> None:
    assert get_daily_limit(PlanType.FREE) == 1000
    assert get_daily_limit(PlanType.PRO) == 100000


def test_pro_quota_allows_one_hundred_thousandth_transaction() -> None:
    async def run():
        redis = FakeRedis()
        org_id = uuid.uuid4()
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        redis.values[f"quota:{org_id}:{today}"] = 99_999

        last = await consume_quota(redis, org_id, PlanType.PRO)
        denied = await consume_quota(redis, org_id, PlanType.PRO)

        assert last.allowed is True
        assert last.used == 100_000
        assert denied.allowed is False

    asyncio.run(run())
