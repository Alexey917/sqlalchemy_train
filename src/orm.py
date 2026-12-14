from sqlalchemy import text, select, func, Integer, cast, and_, or_, Numeric, Float, case
from database import async_engine, sync_engine, sync_factory
from models import metadata_obj, workers_table, Workers, Base, Resume, Products, Customers, Department, Employees
from sqlalchemy import insert
from sqlalchemy.orm import aliased, joinedload, selectinload
 
resumes = [
    {"title": "Python Backend developer", "compensation": 65000, "workload": "fulltime", "worker_id": 1},
    {"title": "AI Engineer", "compensation": 120000, "workload": "fulltime", "worker_id": 2},
    {"title": "Python Engineer", "compensation": 100000, "workload": "fulltime", "worker_id": 1},
    {"title": "Python Developer", "compensation": 90000, "workload": "parttime", "worker_id": 3},
    {"title": "Frontend Developer", "compensation": 85000, "workload": "fulltime", "worker_id": 4},
    {"title": "Data Engineer", "compensation": 135000, "workload": "parttime", "worker_id": 5},
]

workers = [
    {"id": 1, "username": "Bobr"},
    {"id": 2, "username": "Vlad"},
    {"id": 3, "username": "Grisha"},
    {"id": 4, "username": "Vladimir"},
    {"id": 5, "username": "Vitalya"},
]

def create_tables():
    Base.metadata.drop_all(sync_engine) # удалим все таблицы(как бы заново создаем каждый раз наши таблицы)
    Base.metadata.create_all(sync_engine) # создаест все наши таблицы 


def insert_data_orm():
    with sync_factory() as session:
        for worker in workers:
            result = Workers(id=worker["id"], username=worker["username"])
            session.add(result)

        session.commit()


def insert_resume_data():
    with sync_factory() as session:
        for resume in resumes:
            result = Resume(
                title=resume["title"],
                compensation=resume["compensation"],
                workload=resume["workload"],
                worker_id=resume["worker_id"]
            )
            session.add(result)
        session.commit()



def select_workers(worker_id: int):
    with sync_factory() as session:
        # query = session.get(Workers, worker_id)
        query = select(Workers)
        worker = session.execute(query)
        result = worker.scalars().all() 
        print(f'result={result}')


def update_worker(worker_id: int, new_username: str):
    with sync_factory() as session:
        query = session.get(Workers, worker_id)
        query.username = new_username

        session.refresh()
        session.commit()


def select_resumes_avg_compensation(like_language: str = 'Python'):
    """
    select workload, avg(compensation)::int as avg_compensation
    from resume
    where title like '%Python%' and compensation > 40000
    group by workload
    having avg(compensation)::int > 70000
    """
    with sync_factory() as session:
        query = (
            select(
                Resume.workload,
                cast(func.avg(Resume.compensation), Integer).label("avg_compensation")
            )
            .select_from(Resume)
            .where(and_(
                Resume.title.contains(like_language),
                Resume.compensation > 40000
            ))
            .group_by(Resume.workload)
            .having(cast(func.avg(Resume.compensation), Integer) > 70000)
        )
        print(query.compile(compile_kwargs={"litarel_binds": True}))
        resumes = session.execute(query)
        result = resumes.all()
        print(result)


def join_cte_window():
    """
    with helper2 as (
        select *, r.compensation - avg_workload_compensation as compensation_deff
        from (select w.id, w.username, r.compensation, r.workload,
        avg(r.compensation) over (partition by r.workload)::int as avg_workload_compensation
        from resume r
        inner join workers w on r.worker_id = w.id) helper
    )
    select * from helper2
    order by compensation_deff desc
    """
    with sync_factory() as session:
            r = aliased(Resume)
            w = aliased(Workers)

            subq = (
                select(
                    w.id, 
                    w.username, 
                    r.compensation, 
                    r.workload,
                    func.avg(r.compensation).over(partition_by=r.workload).cast(Integer).label("avg_workload_compensation")
                )
                .join(w, r.worker_id == w.id).subquery("helper1")
            )
            cte = (
                select(
                subq.c.id,
                subq.c.username,
                subq.c.compensation,
                subq.c.workload,
                subq.c.avg_workload_compensation,
                (subq.c.compensation - subq.c.avg_workload_compensation).label("compensation_deff")
                )
                .cte("helper2")
            )
            query = (
                select(cte).order_by(cte.c.compensation_deff.desc())
            )

            result = session.execute(query)
            res = result.all()
            print(f'result={res}')


def lazy_get_workers_with_resume():
    with sync_factory() as session:
        # query = select(Workers)
        # query = select(Workers).options(joinedload(Workers.resume))
        query = select(Workers).options(selectinload(Workers.resume))

        result = session.execute(query)
        res = result.scalars().all()

        worker_1 = res[0].resume
        print(worker_1)

        worker_2 = res[1].resume
        print(worker_2)


