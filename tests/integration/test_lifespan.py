from unittest.mock import patch
from fastapi.testclient import TestClient
from main import app


def test_lifespan():
    with patch("app.core.lifespan.get_settings") as mock_settings:
        with patch(
            "app.core.lifespan.LangChainAdapter",
            autospec=True
        ) as mock_adapter:

            provider = mock_adapter.return_value

            with TestClient(app) as client:

                assert client.get("/health").status_code == 200
                assert client.get("/health").status_code == 200

                mock_adapter.assert_called_once_with(
                    mock_settings.return_value
                )

                assert app.state.llm_provider is provider

                provider.close.assert_not_called()

            provider.close.assert_awaited_once_with()
