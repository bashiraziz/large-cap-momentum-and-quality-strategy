import pytest

from app.services.polygon_client import AsyncRateLimiter


@pytest.mark.asyncio
async def test_polygon_rate_limiter_spaces_requests() -> None:
    current_time = 0.0
    sleep_calls: list[float] = []

    def fake_time() -> float:
        return current_time

    async def fake_sleep(seconds: float) -> None:
        nonlocal current_time
        sleep_calls.append(seconds)
        current_time += seconds

    limiter = AsyncRateLimiter(5, time_fn=fake_time, sleep_fn=fake_sleep)

    await limiter.wait()
    await limiter.wait()
    await limiter.wait()

    assert sleep_calls == [12.0, 12.0]
