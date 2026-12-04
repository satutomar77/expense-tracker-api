"""CRUD, filtering, pagination and monthly summary for expenses."""
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import Expense, User
from ..schemas import (
    CategoryTotal,
    ExpenseCreate,
    ExpenseOut,
    ExpensePage,
    ExpenseUpdate,
    MonthlySummary,
)

router = APIRouter(prefix="/expenses", tags=["expenses"])


def _get_owned_expense(db: Session, expense_id: int, user: User) -> Expense:
    """Fetch an expense only if it belongs to this user.

    Returning 404 (not 403) for someone else's expense avoids revealing
    that the id exists.
    """
    expense = db.scalar(
        select(Expense).where(Expense.id == expense_id, Expense.owner_id == user.id)
    )
    if expense is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Expense not found")
    return expense


@router.post("", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED)
def create_expense(
    data: ExpenseCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    expense = Expense(**data.model_dump(), owner_id=user.id)
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


@router.get("", response_model=ExpensePage)
def list_expenses(
    category: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    search: str | None = Query(default=None, description="Matches title or notes"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    # Build the filter once and reuse it for both the count and the page query.
    filters = [Expense.owner_id == user.id]
    if category:
        filters.append(Expense.category == category)
    if start_date:
        filters.append(Expense.spent_on >= start_date)
    if end_date:
        filters.append(Expense.spent_on <= end_date)
    if search:
        pattern = f"%{search}%"
        filters.append(Expense.title.ilike(pattern) | Expense.notes.ilike(pattern))

    total = db.scalar(select(func.count()).select_from(Expense).where(*filters)) or 0
    items = db.scalars(
        select(Expense)
        .where(*filters)
        .order_by(Expense.spent_on.desc(), Expense.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return ExpensePage(items=items, total=total, page=page, page_size=page_size)


# NOTE: this route must be declared before "/{expense_id}", otherwise
# "summary" would be treated as an expense id.
@router.get("/summary", response_model=MonthlySummary)
def monthly_summary(
    month: str | None = Query(
        default=None,
        pattern=r"^\d{4}-(0[1-9]|1[0-2])$",
        description="Format YYYY-MM. Defaults to the current month.",
    ),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if month is None:
        today = date.today()
        year, mon = today.year, today.month
    else:
        year, mon = int(month[:4]), int(month[5:])

    first_day = date(year, mon, 1)
    next_month_first = date(year + (mon == 12), (mon % 12) + 1, 1)

    rows = db.execute(
        select(Expense.category, func.sum(Expense.amount), func.count())
        .where(
            Expense.owner_id == user.id,
            Expense.spent_on >= first_day,
            Expense.spent_on < next_month_first,
        )
        .group_by(Expense.category)
        .order_by(func.sum(Expense.amount).desc())
    ).all()

    by_category = [
        CategoryTotal(category=cat, total=Decimal(str(total))) for cat, total, _ in rows
    ]
    return MonthlySummary(
        month=f"{year:04d}-{mon:02d}",
        total=sum((c.total for c in by_category), Decimal("0")),
        count=sum(n for _, _, n in rows),
        by_category=by_category,
    )


@router.get("/{expense_id}", response_model=ExpenseOut)
def get_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return _get_owned_expense(db, expense_id, user)


@router.patch("/{expense_id}", response_model=ExpenseOut)
def update_expense(
    expense_id: int,
    data: ExpenseUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    expense = _get_owned_expense(db, expense_id, user)
    # exclude_unset: only change fields the client actually sent.
    for field, value in data.model_dump(exclude_unset=True).items():
        if value is None and field != "notes":
            continue  # title/amount/category/spent_on can't be cleared
        setattr(expense, field, value)
    db.commit()
    db.refresh(expense)
    return expense


@router.delete("/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    expense = _get_owned_expense(db, expense_id, user)
    db.delete(expense)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
