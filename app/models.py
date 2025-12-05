import reflex as rx
from typing import Optional
from pydantic import BaseModel


class Category(BaseModel):
    """Category model for transactions."""

    id: int = 0
    name: str
    color: str
    type: str


class Transaction(BaseModel):
    """Transaction model."""

    id: int = 0
    date: str
    amount: float
    description: str
    category_id: int
    type: str


class CreditCard(BaseModel):
    """Credit Card model."""

    id: int = 0
    name: str
    last_4_digits: str
    brand: str
    limit: float
    color: str
    due_day: int
    closing_day: int


class CreditCardTransaction(BaseModel):
    """Credit Card Transaction model."""

    id: int = 0
    card_id: int
    date: str
    amount: float
    description: str
    category_id: int
    installments: int = 1
    current_installment: int = 1
    series_id: Optional[str] = None


class Vehicle(BaseModel):
    """Vehicle model."""

    id: int = 0
    name: str
    brand: str
    model: str
    year: int
    license_plate: str
    purchase_date: str
    purchase_price: float
    color: str
    vehicle_type: str
    current_odometer: float


class VehicleExpense(BaseModel):
    """Vehicle Expense model."""

    id: int = 0
    vehicle_id: int
    date: str
    expense_type: str
    amount: float
    description: str
    odometer_reading: float
    category_id: int = 0
    liters: float = 0.0