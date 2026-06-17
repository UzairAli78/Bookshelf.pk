"""Populate the database with original placeholder content for demos.

Usage:
    python manage.py seed_data            # add sample data (idempotent)
    python manage.py seed_data --flush    # delete existing catalog data first

All titles, authors and descriptions below are original placeholders written
for this project and are NOT copied from any real bookstore.
"""

from __future__ import annotations

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.catalog.models import Author, Book, Category
from apps.pages.models import Page

User = get_user_model()

CATEGORIES = [
    ("Fiction", "Immersive novels and short stories to get lost in."),
    ("Non-Fiction", "True stories, ideas and deep dives into the real world."),
    ("Business", "Strategy, leadership and entrepreneurship for the curious."),
    ("Self-Help", "Practical guides for growth, habits and wellbeing."),
    ("Academic", "Course books and references for students and scholars."),
]

AUTHORS = [
    ("Maya Rahimi", "Maya writes literary fiction exploring memory and belonging."),
    ("Daniyal Khan", "Daniyal is a business journalist turned non-fiction author."),
    ("Sara Idris", "Sara coaches founders and writes on productivity."),
    ("Omar Farooq", "Omar is an economist and academic author."),
    ("Hina Malik", "Hina pens warm, character-driven contemporary novels."),
    ("Bilal Ahmed", "Bilal explores psychology and everyday decision-making."),
]

# (title, author_idx, category_idx, price, compare_at, flags)
# flags: featured, bestseller, new_arrival
BOOKS = [
    (
        "The Lantern in the Hallway",
        0,
        0,
        "1450",
        "1800",
        (True, True, False),
        "A quiet, luminous novel about a family reunited by an old house and the "
        "secrets folded into its walls. Spanning three generations, it asks what "
        "we owe the people who shaped us.",
    ),
    (
        "Salt and Other Small Mercies",
        4,
        0,
        "1250",
        None,
        (True, False, True),
        "A tender debut following two strangers whose lives keep colliding across "
        "a single monsoon season in a coastal town.",
    ),
    (
        "The Quiet Quarter",
        0,
        0,
        "1390",
        None,
        (False, True, False),
        "Interlinked short stories about a neighbourhood on the edge of change.",
    ),
    (
        "Build, Then Listen",
        1,
        2,
        "1990",
        "2400",
        (True, True, False),
        "A field guide to building products people actually want, drawn from "
        "interviews with founders who learned the hard way.",
    ),
    (
        "The Long Game of Small Bets",
        1,
        2,
        "1750",
        None,
        (False, False, True),
        "How patient, low-risk experiments compound into outsized results.",
    ),
    (
        "Margins: Notes on Modern Work",
        5,
        1,
        "1550",
        None,
        (True, False, False),
        "A thoughtful look at attention, burnout and meaning in a distracted age.",
    ),
    (
        "Atlas of Ordinary Wonders",
        1,
        1,
        "2100",
        "2500",
        (False, True, True),
        "An illustrated tour of the overlooked science behind everyday life.",
    ),
    (
        "Begin Where You Are",
        2,
        3,
        "1180",
        None,
        (True, True, False),
        "A no-nonsense, compassionate handbook for rebuilding momentum when life "
        "feels stuck.",
    ),
    (
        "The Habit Ledger",
        2,
        3,
        "1320",
        "1600",
        (False, False, True),
        "A practical system for tracking the tiny choices that quietly run your life.",
    ),
    (
        "Calm Is a Skill",
        5,
        3,
        "1090",
        None,
        (True, False, False),
        "Evidence-based techniques to steady your mind under pressure.",
    ),
    (
        "Foundations of Macroeconomics",
        3,
        4,
        "2850",
        None,
        (False, True, False),
        "A clear, example-driven introduction to macroeconomic thinking for "
        "first-year students.",
    ),
    (
        "Statistics for the Real World",
        3,
        4,
        "2650",
        "3100",
        (True, False, True),
        "Demystifies data analysis with worked examples and plain-language proofs.",
    ),
    (
        "The Cartographer's Daughter",
        4,
        0,
        "1490",
        None,
        (False, True, True),
        "A sweeping story of maps, migration and the places we call home.",
    ),
    (
        "Negotiating the Everyday",
        1,
        2,
        "1680",
        None,
        (False, False, False),
        "Practical negotiation tactics for salaries, suppliers and stubborn siblings.",
    ),
    (
        "Mind the Gap: Decisions Under Doubt",
        5,
        1,
        "1740",
        "2000",
        (True, False, False),
        "Why we misjudge risk, and how to think more clearly when it counts.",
    ),
    (
        "A Year of Mondays",
        4,
        0,
        "1230",
        None,
        (False, False, True),
        "Fifty-two linked vignettes about starting over, one week at a time.",
    ),
]