# INSERT INTO customers (id, name, city, email, active) VALUES (1, 'Анна', 'Москва', 'anna@mail.ru', 1), (2, 'Борис', 'Казань', NULL, 1), (3, 'Вера', 'Москва', 'vera@mail.ru', 0), (4, 'Глеб', 'Тула', NULL, 1);
# INSERT INTO products (id, name, category, price, stock, discount) VALUES (1, 'Абрикос', 'fruit', 150, 4, 0.2), (2, 'Банан', 'fruit', 60, 0, 0), (3, 'Ноутбук', 'electronics', 1200, 3, 0.05), (4, 'Лампа', 'home', 300, 7, NULL), (5, 'Апельсин', 'fruit', 100, 10, 0.1);
# INSERT INTO orders (id, customer_id, order_date, status) VALUES (1, 1, '2026-01-10', 'completed'), (2, 2, '2026-01-15', 'pending'), (3, 1, '2026-02-02', 'completed'), (4, 3, '2026-02-10', 'cancelled');
# INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (1, 1, 2, 140), (1, 4, 1, 300), (2, 3, 1, 1200), (3, 5, 3, 90), (4, 2, 5, 60);

# INSERT INTO departments (id, name) VALUES (1, 'IT'), (2, 'HR'), (3, 'Sales'), (4, 'Support');
# INSERT INTO employees (id, name, department_id, manager_id, salary, hire_date, active, city) VALUES 
# (1, 'Антон', 1, NULL, 120000, '2020-02-10', 1, 'Москва'), 
# (2, 'Белла', 2, NULL, 90000, '2019-06-01', 1, 'Казань'), 
# (3, 'Вадим', 3, NULL, 110000, '2021-03-15', 1, 'Москва'), 
# (4, 'Галина', 1, 1, 80000, '2022-09-20', 1, 'Тула'), 
# (5, 'Денис', 1, 1, 80000, '2023-01-11', 0, 'Москва'), 
# (6, 'Елена', 3, 3, 70000, '2024-04-05', 1, 'Казань'), 
# (7, 'Жора', NULL, NULL, 60000, '2025-05-01', 1, 'Пермь');


def create_products():
    with sync_factory() as session:
        products_1 = Products(id=1, name='Абрикос', category='fruit', price=150, stock=4, discount=0.2)
        products_2 = Products(id=2, name='Банан', category='fruit', price=60, stock=0, discount=0)
        products_3 = Products(id=3, name='Ноутбук', category='electronics', price=1200, stock=3, discount=0.05)
        products_4 = Products(id=4, name='Лампа', category='home', price=300, stock=7, discount=None)
        products_5 = Products(id=5, name='Апельсин', category='fruit', price=100, stock=10, discount=0.1)

        session.add_all([products_1, products_2, products_3, products_4, products_5])
        session.commit()


def create_customers():
    with sync_factory() as session:
        customer_1 = Customers(id=1, name='Анна', city='Москва', email='anna@mail.ru', active=1)
        customer_2 = Customers(id=2, name='Борис', city='Казань', email=None, active=1)
        customer_3 = Customers(id=3, name='Вера', city='Москва', email='vera@mail.ru', active=0)
        customer_4 = Customers(id=4, name='Глеб', city='Тула', email=None, active=1)

        session.add_all([customer_1, customer_2, customer_3, customer_4])
        session.commit()


def create_departments():
    with sync_factory() as session:
        dep_1 = Department(id=1, name='IT')
        dep_2 = Department(id=2, name='HR')
        dep_3 = Department(id=3, name='Sales')
        dep_4 = Department(id=4, name='Support')

        session.add_all([dep_1, dep_2, dep_3, dep_4])
        session.commit()


def create_employees():
    with sync_factory() as session:
        emp_1 = Employees(
            id=1, 
            name='Антон', 
            department_id=1, 
            manager_id=None, 
            salary=120000, 
            hire_date='2020-02-10', 
            active=1, 
            city='Москва'
        )
        emp_2 = Employees(
            id=2, 
            name='Белла', 
            department_id=2, 
            manager_id=None, 
            salary=90000, 
            hire_date='2019-06-01', 
            active=1, 
            city='Казань'
        )
        emp_3 = Employees(
            id=3, 
            name='Вадим', 
            department_id=3, 
            manager_id=None, 
            salary=110000, 
            hire_date='2021-03-15', 
            active=1, 
            city='Москва'
        )
        emp_4 = Employees(
            id=4, 
            name='Галина', 
            department_id=1, 
            manager_id=1, 
            salary=80000, 
            hire_date='2022-09-20', 
            active=1, 
            city='Тула'
        )
        emp_5 = Employees(
            id=5, 
            name='Денис', 
            department_id=1, 
            manager_id=1, 
            salary=80000, 
            hire_date='2023-01-11', 
            active=0, 
            city='Москва'
        )
        emp_6 = Employees(
            id=6, 
            name='Елена', 
            department_id=3, 
            manager_id=3, 
            salary=70000, 
            hire_date='2024-04-05', 
            active=1, 
            city='Казань'
        )
        emp_7 = Employees(
            id=7, 
            name='Жора', 
            department_id=None, 
            manager_id=None, 
            salary=60000, 
            hire_date='2025-05-01', 
            active=1, 
            city='Пермь'
        )

        session.add_all([emp_1, emp_2, emp_3, emp_4, emp_5, emp_6, emp_7])
        session.commit()



