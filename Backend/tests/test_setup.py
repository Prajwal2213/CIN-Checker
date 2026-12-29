from fastapi import FastAPI

from app.main import app


def test_application_metadata():
    assert isinstance(app, FastAPI)
    assert app.title == "CIN & LLPIN Checker"
    assert app.version == "1.0.0"
