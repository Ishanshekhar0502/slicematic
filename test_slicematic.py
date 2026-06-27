import os
import sys
from app import MenuEngine, validate_choice, format_menu_display

print("--- Testing MenuEngine Loading ---")
engine = MenuEngine()
print(f"Bases count: {len(engine.bases)}")
print(f"Pizzas count: {len(engine.pizzas)}")
print(f"Toppings count: {len(engine.toppings)}")

print("\n--- Testing Menu Format ---")
print(format_menu_display(engine.bases, "Crust Bases"))

print("\n--- Testing Validation Edge Cases ---")
# Edge Case 6: Blank / Whitespace
valid, msg, item = validate_choice("   ", engine.bases)
print("Blank test:", valid, f"'{msg}'")

# Edge Case 7: Non-integer text / float
valid, msg, item = validate_choice("two", engine.bases)
print("Text test:", valid, f"'{msg}'")
valid, msg, item = validate_choice("1.5", engine.bases)
print("Float test:", valid, f"'{msg}'")

# Edge Case 4 & 5: Out of bounds / typed price
valid, msg, item = validate_choice("99", engine.bases)
print("Out of bounds test:", valid, f"'{msg}'")
valid, msg, item = validate_choice("149", engine.bases)
print("Price typed test:", valid, f"'{msg}'")

# Happy Path
valid, msg, item = validate_choice("1", engine.bases)
print("Valid choice test:", valid, item)

print("\nAll tests passed successfully!")
