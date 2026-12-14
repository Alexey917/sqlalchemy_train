from sqlalchemy import Table, Column, Integer, String, MetaData, CheckConstraint, Index, Numeric
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, func, DateTime
from datetime import datetime
from typing import Annotated
from decimal import Decimal
import enum

metadata_obj = MetaData() # Здесь будет храниться вся информация о наших таблицах

# императивный метод создания модели
workers_table = Table(
    "workers",
    metadata_obj,
    Column("id", Integer, primary_key=True),
    Column("username", String)
)

pk = Annotated[int, mapped_column(primary_key=True)]
created_at = Annotated[datetime, mapped_column(DateTime(timezone=True), server_default=func.now())]
updated_at = Annotated[datetime, mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())]
str_256 = Annotated[str, 256]

# Декларативный метод

# этот класс по сути как переменная метаданных, также позволяет хранить инфу о наших таблицах
class Base(DeclarativeBase):
    type_annotation_map = {
        str_256: String(256)
    }

    def __repr__(self):
        cols=[]
        for col in self.__table__.columns.keys():
            cols.append(f"{col}={getattr(self, col)}")
        return f"<{self.__class__.__name__} {','.join(cols)}>"


class Workers(Base):
    __tablename__ = "workers"

    id: Mapped[pk]
    username: Mapped[str_256]

    resume: Mapped[list["Resume"]] = relationship()


class Workload(enum.Enum):
    parttime = "parttime"
    fulltime = "fulltime"


class Resume(Base):
    __tablename__ = "resume"

    id: Mapped[pk]
    title: Mapped[str_256]
    compensation: Mapped[int | None]
    workload: Mapped[Workload]
    worker_id: Mapped[int] = mapped_column(ForeignKey("workers.id", ondelete="CASCADE"))
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]

    workers: Mapped["Workers"] = relationship()

    __table_args__ = (
        Index("title_index", "title"),
        CheckConstraint("compensation > 0", name="compensation_positive")
    )


class Products(Base):
    __tablename__ = "products" 

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable = False)
    category: Mapped[str] = mapped_column(String(200), nullable = False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable = False)
    stock: Mapped[int] = mapped_column(default=0, nullable = False)
    discount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), default=None)

    __table_args__ = (
        CheckConstraint("price >= 0.00", name="positive_price"),
        CheckConstraint("stock >= 0", name="positive_stock"),
    )


class Customers(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable = False)
    city: Mapped[str] = mapped_column(String(100))
    email: Mapped[str | None] = mapped_column(String(255), unique=True)
    active: Mapped[int] = mapped_column(default=0)

    __table_args__ = (
        CheckConstraint("active IN (0, 1)", name="possible_active"),
    )


class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)


class Employees(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id", ondelete="CASCADE"))
    manager_id: Mapped[int | None]
    salary: Mapped[Decimal] = mapped_column(nullable=False)
    hire_date: Mapped[str] = mapped_column(String(200))
    active: Mapped[int] = mapped_column(default=0)
    city: Mapped[str] = mapped_column(String(100))

    __table_args__ = (
         CheckConstraint("active IN (0, 1)", name="possible_active"),
    )

#  = mapped_column(ForeignKey("manager.id", ondelete="CASCADE"))