# version_4_library_system.py
# Goal: a small but complete library management system.
# Demonstrates: classes, inheritance, abstract methods,
#               dataclasses, __repr__, __str__, composition.

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import List, Optional


# ── Base class ─────────────────────────────────────────────────

@dataclass
class LibraryItem(ABC):
    item_id:   str
    title:     str
    available: bool = True

    @abstractmethod
    def checkout_duration(self) -> int:
        """Return how many days this item can be borrowed."""

    def checkout(self) -> Optional["Loan"]:
        if not self.available:
            print(f"  '{self.title}' is not available.")
            return None
        self.available = False
        due = date.today() + timedelta(days=self.checkout_duration())
        loan = Loan(item=self, due_date=due)
        print(f"  Checked out: '{self.title}' — due {due}")
        return loan

    def __str__(self):
        status = "Available" if self.available else "Checked out"
        return f"[{self.item_id}] {self.title} ({status})"


# ── Concrete item types ────────────────────────────────────────

@dataclass
class Book(LibraryItem):
    author: str = ""
    pages:  int = 0

    def checkout_duration(self) -> int:
        return 21   # 3 weeks

    def __repr__(self):
        return f"Book({self.title!r}, author={self.author!r})"


@dataclass
class DVD(LibraryItem):
    director: str   = ""
    runtime:  int   = 0   # minutes

    def checkout_duration(self) -> int:
        return 7   # 1 week

    def __repr__(self):
        return f"DVD({self.title!r}, director={self.director!r})"


@dataclass
class Magazine(LibraryItem):
    issue: str = ""

    def checkout_duration(self) -> int:
        return 7

    def __repr__(self):
        return f"Magazine({self.title!r}, issue={self.issue!r})"


# ── Loan ──────────────────────────────────────────────────────

@dataclass
class Loan:
    item:     LibraryItem
    due_date: date

    def is_overdue(self) -> bool:
        return date.today() > self.due_date

    def return_item(self):
        self.item.available = True
        status = "OVERDUE" if self.is_overdue() else "on time"
        print(f"  Returned: '{self.item.title}' ({status})")


# ── Library ───────────────────────────────────────────────────

class Library:
    def __init__(self, name: str):
        self.name:  str               = name
        self.items: List[LibraryItem] = []
        self.loans: List[Loan]        = []

    def add(self, item: LibraryItem):
        self.items.append(item)

    def search(self, query: str) -> List[LibraryItem]:
        q = query.lower()
        return [i for i in self.items if q in i.title.lower()]

    def checkout(self, item_id: str) -> Optional[Loan]:
        for item in self.items:
            if item.item_id == item_id:
                loan = item.checkout()
                if loan:
                    self.loans.append(loan)
                return loan
        print(f"  Item {item_id!r} not found.")
        return None

    def overdue(self) -> List[Loan]:
        return [l for l in self.loans if l.is_overdue() and not l.item.available]

    def summary(self):
        available = sum(1 for i in self.items if i.available)
        print(f"\n{self.name}")
        print(f"  Total items:     {len(self.items)}")
        print(f"  Available:       {available}")
        print(f"  Checked out:     {len(self.items) - available}")
        print(f"  Overdue loans:   {len(self.overdue())}")


# ── Demo ───────────────────────────────────────────────────────

if __name__ == "__main__":
    lib = Library("Ottumwa Public Library")

    lib.add(Book("B001",  "The Pragmatic Programmer", author="Hunt & Thomas", pages=352))
    lib.add(Book("B002",  "Clean Code",               author="Robert Martin",  pages=464))
    lib.add(DVD("D001",   "2001: A Space Odyssey",    director="Kubrick", runtime=149))
    lib.add(Magazine("M001", "National Geographic — July 2024", issue="July 2024"))

    print("=== Checkout ===")
    loan1 = lib.checkout("B001")
    loan2 = lib.checkout("D001")
    lib.checkout("B001")   # should say not available

    print("\n=== Search ===")
    for item in lib.search("code"):
        print(f"  {item}")

    print("\n=== Return ===")
    if loan1:
        loan1.return_item()

    lib.summary()
