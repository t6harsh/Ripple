"""Pydantic models for the Ripple domain."""

from typing import Optional, List
from pydantic import BaseModel


class CompanyNode(BaseModel):
    """A company in the NIFTY Auto Index."""
    name: str
    sector: str = "Auto"
    ticker: Optional[str] = None
    hedging_policy: Optional[str] = None
    inventory_months: Optional[float] = None


class CommodityNode(BaseModel):
    """A raw material / commodity."""
    name: str
    category: Optional[str] = None  # e.g. "mineral", "metal", "chemical"


class SupplierNode(BaseModel):
    """A named supplier entity."""
    name: str
    country: Optional[str] = None


class DependencyEdge(BaseModel):
    """Relationship between a Company and a Commodity."""
    company: str
    commodity: str
    dependency_pct: Optional[float] = None  # percentage of total raw-material cost
    source_page: Optional[int] = None       # citation page number
    source_document: Optional[str] = None   # e.g. "Tata Motors FY24 Annual Report"


class HeadlineRequest(BaseModel):
    """Incoming request from the journalist UI."""
    headline: str


class ImpactEntry(BaseModel):
    """One row in the ET Impact Card."""
    company: str
    category: str  # "Downside Risk" | "Upside Potential" | "Neutral"
    reason: str
    confidence: Optional[float] = None
    citation: Optional[str] = None


class ImpactCardResponse(BaseModel):
    """The full ET Impact Card returned to the frontend."""
    headline: str
    commodity: str
    entries: List[ImpactEntry]
