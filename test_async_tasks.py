import asyncio
import pytest
import aiohttp
import aiosqlite
import time



async def get_resolved_future(value):
    future = asyncio.Future()
    future.set_result(value)
    return future

@pytest.mark.asyncio
async def test_future_resolves(event_loop):
    expected = "Success"
    future = await get_resolved_future(expected)
    result = await future
    assert result == expected




async def get_rejected_future(exception):
    future = asyncio.Future()
    future.set_exception(exception)
    return future

@pytest.mark.asyncio
async def test_future_rejects(event_loop):
    expected_error = ValueError("Ошибка в Future")
    future = await get_rejected_future(expected_error)
    
    with pytest.raises(ValueError, match="Ошибка в Future"):
        await future





async def fetch_api_data(url):
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            return response.status, await response.json()

@pytest.mark.asyncio
async def test_http_request(event_loop):
    url = "https://httpbin.org/get"
    status, data = await fetch_api_data(url)
    assert status == 200
    assert data["url"] == url




async def add_user_to_db(db_path, user_id, name):
    async with aiosqlite.connect(db_path) as db:
        await db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER, name TEXT)")
        await db.execute("INSERT INTO users (id, name) VALUES (?, ?)", (user_id, name))
        await db.commit()

@pytest.mark.asyncio
async def test_database_insert(event_loop, tmp_path):
    db_file = tmp_path / "test.db"
    await add_user_to_db(str(db_file), 1, "Alice")

    async with aiosqlite.connect(str(db_file)) as db:
        async with db.execute("SELECT name FROM users WHERE id = 1") as cursor:
            row = await cursor.fetchone()
            assert row is not None
            assert row[0] == "Alice"





def blocking_io_task(seconds):
    time.sleep(seconds)
    return "Готово"

async def run_in_separate_thread(seconds):
    return await asyncio.to_thread(blocking_io_task, seconds)

@pytest.mark.asyncio
async def test_run_in_thread(event_loop):
    result = await run_in_separate_thread(0.1)
    assert result == "Готово"