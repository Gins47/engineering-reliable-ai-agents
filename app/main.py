"""FastAPI application for the refund eligibility demo."""

from fastapi import FastAPI

app = FastAPI(title="Engineering Reliable AI Agents")


@app.get("/health")
def health() -> dict[str, str]:
    """Report that the local application is running."""
    return {"status": "ok"}
