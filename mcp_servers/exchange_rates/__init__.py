from httpx import AsyncClient
from pydantic import BaseModel, Field


BASE_URL = "https://api.frankfurter.dev/v1"


class ExchangeRateRequest(BaseModel):
    source: str = Field(
        description="A 3 letter source currency code", pattern=r"^[A-Z]{3}$"
    )
    target: str = Field(
        description="A 3 letter target currency code", pattern=r"^[A-Z]{3}$"
    )
    date: str = Field(
        description="Date (YYYY-MM-DD) for which the exchange rate is needed",
        pattern="^[0-9]{4}-[0-9]{2}-[0-9]{2}$",
    )


class ExchangeRateResponse(BaseModel):
    rate: float = Field(description="The exchange rate")


async def get_exchange_rate(
    request: ExchangeRateRequest,
) -> ExchangeRateResponse:
    """
    A tool to get the exchange rates on a given date
    """
    async with AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/{request.date}",
            params={"base": request.source, "symbols": request.target},
        )
        response.raise_for_status()
        response = response.json()
        return ExchangeRateResponse(rate=response.get("rates").get(request.target))
