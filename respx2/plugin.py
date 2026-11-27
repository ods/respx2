from typing import cast

import pytest

import respx2

from .router import MockRouter


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "respx2(assert_all_called=False, assert_all_mocked=False, base_url=...): "
        "configure the respx2_mock fixture. "
        "See https://github.com/ods/respx2 for configuration documentation",
    )


@pytest.fixture
def respx2_mock(request):
    respx2_marker = request.node.get_closest_marker("respx2")

    mock_router: MockRouter = (
        respx2.mock
        if respx2_marker is None
        else cast(MockRouter, respx2.mock(**respx2_marker.kwargs))
    )

    with mock_router:
        yield mock_router
