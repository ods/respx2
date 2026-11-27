<p align="center" style="margin: 0 0 10px">
  <img width="350" height="208" src="img/respx2.png" alt="RESPX2">
</p>

<h1 align="center" style="font-size: 3rem; margin: -15px 0">
RESPX2
</h1>

---

RESPX2 is a fork of [RESPX](https://lundberg.github.io/respx/), originally
published at the [RESPX repository](https://github.com/lundberg/respx).

Mock [HTTPX2](https://pydantic.dev/docs/httpx2/) with awesome request patterns and response side effects.

[![tests](https://img.shields.io/github/actions/workflow/status/ods/respx2/test.yml?label=tests&logo=github&logoColor=white&style=flat-square)](https://github.com/ods/respx2/actions/workflows/test.yml) [![codecov](https://img.shields.io/codecov/c/github/ods/respx2?logo=codecov&logoColor=white&style=flat-square)](https://codecov.io/gh/ods/respx2) [![PyPi Version](https://img.shields.io/pypi/v/respx2?logo=pypi&logoColor=white&style=flat-square)](https://pypi.org/project/respx2/) [![PyPI Downloads](https://img.shields.io/pypi/dm/respx2?style=flat-square&logo=pypi&logoColor=white&color=mediumpurple)](https://pypi.org/project/respx2/) [![Python Versions](https://img.shields.io/pypi/pyversions/respx2?logo=python&logoColor=white&style=flat-square)](https://pypi.org/project/respx2/)


## QuickStart

RESPX2 is a simple, *yet powerful*, utility for mocking out [HTTPX2](https://pydantic.dev/docs/httpx2/) and [HTTPCore2](https://pydantic.dev/docs/httpx2/httpcore2/).

Start by [patching](guide.md#mock-httpx2) `HTTPX2`, using `respx2.mock`, then add request [routes](guide.md#routing-requests) to mock [responses](guide.md#mocking-responses).

``` python
import httpx2
import respx2

from httpx2 import Response


@respx2.mock
def test_example():
    my_route = respx2.get("https://foo.bar/").mock(return_value=Response(204))
    response = httpx2.get("https://foo.bar/")
    assert my_route.called
    assert response.status_code == 204
```

> Read the [User Guide](guide.md) for a complete walk-through.


### pytest + httpx2

For a neater `pytest` experience, RESPX2 includes a `respx2_mock` *fixture* for easy `HTTPX2` mocking, along with an optional `respx2` *marker* to fine-tune the mock [settings](api.md#configuration).

``` python
import httpx2
import pytest


def test_default(respx2_mock):
    respx2_mock.get("https://foo.bar/").mock(return_value=httpx2.Response(204))
    response = httpx2.get("https://foo.bar/")
    assert response.status_code == 204


@pytest.mark.respx2(base_url="https://foo.bar")
def test_with_marker(respx2_mock):
    respx2_mock.get("/baz/").mock(return_value=httpx2.Response(204))
    response = httpx2.get("https://foo.bar/baz/")
    assert response.status_code == 204
```


## Installation

Install with pip:

``` console
$ pip install respx2
```

Requires Python 3.11+ and HTTPX2.
See the [project repository](https://github.com/ods/respx2) for the changelog and older HTTPX2 compatibility notes.
