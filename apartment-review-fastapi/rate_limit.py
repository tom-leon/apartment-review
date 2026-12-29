"""How often one visitor may use the API. The counts live in memory only: the app runs
as one copy, and no internet address is ever written to the database."""

from collections import Counter
from ipaddress import ip_address, ip_network
from threading import Lock
from time import time
from typing import Annotated, Optional

from fastapi import Depends, HTTPException, Request, status

from controllers.auth import reviewer
from models import User

MINUTE = 60
DAY = 24 * 60 * MINUTE


class Limit:
    """Counts what each visitor does, and forgets every count when the time is up."""

    def __init__(self, most: int, seconds: int) -> None:
        self.most = most
        self.seconds = seconds
        self.period = 0
        self.counts: Counter[str] = Counter()
        self.lock = Lock()

    def is_passed(self, request: Request) -> bool:
        """Counts this request; True when its visitor has had their share."""
        visitor = visitor_address(request)
        if visitor is None:
            return False
        with self.lock:
            period = int(time() // self.seconds)
            if period != self.period:
                self.period = period
                self.counts.clear()
            self.counts[visitor] += 1
            return self.counts[visitor] > self.most


requests = Limit(100, MINUTE)
sign_ins = Limit(10, MINUTE)
# For visitors who are not signed in. A review takes one pick, and a retry one more.
reviews = Limit(5, DAY)
picks = Limit(10, DAY)


def visitor_address(request: Request) -> Optional[str]:
    """The visitor's internet address, which DigitalOcean adds to every request. None
    on a local machine, and for DigitalOcean's own check that the app is up."""
    try:
        # The last one, in case the visitor sent a made-up one along.
        address = ip_address(request.headers.getlist("do-connecting-ip")[-1])
    except (IndexError, ValueError):
        return None
    # A home gets a whole block of the long, newer addresses: count the block as one.
    if address.version == 6:
        return str(ip_network(f"{address}/64", strict=False))
    return str(address)


def _slow_down() -> HTTPException:
    return HTTPException(
        status.HTTP_429_TOO_MANY_REQUESTS, "Too many requests. Wait a minute"
    )


async def limit_requests(request: Request) -> None:
    if requests.is_passed(request):
        raise _slow_down()


async def limit_sign_ins(request: Request) -> None:
    if sign_ins.is_passed(request):
        raise _slow_down()


async def limit_reviews(
    request: Request, user: Annotated[Optional[User], Depends(reviewer)]
) -> None:
    if user is None and reviews.is_passed(request):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sign in first")


async def limit_picks(
    request: Request, user: Annotated[Optional[User], Depends(reviewer)]
) -> None:
    if user is None and picks.is_passed(request):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sign in first")
