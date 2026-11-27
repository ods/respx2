import httpx2
import pytest

import respx2
from respx2.fixtures import *  # noqa: F401, F403

pytest_plugins = ["pytester"]


@pytest.fixture
async def client():
    async with httpx2.AsyncClient() as client:
        yield client


@pytest.fixture
async def my_mock():
    async with respx2.mock(
        base_url="https://httpx2.mock", using="httpcore2"
    ) as respx2_mock:
        respx2_mock.get("/", name="index").respond(404)
        yield respx2_mock


@pytest.fixture(scope="session")
async def mocked_foo(session_event_loop):
    async with respx2.mock(
        base_url="https://foo.api/api/", using="httpcore2"
    ) as respx2_mock:
        respx2_mock.get("/", name="index").respond(202)
        respx2_mock.get("/bar/", name="bar")
        yield respx2_mock


@pytest.fixture(scope="session")
async def mocked_ham(session_event_loop):
    async with respx2.mock(
        base_url="https://ham.api", using="httpcore2"
    ) as respx2_mock:
        respx2_mock.get("/", name="index").respond(200)
        yield respx2_mock
