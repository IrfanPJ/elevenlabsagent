"""Seeds the in-memory repositories with demo data for local development."""
from __future__ import annotations

from app.domain.models import FAQEntry, Member
from app.repositories.base import FAQRepository, MemberRepository

_DEMO_FAQS: list[dict] = [
    {
        "question": "What are your business hours?",
        "answer": "We're open Monday through Friday from 9 AM to 6 PM, and Saturdays from 10 AM to 2 PM.",
        "category": "general",
        "keywords": ["hours", "open", "schedule", "time"],
    },
    {
        "question": "How do I cancel my membership?",
        "answer": "You can cancel anytime by speaking with our team or through your account portal. There are no cancellation fees.",
        "category": "billing",
        "keywords": ["cancel", "membership", "subscription", "stop"],
    },
    {
        "question": "Do you offer refunds?",
        "answer": "Yes, we offer a full refund within 14 days of purchase if you're not satisfied.",
        "category": "billing",
        "keywords": ["refund", "money back", "guarantee"],
    },
    {
        "question": "Where are you located?",
        "answer": "Our main office is located at 123 Market Street. We also offer remote consultations.",
        "category": "general",
        "keywords": ["location", "address", "where"],
    },
]

_DEMO_MEMBERS: list[dict] = [
    {"full_name": "Jordan Lee", "phone": "+15551234567", "email": "jordan.lee@example.com", "plan": "Premium"},
    {"full_name": "Casey Morgan", "phone": "+15557654321", "email": "casey.morgan@example.com", "plan": "Standard"},
]


async def seed_memory_repositories(faq_repo: FAQRepository, member_repo: MemberRepository) -> None:
    existing_faqs, _ = await faq_repo.list(limit=1)
    if not existing_faqs:
        for payload in _DEMO_FAQS:
            await faq_repo.create(FAQEntry(**payload))

    existing_members, _ = await member_repo.list(limit=1)
    if not existing_members:
        for payload in _DEMO_MEMBERS:
            await member_repo.create(Member(**payload))
