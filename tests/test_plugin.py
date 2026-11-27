from textwrap import dedent


def test_respx2_mock_fixture(testdir):
    testdir.makepyfile(
        """
        import httpx2
        import pytest

        @pytest.fixture
        def some_fixture():
            yield "foobar"

        def test_plain_fixture(respx2_mock):
            route = respx2_mock.get("https://foo.bar/") % 204
            response = httpx2.get("https://foo.bar/")
            assert response.status_code == 204


        @pytest.mark.respx2(base_url="https://foo.bar", assert_all_mocked=False)
        def test_marked_fixture(respx2_mock):
            route = respx2_mock.get("/") % 204
            response = httpx2.get("https://foo.bar/")
            assert response.status_code == 204
            response = httpx2.get("https://example.org/")
            assert response.status_code == 200


        def test_with_extra_fixture(respx2_mock, some_fixture):
            import respx2
            assert isinstance(respx2_mock, respx2.Router)
            assert some_fixture == "foobar"


        @pytest.mark.respx2(assert_all_mocked=False)
        def test_marked_with_extra_fixture(respx2_mock, some_fixture):
            import respx2
            assert isinstance(respx2_mock, respx2.Router)
            assert some_fixture == "foobar"
        """
    )
    testdir.makeini(
        dedent(
            """
            [pytest]
            asyncio-mode = auto
            asyncio_default_fixture_loop_scope = session
            """
        )
    )
    result = testdir.runpytest("-p", "respx2")
    result.assert_outcomes(passed=4)
