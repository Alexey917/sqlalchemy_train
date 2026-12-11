from sqlalchemy import text, select, update 
from database import async_engine, sync_engine
from models import metadata_obj, workers_table
from sqlalchemy import insert

async def get123():
    async with async_engine.begin() as conn:
        res = await conn.execute(text("SELECT VERSION()"))
        print(f'res={res.first()}')


def create_tables():
    metadata_obj.drop_all(sync_engine) # удалим все таблицы(как бы заново создаем каждый раз наши таблицы)
    metadata_obj.create_all(sync_engine) # создаест все наши таблицы 


def insert_data():
    with sync_engine.connect() as conn:
        
        conn.execute(insert(workers_table).values(
            [
                {"username": "Bob"}, 
                {"username": "Volk"},
            ]
        ))
        conn.commit()


def select_workers():
    with sync_engine.connect() as conn:
        query = conn.execute(select(workers_table))
        workers = query.all()
        print(f'workers={workers}')


def update_worker(worker_id: int, new_username: str = 'Misha'):
    with sync_engine.connect() as conn:
        # stmt = text("UPDATE workers SET username=:username WHERE id=:id")
        # stmt = stmt.bindparams(username=new_username, id=worker_id)

        # stmt = update(workers_table).where(workers_table.c.id == worker_id)

        stmt = update(workers_table).values(username=new_username).filter_by(id=worker_id)

        conn.execute(stmt)
        conn.commit()