def products_in_range():
    with sync_factory() as session:
        query = select(
            Products.id, 
            Products.name, 
            Products.price
        ).where(and_(
            Products.price >= 100,
            Products.price <= 500
        )).order_by(Products.price, Products.id)

        products = session.execute(query)
        result = products.all()
        print(f'result={result}')


def products_by_categories():
    with sync_factory() as session:
        query = select(
            Products.name,
            Products.category
        ).where(or_(
            Products.category == 'fruit',
            Products.category == 'home'
        )).order_by(Products.category, Products.name)

        products = session.execute(query)
        result = products.all()
        print(f'result={result}')


def products_startwith_A():
    with sync_factory() as session:
        query = select(
            Products.id, Products.name
        ).where(Products.name.like("А%")).order_by(Products.id)
        products = session.execute(query)
        result = products.all()
        print(f'result={result}')


def products_without_discount():
    with sync_factory() as session:
        query = select(
            Products.id, Products.name
        ).where(Products.discount.is_(None)).order_by(Products.id)
        products = session.execute(query)
        result = products.all()
        print(f'result={result}')


def get_unique_city():
    with sync_factory() as session:
        query = select(Customers.city.label("city")).distinct().order_by(Customers.city)
        cities = session.execute(query)
        result = cities.scalars().all()
        print(f'result={result}')


def top_three_products_by_price():
    with sync_factory() as session:
        query = select(Products.name, Products.price).order_by(Products.price.desc()).limit(3)
        top = session.execute(query)
        result = top.all()
        print(f'result={result}')


def total_price_stock():
    with sync_factory() as session:
        query = select(
            Products.name, 
            (Products.price * Products.stock).label("inventory_value")
        ).order_by(Products.id)
        total = session.execute(query)
        result = total.all()
        print(f'result={result}')


def price_after_discount():
    with sync_factory() as session:
        raw_price = Products.price - (Products.price * func.coalesce(Products.discount, 0))
        query = select(
            Products.name,
            func.round(
                raw_price
                .cast(Numeric), 2)
                .cast(Float)
                .label("final_price")
        )
        price = session.execute(query)
        result = price.all()
        print(f'result={result}')


def status_stock():
    with sync_factory() as session:
        query = select(
            Products.name,
            case(
                (Products.stock == 0, "нет в наличии"),
                (and_(Products.stock >= 1, Products.stock <= 5), "мало"),
                else_="достаточно"
            ).label("stock_status")
        ).order_by(Products.id)
        status = session.execute(query)
        result = status.all()
        print(f'result={result}')


def reserve_email():
    with sync_factory() as session:
        query = select(
            Customers.name, 
            func.coalesce(Customers.email, "нет email")
            .label("email")
        ).order_by(Customers.id)
        email = session.execute(query)
        result = email.all()
        print(f'result={result}')


def count_employees():
    with sync_factory() as session:
        query = select(func.count(Employees.id).label("employee_count"))
        count_employees = session.execute(query)
        result = count_employees.scalars().one()
        print(f'result={result}')


def avg_salary():
    with sync_factory() as session:
        query = select(func.round(func.avg(Employees.salary), 2).label("average_salary")).where(Employees.active == 1)
        avg = session.execute(query)
        result = avg.scalar()
        print(f'result={result}')


def count_active_and_inactive():
    with sync_factory() as session:
        subquery = (
            select(func.count(Employees.active).label("active_count")).where(Employees.active == 1).scalar_subquery()
        )
        query = (
            select(
                func.count(Employees.active).label("inactive_count"),
                subquery
            ).where(Employees.active == 0)
        )
        counts = session.execute(query)
        result = counts.one()
        print(f'result={result}')


def employees_by_years():
    with sync_factory() as session:
        query = select(
            func.left(Employees.hire_date, 4).label("hire_year"),
            func.count(Employees.id).label("employee_count")
        ).group_by("hire_year").order_by("hire_year")

        by_year = session.execute(query)
        result = by_year.all()
        print(f'result={result}')



    