PAGES = [
    (
        "About",
        "about",
        "<p>PageNest is an independent online bookshop on a simple mission: to put "
        "thoughtfully chosen books into more hands. We're a small, reader-led team "
        "that believes a good book can feel like coming home.</p>"
        "<p>Alongside our curated catalogue we run a print-on-demand service, so "
        "writers can bring their own work into print without large minimum orders.</p>"
        "<p>Everything you see here is an original demonstration project built with "
        "Django.</p>",
    ),
    (
        "FAQ",
        "faq",
        "<h3>How long does delivery take?</h3><p>Most orders arrive within 3–5 "
        "working days.</p><h3>Do you offer cash on delivery?</h3><p>Yes — choose "
        "Cash on Delivery at checkout.</p><h3>Can I print my own book?</h3><p>"
        "Absolutely. Visit our Print-on-Demand page to upload a file and get a "
        "quote.</p>",
    ),
    (
        "Privacy Policy",
        "privacy",
        "<p>This is a demonstration store. In a real deployment this page would "
        "describe how customer data is collected, stored and used.</p>",
    ),
    (
        "Terms &amp; Conditions",
        "terms",
        "<p>This is a demonstration store. In a real deployment this page would set "
        "out the terms of sale and use.</p>",
    ),
]


class Command(BaseCommand):
    help = "Seed the database with original placeholder books, categories and pages."

    def add_arguments(self, parser):
        parser.add_argument(
            "--flush",
            action="store_true",
            help="Delete existing books, authors and categories first.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["flush"]:
            self.stdout.write("Flushing existing catalog data…")
            Book.objects.all().delete()
            Author.objects.all().delete()
            Category.objects.all().delete()

        categories = []
        for name, desc in CATEGORIES:
            cat, _ = Category.objects.get_or_create(
                name=name, defaults={"description": desc}
            )
            categories.append(cat)
        self.stdout.write(self.style.SUCCESS(f"Categories: {len(categories)}"))

        authors = []
        for name, bio in AUTHORS:
            name = name.strip()
            author, _ = Author.objects.get_or_create(name=name, defaults={"bio": bio})
            authors.append(author)
        self.stdout.write(self.style.SUCCESS(f"Authors: {len(authors)}"))

        created = 0
        for idx, (
            title,
            a_idx,
            c_idx,
            price,
            compare,
            flags,
            description,
        ) in enumerate(BOOKS):
            featured, bestseller, new_arrival = flags
            book, was_created = Book.objects.get_or_create(
                title=title,
                defaults={
                    "author": authors[a_idx],
                    "category": categories[c_idx],
                    "description": description,
                    "price": Decimal(price),
                    "compare_at_price": Decimal(compare) if compare else None,
                    "stock": 25,
                    "pages": 180 + (idx * 13) % 220,
                    "isbn": f"978-0-00-{100000 + idx:06d}",
                    "publisher": "PageNest Press",
                    "binding": "hardcover" if idx % 3 == 0 else "paperback",
                    "is_featured": featured,
                    "is_bestseller": bestseller,
                    "is_new_arrival": new_arrival,
                },
            )
            if was_created:
                created += 1
        self.stdout.write(self.style.SUCCESS(f"Books created: {created}"))

        for title, slug, body in PAGES:
            Page.objects.get_or_create(
                slug=slug, defaults={"title": title, "body": body}
            )
        self.stdout.write(self.style.SUCCESS(f"CMS pages: {len(PAGES)}"))

        self.stdout.write(
            self.style.SUCCESS("Seed complete. Visit / to view the store.")
        )
