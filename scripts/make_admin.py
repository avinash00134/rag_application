# Usage: python -m scripts.make_admin you@example.com
import asyncio, sys
from sqlalchemy import update
from app.database import get_engine
from app.models.user import User

async def main(email: str):
    async with get_engine().begin() as c:
        r = await c.execute(update(User).where(User.email == email.lower()).values(role="admin"))
    print("Promoted" if r.rowcount else "No such user")

asyncio.run(main(sys.argv[1]))
