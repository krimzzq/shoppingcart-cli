"""Пакет для последовательной обработки товаров в корзине."""

from .analyzers import ShoppingCart
from .pipeline import CheckoutPipeline

__version__ = "1.0.0"
__all__ = ["CheckoutPipeline", "ShoppingCart", "__version__"]
