"""Stream route positions over a connected iOS DVT channel."""

import asyncio
import logging
import random
import time
from typing import List, Dict

from route import interpolate_route, randomize_route

logger = logging.getLogger(__name__)


class LocationSimulator:
    def __init__(self, channel):
        self.channel = channel

    async def run_lap(self,
                      waypoints: List[Dict[str, float]],
                      dt: float = 0.2, progress=None) -> None:
        """Stream *waypoints* to the device at *dt*-second intervals.

        Blocks until the last waypoint has been sent.  Each update is
        timed so the simulated movement appears to travel at the speed
        used when the waypoints were generated.

        Args:
            waypoints: List of ``{"lat", "lng"}`` dicts (WGS-84).
            dt: Time in seconds between consecutive position updates.
        """
        total = len(waypoints)
        report_every = max(1, total // 10)  # progress every 10%

        clock = time.monotonic()
        for idx, pt in enumerate(waypoints):
            await asyncio.wait_for(self.channel.set(pt["lat"], pt["lng"]), 5)
            if progress:
                progress(idx / total)
            if idx == 0:
                logger.info("本圈首个位置已发送")

            # Progress indicator — show every 10% so the user sees movement.
            if idx > 0 and idx % report_every == 0:
                pct = idx * 100 // total
                logger.info("本圈 %d%%", pct)

            elapsed = time.monotonic() - clock
            if elapsed < dt:
                await asyncio.sleep(dt - elapsed)
            else:
                await asyncio.sleep(0)
            clock = time.monotonic()

    async def run_laps(self, waypoints, speed, speed_variation=15.0,
                          dt=0.2, deviation=0.000025, segments=5, laps=1, report=None):
        lap = 0
        while not laps or lap < laps:
            delta = random.uniform(-speed_variation, speed_variation)
            effective_speed = 1000 / (1000 / speed - delta)
            dense = interpolate_route(waypoints, effective_speed, dt)
            lap += 1
            logger.info("第 %d 圈 · %.2f m/s · 预计 %.0f 秒", lap, effective_speed, len(dense)*dt)
            def progress(fraction):
                if report:
                    report(lap, fraction, effective_speed)

            await self.run_lap(randomize_route(dense, deviation, segments), dt, progress)
            if lap == laps:
                # The next lap normally supplies the closing point.
                start = waypoints[0]
                await asyncio.wait_for(self.channel.set(start["lat"], start["lng"]), 5)
            progress(1.0)
