from core import select_workers, update_worker
from orm import (
    create_tables, 
    insert_data_orm, 
    insert_resume_data, 
    select_resumes_avg_compensation,
    join_cte_window,
    lazy_get_workers_with_resume,
    create_products,
    products_in_range,
    products_by_categories,
    products_startwith_A,
    products_without_discount,
    create_customers,
    get_unique_city,
    top_three_products_by_price,
    total_price_stock,
    price_after_discount,
    status_stock,
    reserve_email,
    create_departments,
    create_employees,
    count_employees,
    avg_salary,
    count_active_and_inactive,
    employees_by_years
)

# create_tables()
# insert_data()

create_tables()
# insert_data_orm()
# select_workers()
# update_worker(2)
# insert_resume_data()
# select_resumes_avg_compensation()
# join_cte_window()
# lazy_get_workers_with_resume()


create_products()
create_customers()
create_departments()
create_employees()
# products_in_range()
# products_by_categories()
# products_startwith_A()
# products_without_discount()
# get_unique_city()
# top_three_products_by_price()
# total_price_stock()
# price_after_discount()
# status_stock()
# reserve_email()
# count_employees()
# avg_salary()
# count_active_and_inactive()
employees_by_years()