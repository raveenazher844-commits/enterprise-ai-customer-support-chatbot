
from app import app


def test_homepage():
    app.config["TESTING"] = True

    with app.test_client() as client:
        response = client.get("/")

        assert response.status_code == 200


def test_empty_message():
    app.config["TESTING"] = True

    with app.test_client() as client:
        response = client.post(
            "/chat",
            json={"message": ""}
        )

        assert response.status_code == 400


def test_clear_chat():
    app.config["TESTING"] = True

    with app.test_client() as client:
        response = client.post("/clear")

        assert response.status_code == 200
