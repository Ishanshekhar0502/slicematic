"""
SliceMatic - Digital Pizza Ordering System (Stage 2 MVP)
Module: Menu Selection Engine & Gradio Interface
"""

import os
import sys
import gradio as gr

class MenuEngine:
    """
    Core architecture wrapper to load, parse, and manage state variables 
    for menu bases, pizzas, and toppings dynamically from semicolon-separated text files.
    """
    def __init__(self, base_file: str = "Types_of_Base.txt", 
                 pizza_file: str = "Types_of_Pizza.txt", 
                 topping_file: str = "Types_of_Toppings.txt"):
        self.base_file = base_file
        self.pizza_file = pizza_file
        self.topping_file = topping_file
        
        # Parse runtime menu assets dynamically
        self.bases = self._parse_file(self.base_file)
        self.pizzas = self._parse_file(self.pizza_file)
        self.toppings = self._parse_file(self.topping_file)

    def _parse_file(self, filepath: str) -> dict:
        """
        Defensively parses menu files with format ID;Name;Price.
        
        Handles missing files and empty menus cleanly via system termination (NFR 3.5).
        Skips malformed rows or invalid non-numeric prices with console warnings (Edge Case 8).
        Keys items sequentially starting from integer 1.
        """
        if not os.path.exists(filepath):
            print(f"\n[CRITICAL SYSTEM FAILURE - NFR 3.5] Menu file missing completely: '{filepath}'")
            print("Terminating SliceMatic application cleanly to prevent corrupted execution state.\n")
            os._exit(1)

        items = {}
        sequential_id = 1

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            for line_num, line in enumerate(lines, start=1):
                line_clean = line.strip()
                # Skip blank lines or comment lines
                if not line_clean or line_clean.startswith('#'):
                    continue

                parts = line_clean.split(';')
                # Edge Case 8: Check for exact 3 fields (ID;Name;Price)
                if len(parts) != 3:
                    print(f"[WARNING - Edge Case 8] Skipping malformed row in '{filepath}' at line {line_num}: expected 3 fields, got {len(parts)} -> '{line_clean}'")
                    continue

                raw_id, name, raw_price = parts[0].strip(), parts[1].strip(), parts[2].strip()

                # Edge Case 8: Check for valid numeric price
                try:
                    price = float(raw_price)
                except ValueError:
                    print(f"[WARNING - Edge Case 8] Skipping malformed price in '{filepath}' at line {line_num}: non-numeric price '{raw_price}' -> '{line_clean}'")
                    continue

                # Store sequentially indexed menu choice
                items[sequential_id] = {
                    "db_id": raw_id,
                    "name": name,
                    "price": price
                }
                sequential_id += 1

        except Exception as e:
            print(f"\n[CRITICAL SYSTEM FAILURE] Unexpected error reading '{filepath}': {str(e)}")
            os._exit(1)

        # NFR 3.5: Fail gracefully if file contains zero valid entries
        if not items:
            print(f"\n[CRITICAL SYSTEM FAILURE - NFR 3.5] Menu file '{filepath}' parsed completely but contains zero valid entries.")
            print("Terminating SliceMatic application cleanly.\n")
            os._exit(1)

        return items


def format_menu_display(item_dict: dict, title: str) -> str:
    """
    FR-3 Menu Display Formatting with exact responsive typography rules:
    - Section Title: Inter Medium 24px (uppercase with slight letter spacing)
    - Menu Items: Inter Medium 22px
    - Prices: Playfair Display SemiBold 26px in antique gold (#C8A96A)
    """
    md = [f"<div style='font-family: \"Inter\", sans-serif; font-size: clamp(18px, 4vw, 24px); font-weight: 500; text-transform: uppercase; letter-spacing: 0.08em; color: #1F3A2E; margin-bottom: 16px; display: flex; align-items: center; gap: 8px;'>🍕 {title}</div>"]
    for idx, item in item_dict.items():
        md.append(
            f"<div style='background: #FFFFFF; border: 1.5px solid #E5E0D8; border-left: 5px solid #C8A96A; padding: 14px 18px; border-radius: 12px; margin-bottom: 12px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.02);'>"
            f"<span style='display: flex; align-items: center; gap: 12px; flex: 1; min-width: 200px;'><strong style='background: #1F3A2E; color: #FFFFFF; width: 30px; height: 30px; min-width: 30px; display: inline-flex; align-items: center; justify-content: center; border-radius: 50%; font-family: \"Inter\", sans-serif; font-size: 15px; font-weight: 700;'>{idx}</strong> <span style='font-family: \"Inter\", sans-serif; font-size: clamp(18px, 3.8vw, 22px); font-weight: 500; color: #2B2B2B; word-break: break-word;'>{item['name']}</span></span>"
            f"<span style='font-family: \"Playfair Display\", serif; font-size: clamp(20px, 4.5vw, 26px); font-weight: 600; color: #C8A96A; background: #F5F2EB; border: 1.5px solid #C8A96A; padding: 4px 16px; border-radius: 20px; white-space: nowrap;'>₹{item['price']:.2f}</span>"
            f"</div>"
        )
    return "".join(md)


