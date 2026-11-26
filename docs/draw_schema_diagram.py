import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os

def draw_schema():
    # Setup Figure dimensions for 10 tables
    fig_w, fig_h = 16.5, 22
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=300)
    ax.set_xlim(0, 1650)
    ax.set_ylim(0, 2200)
    ax.axis('off')
    
    # Background
    fig.patch.set_facecolor('white')
    ax.set_facecolor('white')

    # Title
    ax.text(825, 2140, "Relational Schema Diagram (Relational Model Mapping)", 
            fontsize=20, fontweight='bold', ha='center', va='center', fontfamily='sans-serif')
    ax.text(825, 2105, "Arrow: Foreign Key  ⟶  Referenced Primary Key (Underlined)", 
            fontsize=13, fontstyle='italic', color='#444444', ha='center', va='center', fontfamily='sans-serif')

    # The 10 Normalized Tables:
    tables = [
        ("TRAIN", ["train_number", "train_name", "train_type", "capacity", "status", "created_at"], ["train_number"]),
        ("STATION", ["station_code", "station_name", "city", "state"], ["station_code"]),
        ("ROUTE", ["route_id", "route_name", "total_distance"], ["route_id"]),
        ("TRAIN_ROUTE", ["train_number", "route_id"], ["train_number", "route_id"]),
        ("ROUTE_STATION", ["route_id", "station_code", "sequence_number", "distance_from_origin"], ["route_id", "station_code"]),
        ("PLATFORM", ["platform_id", "platform_number", "platform_type", "station_code"], ["platform_id"]),
        ("SCHEDULE", ["schedule_id", "train_number", "station_code", "platform_id", "schedule_date", "arrival_time", "departure_time"], ["schedule_id"]),
        ("PASSENGER", ["passenger_id", "first_name", "last_name", "phone", "email"], ["passenger_id"]),
        ("TICKET", ["ticket_id", "passenger_id", "train_number", "booking_date", "journey_date", "fare", "ticket_status"], ["ticket_id"]),
        ("DELAY", ["delay_id", "train_number", "station_code", "delay_minutes", "reason", "recorded_time"], ["delay_id"]),
    ]

    # Y-positions for each table
    y_coords = {
        "TRAIN": 1960,
        "STATION": 1760,
        "ROUTE": 1560,
        "TRAIN_ROUTE": 1370,
        "ROUTE_STATION": 1180,
        "PLATFORM": 990,
        "SCHEDULE": 800,
        "PASSENGER": 610,
        "TICKET": 420,
        "DELAY": 230
    }

    cell_h = 38
    start_x = 280  # Left margin (leaves 0-270 for clean arrow gutters)

    # Store cell coordinates for FK arrow routing: (table_name, attr_name) -> dict
    cells = {}

    for tname, attrs, pks in tables:
        ty = y_coords[tname]
        
        # Table Name Label
        ax.text(start_x, ty + 24, tname, fontsize=13, fontweight='bold', 
                ha='left', va='bottom', fontfamily='sans-serif', color='#111111')
        
        # Draw Attribute Cells
        curr_x = start_x
        for attr in attrs:
            cw = max(115, len(attr) * 11.5 + 20)
            
            # Draw Cell Box
            rect = patches.Rectangle((curr_x, ty - cell_h), cw, cell_h, 
                                     linewidth=1.2, edgecolor='#222222', facecolor='#fbfbfb', zorder=2)
            ax.add_patch(rect)
            
            # Text inside
            is_pk = attr in pks
            txt_weight = 'bold' if is_pk else 'normal'
            ax.text(curr_x + cw/2, ty - cell_h/2, attr, fontsize=10, 
                    fontweight=txt_weight, ha='center', va='center', 
                    fontfamily='sans-serif', color='#111111', zorder=3)
            
            # Underline for Primary Key
            if is_pk:
                txt_w_approx = len(attr) * 7.2
                line_y = ty - cell_h/2 - 7.5
                ax.plot([curr_x + cw/2 - txt_w_approx/2, curr_x + cw/2 + txt_w_approx/2], 
                        [line_y, line_y], color='#111111', linewidth=1.4, zorder=4)

            # Record cell geometry
            cells[(tname, attr)] = {
                'x': curr_x, 'y': ty - cell_h, 'w': cw, 'h': cell_h,
                'cx': curr_x + cw/2,
                'top_y': ty,
                'bot_y': ty - cell_h
            }
            
            curr_x += cw

    # -------------------------------------------------------------
    # ROUTE ARROWS (Orthogonal right-angled connectors)
    # FK -> PK
    # -------------------------------------------------------------
    def draw_orthogonal_arrow(from_tbl, from_attr, to_tbl, to_attr, 
                              gutter_x, exit_dy=-12, enter_dy=0, color='#1e3a8a'):
        c_from = cells[(from_tbl, from_attr)]
        c_to = cells[(to_tbl, to_attr)]
        
        start_x = c_from['cx']
        start_y = c_from['bot_y']
        
        target_x = c_to['cx']
        target_y = c_to['bot_y'] if enter_dy <= 0 else c_to['top_y']
        
        pts_x = [start_x, start_x, gutter_x, gutter_x, target_x, target_x]
        turn_y1 = start_y + exit_dy
        turn_y2 = target_y + (enter_dy if enter_dy != 0 else -14)
        
        pts_y = [start_y, turn_y1, turn_y1, turn_y2, turn_y2, target_y]
        
        # Draw connecting line segments
        ax.plot(pts_x[:-1], pts_y[:-1], color=color, linewidth=1.5, zorder=5)
        
        # Draw Arrowhead pointing into target_y
        ax.annotate('', xy=(target_x, target_y), xytext=(target_x, pts_y[-2]),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.5, mutation_scale=12),
                    zorder=6)

    # 1. DELAY -> TRAIN (train_number) [gutter 40]
    draw_orthogonal_arrow("DELAY", "train_number", "TRAIN", "train_number", 
                          gutter_x=40, exit_dy=-12, enter_dy=-16, color='#0284c7')

    # 2. TICKET -> TRAIN (train_number) [gutter 60]
    draw_orthogonal_arrow("TICKET", "train_number", "TRAIN", "train_number", 
                          gutter_x=60, exit_dy=-16, enter_dy=-14, color='#0ea5e9')

    # 3. SCHEDULE -> TRAIN (train_number) [gutter 80]
    draw_orthogonal_arrow("SCHEDULE", "train_number", "TRAIN", "train_number", 
                          gutter_x=80, exit_dy=-12, enter_dy=-8, color='#0369a1')

    # 4. TRAIN_ROUTE -> TRAIN (train_number) [gutter 100]
    draw_orthogonal_arrow("TRAIN_ROUTE", "train_number", "TRAIN", "train_number", 
                          gutter_x=100, exit_dy=-10, enter_dy=-12, color='#2563eb')

    # 5. DELAY -> STATION (station_code) [gutter 120]
    draw_orthogonal_arrow("DELAY", "station_code", "STATION", "station_code", 
                          gutter_x=120, exit_dy=-14, enter_dy=-16, color='#10b981')

    # 6. SCHEDULE -> STATION (station_code) [gutter 140]
    draw_orthogonal_arrow("SCHEDULE", "station_code", "STATION", "station_code", 
                          gutter_x=140, exit_dy=-14, enter_dy=-14, color='#047857')

    # 7. ROUTE_STATION -> STATION (station_code) [gutter 160]
    draw_orthogonal_arrow("ROUTE_STATION", "station_code", "STATION", "station_code", 
                          gutter_x=160, exit_dy=-14, enter_dy=-12, color='#0d9488')

    # 8. PLATFORM -> STATION (station_code) [gutter 180]
    draw_orthogonal_arrow("PLATFORM", "station_code", "STATION", "station_code", 
                          gutter_x=180, exit_dy=-10, enter_dy=-8, color='#0f766e')

    # 9. ROUTE_STATION -> ROUTE (route_id) [gutter 200]
    draw_orthogonal_arrow("ROUTE_STATION", "route_id", "ROUTE", "route_id", 
                          gutter_x=200, exit_dy=-10, enter_dy=-10, color='#1d4ed8')

    # 10. TRAIN_ROUTE -> ROUTE (route_id) [gutter 220]
    draw_orthogonal_arrow("TRAIN_ROUTE", "route_id", "ROUTE", "route_id", 
                          gutter_x=220, exit_dy=-12, enter_dy=-12, color='#4338ca')

    # 11. SCHEDULE -> PLATFORM (platform_id) [gutter 240]
    draw_orthogonal_arrow("SCHEDULE", "platform_id", "PLATFORM", "platform_id", 
                          gutter_x=240, exit_dy=-10, enter_dy=-12, color='#6366f1')

    # 12. TICKET -> PASSENGER (passenger_id) [gutter 210]
    draw_orthogonal_arrow("TICKET", "passenger_id", "PASSENGER", "passenger_id", 
                          gutter_x=210, exit_dy=-12, enter_dy=-12, color='#7c3aed')

    # Footer note
    ax.text(start_x, 100, 
            "Note: Underlined attributes form the Primary Key (single or composite) of each relation.\n"
            "Directed arrows point from Foreign Key attributes to the referenced Primary Key attributes (Elmasri & Navathe notation).",
            fontsize=11, fontstyle='italic', color='#555555', ha='left', va='top', fontfamily='sans-serif')

    # Output paths
    out_png = r"C:\Railway\railway-scheduling-system\docs\relational_schema_diagram.png"
    out_svg = r"C:\Railway\railway-scheduling-system\docs\relational_schema_diagram.svg"
    
    plt.tight_layout()
    with open(out_png, 'wb') as f:
        plt.savefig(f, format='png', dpi=300, bbox_inches='tight')
    with open(out_svg, 'w', encoding='utf-8') as f:
        plt.savefig(f, format='svg', bbox_inches='tight')
    plt.close()
    print(f"10-Table Diagram successfully generated at:\n{out_png}\n{out_svg}")

if __name__ == '__main__':
    draw_schema()
