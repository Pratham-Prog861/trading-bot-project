class ValidationError(ValueError):
    """Exception raised for validation errors in order inputs."""
    pass

def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None
) -> tuple[str, str, str, float, float | None]:
    """
    Validates order inputs and returns normalized values.

    Raises:
        ValidationError: If any of the validation checks fail.
    """
    if not symbol or not symbol.strip():
        raise ValidationError("Symbol cannot be empty.")
    
    normalized_symbol = symbol.strip().upper()
    
    normalized_side = side.strip().upper()
    if normalized_side not in ("BUY", "SELL"):
        raise ValidationError(f"Side must be BUY or SELL. Received: '{side}'")
        
    normalized_type = order_type.strip().upper()
    if normalized_type not in ("MARKET", "LIMIT"):
        raise ValidationError(f"Type must be MARKET or LIMIT. Received: '{order_type}'")
        
    if quantity <= 0:
        raise ValidationError(f"Quantity must be greater than 0. Received: {quantity}")
        
    if normalized_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is mandatory for LIMIT orders.")
        if price <= 0:
            raise ValidationError(f"Price must be greater than 0. Received: {price}")
    else:
        # If it's a MARKET order and price was provided, we validate it if it exists or raise an error
        if price is not None and price <= 0:
            raise ValidationError(f"Price must be greater than 0. Received: {price}")

    return normalized_symbol, normalized_side, normalized_type, quantity, price