def validate_choice(user_input: str, item_dict: dict) -> tuple[bool, str, dict | None]:
    """
    NFR 3.1 & 3.3 Input Validation Rules:
    Validates user selections against edge cases 4, 5, 6, and 7.
    Returns (is_valid, error_or_success_message, selected_item_dict)
    """
    if user_input is None or str(user_input).strip() == "":
        # Edge Case 6: Blank or whitespace input
        return False, "⚠️ Choice cannot be blank! Please enter a menu option number.", None

    clean_str = str(user_input).strip()

    try:
        choice_num = int(clean_str)
    except ValueError:
        # Edge Case 7: Non-integer text or decimal numbers
        return False, "⚠️ Invalid format! Please enter a valid whole number integer choice (e.g., 1, 2, 3).", None

    max_choice = len(item_dict)
    if choice_num not in item_dict:
        # Edge Case 4 & 5: Out of range or user typed actual price instead of menu index
        return False, f"⚠️ Out of bounds choice! Please choose a number between 1 and {max_choice}.", None

    return True, "", item_dict[choice_num]


# Initialize Menu Engine at module startup
menu_engine = MenuEngine()

# Theme Configuration Block (gr.themes) - Custom Forest Green & Gold Palette
pizza_theme = gr.themes.Default(radius_size=gr.themes.sizes.radius_lg).set(
    # 1. High Contrast Dark Charcoal Fonts (#2B2B2B)
    body_text_color="#2B2B2B",
    body_text_color_dark="#2B2B2B",
    block_label_text_color="#2B2B2B",
    block_label_text_color_dark="#2B2B2B",
    block_title_text_color="#2B2B2B",
    block_title_text_color_dark="#2B2B2B",
    
    # 2. Structural Layout Elements (#F8F5F0 Background)
    background_fill_primary="#F8F5F0",
    background_fill_primary_dark="#F8F5F0",
    block_background_fill="#FFFFFF",
    block_background_fill_dark="#FFFFFF",
    block_border_color="#E5E0D8",
    block_border_color_dark="#E5E0D8",
    block_border_width="2px",
    block_radius="16px",
    input_radius="12px",
    button_large_radius="16px",
    button_medium_radius="16px",
    button_small_radius="16px",
    
    # Input Fields (Focus Accent #C8A96A)
    input_background_fill="#FFFFFF",
    input_background_fill_dark="#FFFFFF",
    input_border_color="#E5E0D8",
    input_border_color_dark="#E5E0D8",
    input_border_color_focus="#C8A96A",
    input_border_color_focus_dark="#C8A96A",
    
    # 3. Primary Button Highlights (#234E3C)
    button_primary_background_fill="#234E3C",
    button_primary_background_fill_dark="#234E3C",
    button_primary_background_fill_hover="#1F3A2E",
    button_primary_background_fill_hover_dark="#1F3A2E",
    button_primary_text_color="#FFFFFF",
    button_primary_text_color_dark="#FFFFFF"
)

# Custom CSS enforcing fluid responsive design across mobile, tablet, and desktop
CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@600;700;900&display=swap');

