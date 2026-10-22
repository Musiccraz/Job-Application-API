import asyncio
from datetime import timedelta

from sqlalchemy import select

from app.core.security import hash_password
from app.core.time import utcnow
from app.db.session import AsyncSessionLocal, engine
from app.models import Application, ApplicationStatus, Company, User

DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "DemoPass123"

COMPANIES = [
    ("Google", "https://careers.google.com"),
    ("Microsoft", "https://careers.microsoft.com"),
    ("Amazon", "https://www.amazon.jobs"),
    ("Infosys", "https://www.infosys.com/careers"),
    ("TCS", "https://www.tcs.com/careers"),
    ("Freshworks", "https://www.freshworks.com/company/careers"),
]

# (company, role, status, days spent in that status)
APPLICATIONS = [
    ("Google", "Backend Engineer", ApplicationStatus.APPLIED, 10),
    ("Microsoft", "Python Developer", ApplicationStatus.APPLIED, 8),
    ("Amazon", "SDE I", ApplicationStatus.APPLIED, 2),
    ("Infosys", "Software Engineer", ApplicationStatus.INTERVIEW, 5),
    ("TCS", "AI Engineer", ApplicationStatus.OFFER, 3),
    ("Freshworks", "Platform Engineer", ApplicationStatus.REJECTED, 12),
]


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        companies: dict[str, Company] = {}
        for name, website in COMPANIES:
            company = await session.scalar(select(Company).where(Company.name == name))
            if company is None:
                company = Company(name=name, website=website)
                session.add(company)
            companies[name] = company

        user = await session.scalar(select(User).where(User.email == DEMO_EMAIL))
        if user is None:
            user = User(email=DEMO_EMAIL, hashed_password=hash_password(DEMO_PASSWORD))
            session.add(user)

        await session.flush()

        existing = await session.scalar(
            select(Application.id).where(Application.user_id == user.id).limit(1)
        )
        if existing is not None:
            await session.commit()
            print("Already seeded: companies and user checked, applications skipped.")
            return

        now = utcnow()
        for company_name, role, status, days in APPLICATIONS:
            changed_at = now - timedelta(days=days)
            session.add(
                Application(
                    user_id=user.id,
                    company_id=companies[company_name].id,
                    role=role,
                    status=status,
                    created_at=changed_at,
                    status_changed_at=changed_at,
                )
            )

        await session.commit()
        print(
            f"Seeded {len(COMPANIES)} companies and {len(APPLICATIONS)} applications."
        )
        print(f"Demo login: {DEMO_EMAIL} / {DEMO_PASSWORD}")


async def main() -> None:
    await seed()
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
