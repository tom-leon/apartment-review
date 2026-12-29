from fastapi import HTTPException, status
from starlette.types import ASGIApp, Message, Receive, Scope, Send

# A full review is about 10 KB at most, a Google sign-in about 2 KB.
MOST_BYTES = 100_000


class BodyLimit:
    """Stops reading a request once it is bigger than anything the site sends, so a
    few giant ones cannot fill the server's memory and take the site down."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        read = 0

        async def counted() -> Message:
            nonlocal read
            message = await receive()
            read += len(message.get("body", b""))
            if read > MOST_BYTES:
                raise HTTPException(
                    status.HTTP_413_CONTENT_TOO_LARGE, "That is too big"
                )
            return message

        await self.app(scope, counted, send)
