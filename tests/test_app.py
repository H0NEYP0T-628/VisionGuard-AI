import pytest


def test_startup_and_navigation():
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file("app.py", default_timeout=30).run()
    assert not app.exception and not app.error
    app.sidebar.slider[0].set_value(.75).run()
    assert app.sidebar.slider[0].value == .75
    app.sidebar.button[0].click().run()
    assert app.sidebar.slider[0].value == .35
    for page in app.sidebar.radio[0].options:
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception and not app.error