body, gradio-app { background-color: #F8F5F0 !important; font-family: 'Inter', sans-serif !important; margin: 0; padding: 0; }
.container { width: 100% !important; max-width: 850px !important; margin: 0 auto !important; padding: 16px !important; box-sizing: border-box !important; }
.card-panel { width: 100% !important; box-sizing: border-box !important; background: #FFFFFF !important; border: 2px solid #E5E0D8 !important; border-radius: 20px !important; padding: clamp(16px, 4vw, 28px) !important; margin-bottom: 20px !important; box-shadow: 0 10px 25px -5px rgba(31,58,46,0.05) !important; }

/* Section Title: Inter Medium 24px (fluid clamp uppercase with slight letter spacing) */
.card-panel h2 { font-family: 'Inter', sans-serif !important; font-size: clamp(18px, 4vw, 24px) !important; font-weight: 500 !important; text-transform: uppercase !important; letter-spacing: 0.08em !important; color: #1F3A2E !important; margin-bottom: 16px !important; border-bottom: 2px solid #F8F5F0 !important; padding-bottom: 10px !important; }

/* Input Label: Inter Regular 18px */
.card-panel label, .card-panel label span, .card-panel span[data-testid="block-label"] { font-family: 'Inter', sans-serif !important; font-size: clamp(15px, 3.5vw, 18px) !important; font-weight: 400 !important; color: #2B2B2B !important; }

.card-panel input, .card-panel textarea { width: 100% !important; box-sizing: border-box !important; background-color: #FFFFFF !important; color: #2B2B2B !important; border: 2px solid #E5E0D8 !important; border-radius: 12px !important; font-size: 1.1rem !important; padding: 12px !important; font-family: 'Inter', sans-serif !important; }
.card-panel input:focus { border-color: #C8A96A !important; box-shadow: 0 0 0 3px rgba(200,169,106,0.2) !important; }

button.primary { background: #234E3C !important; color: #FFFFFF !important; font-family: 'Inter', sans-serif !important; font-size: clamp(0.95rem, 3vw, 1.1rem) !important; font-weight: 700 !important; border: none !important; border-radius: 14px !important; padding: 14px 22px !important; box-shadow: 0 4px 12px rgba(35,78,60,0.25) !important; cursor: pointer !important; transition: transform 0.1s ease, background 0.2s ease !important; }
button.primary:hover { background: #1F3A2E !important; transform: translateY(-2px) !important; box-shadow: 0 6px 16px rgba(31,58,46,0.35) !important; }
button.secondary { background: #F5F2EB !important; color: #1F3A2E !important; border: 1.5px solid #C8A96A !important; font-family: 'Inter', sans-serif !important; font-size: clamp(0.9rem, 2.8vw, 1rem) !important; font-weight: 600 !important; border-radius: 14px !important; padding: 12px 20px !important; cursor: pointer !important; transition: background 0.2s ease !important; }
button.secondary:hover { background: #E5E0D8 !important; }

/* Responsive Media Queries for Mobile Screens */
@media (max-width: 640px) {
    .container { padding: 10px !important; }
    .gr-row, div[data-testid="row"] { flex-direction: column !important; gap: 10px !important; }
    button.primary, button.secondary { width: 100% !important; justify-content: center !important; text-align: center !important; }
}
"""

def build_gradio_ui():
    """
    Constructs the step-driven sequential workflow using gr.Blocks with Back option navigation and responsive layout.
    """
    with gr.Blocks() as app:
        # Header Banner using Forest Green (#1F3A2E) with Gold Accent Line (#C8A96A) & Fluid Playfair Display Heading
        gr.HTML(
            """
            <div style="background: #1F3A2E; border-bottom: 4px solid #C8A96A; padding: clamp(18px, 4vw, 28px) 16px; border-radius: 20px; color: white; text-align: center; margin-bottom: 20px; box-shadow: 0 10px 20px rgba(31,58,46,0.15);">
                <h1 style="margin:0; font-family: 'Playfair Display', serif !important; font-size: clamp(26px, 6vw, 42px) !important; font-weight: 700; letter-spacing: -0.5px; color: #FFFFFF !important;">🍕 SliceMatic Pizzeria</h1>
                <p style="margin: 6px 0 0 0; font-family: 'Inter', sans-serif; font-size: clamp(0.95rem, 3vw, 1.15rem); opacity: 0.95; font-weight: 500; color: #C8A96A !important;">Artisanal Craft Pizza — Online Ordering System</p>
            </div>
            """
        )
        
        # Persistent session state for the user's order
        order_state = gr.State(value={"base": None, "pizza": None, "topping": None})

        # --- STEP 1: BASE SELECTION CONTAINER ---
        with gr.Column(visible=True, elem_classes=["card-panel"]) as base_container:
            gr.Markdown("## Step 1: Choose Your Crust Base")
            gr.HTML(format_menu_display(menu_engine.bases, "Available Crust Bases"))
            
            base_input = gr.Textbox(label="Enter Option Number", placeholder="e.g., 1", max_lines=1)
            base_confirm_btn = gr.Button("Confirm Base Choice ➔", variant="primary")
            base_error_output = gr.HTML(visible=True)

        # --- STEP 2: PIZZA SELECTION CONTAINER ---
        with gr.Column(visible=False, elem_classes=["card-panel"]) as pizza_container:
            gr.Markdown("## Step 2: Select Your Pizza Flavor")
            gr.HTML(format_menu_display(menu_engine.pizzas, "Available Pizza Flavors"))
            
            pizza_input = gr.Textbox(label="Enter Option Number", placeholder="e.g., 1", max_lines=1)
            with gr.Row():
                pizza_back_btn = gr.Button("⬅️ Back to Base Choice", variant="secondary")
                pizza_confirm_btn = gr.Button("Confirm Pizza Choice ➔", variant="primary")
            pizza_error_output = gr.HTML(visible=True)

        # --- STEP 3: TOPPINGS SELECTION CONTAINER ---
        with gr.Column(visible=False, elem_classes=["card-panel"]) as topping_container:
            gr.Markdown("## Step 3: Add Gourmet Topping")
            gr.HTML(format_menu_display(menu_engine.toppings, "Available Toppings"))
            
            topping_input = gr.Textbox(label="Enter Option Number", placeholder="e.g., 1", max_lines=1)
            with gr.Row():
                topping_back_btn = gr.Button("⬅️ Back to Pizza Choice", variant="secondary")
                topping_confirm_btn = gr.Button("Confirm Topping & Complete Order 🎉", variant="primary")
            topping_error_output = gr.HTML(visible=True)

        # --- STEP 4: ORDER SUMMARY CONTAINER ---
        with gr.Column(visible=False, elem_classes=["card-panel"]) as summary_container:
            gr.Markdown("## 📋 Order Receipt & Confirmation")
            summary_display = gr.Markdown()
            with gr.Row():
                summary_back_btn = gr.Button("⬅️ Edit Toppings Choice", variant="secondary")
                reset_btn = gr.Button("🔄 Place Another Order", variant="primary")

        # --- STATE ROUTING & EVENT HANDLERS ---
        
        def handle_base_selection(user_input, current_state):
            is_valid, err_msg, selected_item = validate_choice(user_input, menu_engine.bases)
            if not is_valid:
                html_err = f"<div style='color: #B91C1C; font-weight: bold; background: #FEF2F2; border: 1px solid #FCA5A5; padding: 10px 14px; border-radius: 10px; margin-top: 10px;'>{err_msg}</div>"
                return (
                    gr.update(visible=True),  # base_container
                    gr.update(visible=False), # pizza_container
                    html_err,                 # base_error_output
                    current_state
                )
            
            new_state = dict(current_state)
            new_state["base"] = selected_item
            return (
                gr.update(visible=False), # base_container
                gr.update(visible=True),  # pizza_container
                "",                       # clear error
                new_state
            )

        def handle_pizza_selection(user_input, current_state):
            is_valid, err_msg, selected_item = validate_choice(user_input, menu_engine.pizzas)
            if not is_valid:
                html_err = f"<div style='color: #B91C1C; font-weight: bold; background: #FEF2F2; border: 1px solid #FCA5A5; padding: 10px 14px; border-radius: 10px; margin-top: 10px;'>{err_msg}</div>"
                return (
                    gr.update(visible=True),  # pizza_container
                    gr.update(visible=False), # topping_container
                    html_err,                 # pizza_error_output
                    current_state
                )
            
            new_state = dict(current_state)
            new_state["pizza"] = selected_item
            return (
                gr.update(visible=False), # pizza_container
                gr.update(visible=True),  # topping_container
                "",                       # clear error
                new_state
            )

        def handle_topping_selection(user_input, current_state):
            is_valid, err_msg, selected_item = validate_choice(user_input, menu_engine.toppings)
            if not is_valid:
                html_err = f"<div style='color: #B91C1C; font-weight: bold; background: #FEF2F2; border: 1px solid #FCA5A5; padding: 10px 14px; border-radius: 10px; margin-top: 10px;'>{err_msg}</div>"
                return (
                    gr.update(visible=True),  # topping_container
                    gr.update(visible=False), # summary_container
                    html_err,                 # topping_error_output
                    "",                       # summary_display
                    current_state
                )
            
            new_state = dict(current_state)
            new_state["topping"] = selected_item
            
            base_info = new_state["base"]
            pizza_info = new_state["pizza"]
            topping_info = new_state["topping"]
            total_price = base_info["price"] + pizza_info["price"] + topping_info["price"]

            receipt_md = f"""
### Thank you for choosing SliceMatic!

| Item Category | Selected Item | Price |
| :--- | :--- | :--- |
| **Crust Base** | {base_info['name']} | ₹{base_info['price']:.2f} |
| **Pizza Flavor** | {pizza_info['name']} | ₹{pizza_info['price']:.2f} |
| **Extra Topping** | {topping_info['name']} | ₹{topping_info['price']:.2f} |
| **TOTAL AMOUNT** | | **₹{total_price:.2f}** |

*Your artisanal order has been sent to the kitchen!* 🍕
"""
            return (
                gr.update(visible=False), # topping_container
                gr.update(visible=True),  # summary_container
                "",                       # clear error
                receipt_md,               # summary_display
                new_state
            )

        # --- GO BACK NAVIGATION ROUTING ---
        def go_back_to_base():
            return (
                gr.update(visible=True),  # base_container
                gr.update(visible=False), # pizza_container
                ""                        # clear error
            )

        def go_back_to_pizza():
            return (
                gr.update(visible=True),  # pizza_container
                gr.update(visible=False), # topping_container
                ""                        # clear error
            )

        def go_back_to_topping():
            return (
                gr.update(visible=True),  # topping_container
                gr.update(visible=False)  # summary_container
            )

        def reset_order_flow():
            return (
                gr.update(visible=True),   # base_container
                gr.update(visible=False),  # pizza_container
                gr.update(visible=False),  # topping_container
                gr.update(visible=False),  # summary_container
                "",                        # clear base input
                "",                        # clear pizza input
                "",                        # clear topping input
                "",                        # clear base error
                "",                        # clear pizza error
                "",                        # clear topping error
                {"base": None, "pizza": None, "topping": None} # reset state
            )

        # Bind Event Handlers
        base_confirm_btn.click(
            fn=handle_base_selection,
            inputs=[base_input, order_state],
            outputs=[base_container, pizza_container, base_error_output, order_state]
        )
        base_input.submit(
            fn=handle_base_selection,
            inputs=[base_input, order_state],
            outputs=[base_container, pizza_container, base_error_output, order_state]
        )

        pizza_confirm_btn.click(
            fn=handle_pizza_selection,
            inputs=[pizza_input, order_state],
            outputs=[pizza_container, topping_container, pizza_error_output, order_state]
        )
        pizza_input.submit(
            fn=handle_pizza_selection,
            inputs=[pizza_input, order_state],
            outputs=[pizza_container, topping_container, pizza_error_output, order_state]
        )
        pizza_back_btn.click(
            fn=go_back_to_base,
            inputs=[],
            outputs=[base_container, pizza_container, pizza_error_output]
        )

        topping_confirm_btn.click(
            fn=handle_topping_selection,
            inputs=[topping_input, order_state],
            outputs=[topping_container, summary_container, topping_error_output, summary_display, order_state]
        )
        topping_input.submit(
            fn=handle_topping_selection,
            inputs=[topping_input, order_state],
            outputs=[topping_container, summary_container, topping_error_output, summary_display, order_state]
        )
        topping_back_btn.click(
            fn=go_back_to_pizza,
            inputs=[],
            outputs=[pizza_container, topping_container, topping_error_output]
        )

        summary_back_btn.click(
            fn=go_back_to_topping,
            inputs=[],
            outputs=[topping_container, summary_container]
        )
        reset_btn.click(
            fn=reset_order_flow,
            inputs=[],
            outputs=[
                base_container, pizza_container, topping_container, summary_container,
                base_input, pizza_input, topping_input,
                base_error_output, pizza_error_output, topping_error_output,
                order_state
            ]
        )

    return app


if __name__ == "__main__":
    app = build_gradio_ui()
    # Launch with share=True to generate a secure public URL (Gradio 6.0 compatible)
    app.launch(server_name="127.0.0.1", share=True, css=CUSTOM_CSS, theme=pizza_theme)
