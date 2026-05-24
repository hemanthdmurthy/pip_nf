import asyncio
from sqlalchemy.future import select
from app.core.database import SessionLocal
from app.models.user import User
from app.core.security import get_password_hash

async def main():
    async with SessionLocal() as db:
        email = "murthy@placementintelportal.com"
        password = "murthyPassword123"
        
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalars().first()
        
        hashed_pwd = get_password_hash(password)
        if user:
            user.hashed_password = hashed_pwd
            user.is_active = True
            print(f"[+] Found existing user '{email}'. Password updated successfully to '{password}'!")
        else:
            new_user = User(
                email=email,
                hashed_password=hashed_pwd,
                is_active=True,
                is_superuser=False
            )
            db.add(new_user)
            print(f"[+] Created new user '{email}' with password '{password}'!")
        await db.commit()

if __name__ == "__main__":
    asyncio.run(main())
