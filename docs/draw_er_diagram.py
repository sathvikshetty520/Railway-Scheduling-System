import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import os

def draw_er():
    # Setup canvas dimensions with generous margins
    fig_w, fig_h = 20, 14
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=300)
    ax.set_xlim(0, 1950)
    ax.set_ylim(-30, 1320)
    ax.axis('off')

    fig.patch.set_facecolor('white')
    ax.set_facecolor('white')

    # Color Palette matching the project's original ER diagram
    c_entity_bg = '#dbeafe'      # Soft Blue
    c_entity_border = '#1e40af'  # Deep Blue
    c_rel_bg = '#ffedd5'         # Soft Orange
    c_rel_border = '#ea580c'     # Vivid Orange
    c_attr_bg = '#f0fdf4'        # Soft Green
    c_attr_border = '#16a34a'    # Green
    c_line = '#475569'           # Slate Grey
    c_card = '#b91c1c'           # Deep Red for Cardinalities

    # -------------------------------------------------------------
    # Helper Functions
    # -------------------------------------------------------------
    def draw_entity(x, y, w, h, name):
        rect = patches.Rectangle((x - w/2, y - h/2), w, h,
                                 linewidth=2.2, edgecolor=c_entity_border,
                                 facecolor=c_entity_bg, zorder=5)
        ax.add_patch(rect)
        ax.text(x, y, name, fontsize=12, fontweight='bold',
                ha='center', va='center', color='#0f172a', zorder=6)
        return (x, y, w, h)

    def draw_relationship(x, y, w, h, name):
        pts = np.array([
            [x, y + h/2],
            [x + w/2, y],
            [x, y - h/2],
            [x - w/2, y]
        ])
        poly = patches.Polygon(pts, linewidth=2, edgecolor=c_rel_border,
                               facecolor=c_rel_bg, zorder=5)
        ax.add_patch(poly)
        ax.text(x, y, name, fontsize=9.5, fontweight='bold',
                ha='center', va='center', color='#7c2d12', zorder=6)
        return (x, y, w, h)

    def draw_attr(x, y, w, h, name, is_pk=False, is_multi=False):
        ellipse = patches.Ellipse((x, y), w, h, linewidth=1.6,
                                  edgecolor=c_attr_border, facecolor=c_attr_bg, zorder=5)
        ax.add_patch(ellipse)

        # Multivalued attribute: Draw double ellipse!
        if is_multi:
            ellipse2 = patches.Ellipse((x, y), w - 12, h - 9, linewidth=1.5,
                                       edgecolor=c_attr_border, facecolor='none', zorder=6)
            ax.add_patch(ellipse2)

        ax.text(x, y, name, fontsize=9.5, fontweight='bold' if is_pk else 'normal',
                ha='center', va='center', color='#14532d', zorder=7)

        # Primary Key underline
        if is_pk:
            tw = len(name) * 6.5
            ax.plot([x - tw/2, x + tw/2], [y - 6.5, y - 6.5],
                    color='#14532d', linewidth=1.4, zorder=8)

        return (x, y, w, h)

    def draw_conn(p1, p2, is_total=False, card_text=None, card_pos=None):
        x1, y1 = p1
        x2, y2 = p2

        if not is_total:
            ax.plot([x1, x2], [y1, y2], color=c_line, linewidth=1.5, zorder=3)
        else:
            dx = x2 - x1
            dy = y2 - y1
            dist = np.hypot(dx, dy)
            if dist > 0:
                ox = -dy / dist * 2.8
                oy = dx / dist * 2.8
                ax.plot([x1 + ox, x2 + ox], [y1 + oy, y2 + oy], color='#1e293b', linewidth=1.5, zorder=3)
                ax.plot([x1 - ox, x2 - ox], [y1 - oy, y2 - oy], color='#1e293b', linewidth=1.5, zorder=3)

        if card_text and card_pos:
            cx, cy = card_pos
            ax.text(cx, cy, card_text, fontsize=11, fontweight='bold', color=c_card, zorder=8)

    # -------------------------------------------------------------
    # 1. ENTITIES (8 Core Entities)
    # -------------------------------------------------------------
    E = {}
    E['ROUTE']     = draw_entity(300, 1070, 150, 52, "ROUTE")
    E['STATION']   = draw_entity(800, 1070, 160, 52, "STATION")
    E['PLATFORM']  = draw_entity(1340, 1090, 160, 52, "PLATFORM")
    E['TRAIN']     = draw_entity(1150, 700, 150, 52, "TRAIN")
    E['SCHEDULE']  = draw_entity(700, 700, 160, 52, "SCHEDULE")
    E['DELAY']     = draw_entity(1620, 720, 150, 52, "DELAY")
    E['TICKET']    = draw_entity(720, 420, 150, 52, "TICKET")
    E['PASSENGER'] = draw_entity(320, 270, 160, 52, "PASSENGER")

    # -------------------------------------------------------------
    # 2. RELATIONSHIPS (Diamonds)
    # -------------------------------------------------------------
    R = {}
    R['PASSES_THROUGH'] = draw_relationship(550, 1070, 150, 55, "PASSES_\nTHROUGH")
    R['HAS_PLATFORM']   = draw_relationship(1080, 1080, 110, 48, "HAS")
    R['OPERATES']       = draw_relationship(520, 900, 120, 50, "OPERATES")
    R['AT']             = draw_relationship(740, 900, 110, 50, "AT")
    R['HAS_SCHEDULE']   = draw_relationship(925, 700, 110, 50, "HAS")
    R['OCCURS_AT']      = draw_relationship(1210, 940, 140, 50, "OCCURS_AT")
    R['EXPERIENCES']    = draw_relationship(1390, 710, 140, 50, "EXPERIENCES")
    R['FOR']            = draw_relationship(930, 550, 110, 50, "FOR")
    R['BOOKS']          = draw_relationship(520, 340, 110, 50, "BOOKS")

    # -------------------------------------------------------------
    # 3. RELATIONSHIP CONNECTIONS WITH PARTICIPATION & CARDINALITY
    # -------------------------------------------------------------
    # ROUTE - PASSES_THROUGH - STATION (M:N)
    draw_conn((E['ROUTE'][0] + 75, 1070), (R['PASSES_THROUGH'][0] - 75, 1070),
              is_total=True, card_text="M", card_pos=(420, 1085))
    draw_conn((R['PASSES_THROUGH'][0] + 75, 1070), (E['STATION'][0] - 80, 1070),
              is_total=False, card_text="N", card_pos=(680, 1085))

    # Descriptive attributes of M:N relationship PASSES_THROUGH
    draw_conn((R['PASSES_THROUGH'][0] - 25, 1042), (480, 970))
    draw_attr(480, 970, 145, 38, "sequence_number")

    draw_conn((R['PASSES_THROUGH'][0] + 25, 1042), (630, 970))
    draw_attr(630, 970, 150, 38, "distance_from_origin")

    # STATION - HAS - PLATFORM (1:N)
    draw_conn((E['STATION'][0] + 80, 1075), (R['HAS_PLATFORM'][0] - 55, 1080),
              is_total=False, card_text="1", card_pos=(940, 1090))
    draw_conn((R['HAS_PLATFORM'][0] + 55, 1080), (E['PLATFORM'][0] - 80, 1085),
              is_total=True, card_text="N", card_pos=(1220, 1100))

    # ROUTE - OPERATES - TRAIN (M:N)
    draw_conn((E['ROUTE'][0] + 40, 1044), (R['OPERATES'][0] - 40, 920),
              is_total=False, card_text="M", card_pos=(430, 990))
    draw_conn((R['OPERATES'][0] + 50, 885), (E['TRAIN'][0] - 50, 726),
              is_total=False, card_text="N", card_pos=(860, 800))

    # STATION - AT - SCHEDULE (1:N)
    draw_conn((E['STATION'][0] - 30, 1044), (R['AT'][0] + 10, 925),
              is_total=False, card_text="1", card_pos=(775, 980))
    draw_conn((R['AT'][0] - 10, 875), (E['SCHEDULE'][0] + 20, 726),
              is_total=True, card_text="N", card_pos=(740, 800))

    # TRAIN - HAS - SCHEDULE (1:N)
    draw_conn((E['TRAIN'][0] - 75, 700), (R['HAS_SCHEDULE'][0] + 55, 700),
              is_total=False, card_text="1", card_pos=(1045, 715))
    draw_conn((R['HAS_SCHEDULE'][0] - 55, 700), (E['SCHEDULE'][0] + 80, 700),
              is_total=True, card_text="N", card_pos=(815, 715))

    # STATION - OCCURS_AT - DELAY (1:N)
    draw_conn((E['STATION'][0] + 60, 1044), (R['OCCURS_AT'][0] - 50, 955),
              is_total=False, card_text="1", card_pos=(970, 1005))
    draw_conn((R['OCCURS_AT'][0] + 50, 925), (E['DELAY'][0] - 40, 746),
              is_total=True, card_text="N", card_pos=(1450, 820))

    # TRAIN - EXPERIENCES - DELAY (1:N)
    draw_conn((E['TRAIN'][0] + 75, 705), (R['EXPERIENCES'][0] - 70, 710),
              is_total=False, card_text="1", card_pos=(1270, 720))
    draw_conn((R['EXPERIENCES'][0] + 70, 710), (E['DELAY'][0] - 75, 715),
              is_total=True, card_text="N", card_pos=(1510, 725))

    # TRAIN - FOR - TICKET (1:N)
    draw_conn((E['TRAIN'][0] - 40, 674), (R['FOR'][0] + 20, 575),
              is_total=False, card_text="1", card_pos=(1040, 620))
    draw_conn((R['FOR'][0] - 25, 525), (E['TICKET'][0] + 40, 446),
              is_total=True, card_text="N", card_pos=(825, 480))

    # PASSENGER - BOOKS - TICKET (1:N)
    draw_conn((E['PASSENGER'][0] + 80, 290), (R['BOOKS'][0] - 45, 325),
              is_total=False, card_text="1", card_pos=(440, 320))
    draw_conn((R['BOOKS'][0] + 45, 355), (E['TICKET'][0] - 65, 395),
              is_total=True, card_text="N", card_pos=(625, 395))

    # -------------------------------------------------------------
    # 4. ATTRIBUTES (Ovals)
    # -------------------------------------------------------------
    # ROUTE Attributes
    draw_conn((300, 1096), (250, 1210))
    draw_attr(250, 1210, 115, 40, "Route_ID", is_pk=True)

    draw_conn((230, 1090), (120, 1140))
    draw_attr(120, 1140, 130, 40, "Route_Name")

    draw_conn((230, 1050), (130, 990))
    draw_attr(130, 990, 140, 40, "Total_Distance")

    # STATION Attributes
    draw_conn((780, 1096), (670, 1200))
    draw_attr(670, 1200, 100, 38, "City")

    draw_conn((830, 1096), (880, 1210))
    draw_attr(880, 1210, 140, 40, "Station_Name")

    draw_conn((860, 1090), (1020, 1150))
    draw_attr(1020, 1150, 140, 40, "Station_Code", is_pk=True)

    draw_conn((740, 1090), (600, 1140))
    draw_attr(600, 1140, 100, 38, "State")

    # PLATFORM Attributes
    draw_conn((1340, 1116), (1460, 1210))
    draw_attr(1460, 1210, 140, 40, "Platform_Type")

    draw_conn((1390, 1070), (1560, 1070))
    draw_attr(1560, 1070, 160, 40, "Platform_Number", is_pk=True)

    # TRAIN Attributes
    draw_conn((1150, 726), (1170, 820))
    draw_attr(1170, 820, 100, 38, "Status")

    draw_conn((1220, 700), (1340, 650))
    draw_attr(1340, 650, 110, 38, "Capacity")

    draw_conn((1200, 674), (1380, 570))
    draw_attr(1380, 570, 120, 38, "Train_Type")

    draw_conn((1160, 674), (1240, 510))
    draw_attr(1240, 510, 130, 38, "Train_Name")

    draw_conn((1120, 674), (1050, 490))
    draw_attr(1050, 490, 140, 40, "Train_Number", is_pk=True)

    # SCHEDULE Attributes
    draw_conn((650, 726), (530, 800))
    draw_attr(530, 800, 140, 40, "Schedule_ID", is_pk=True)

    draw_conn((620, 700), (490, 710))
    draw_attr(490, 710, 140, 38, "Schedule_Date")

    draw_conn((630, 674), (490, 620))
    draw_attr(490, 620, 130, 38, "Arrival_Time")

    draw_conn((670, 674), (570, 540))
    draw_attr(570, 540, 140, 38, "Departure_Time")

    # DELAY Attributes
    draw_conn((1640, 746), (1710, 840))
    draw_attr(1710, 840, 150, 40, "Recorded_Time")

    draw_conn((1695, 730), (1820, 760))
    draw_attr(1820, 760, 110, 38, "Reason")

    draw_conn((1695, 710), (1800, 660))
    draw_attr(1800, 660, 140, 38, "Delay_Minutes")

    draw_conn((1650, 694), (1690, 570))
    draw_attr(1690, 570, 120, 40, "Delay_ID", is_pk=True)

    # TICKET Attributes
    draw_conn((650, 435), (490, 500))
    draw_attr(490, 500, 120, 40, "Ticket_ID", is_pk=True)

    draw_conn((660, 394), (570, 290))
    draw_attr(570, 290, 140, 38, "Booking_Date")

    draw_conn((720, 394), (730, 250))
    draw_attr(730, 250, 140, 38, "Journey_Date")

    draw_conn((770, 394), (880, 290))
    draw_attr(880, 290, 100, 38, "Fare")

    draw_conn((795, 425), (920, 430))
    draw_attr(920, 430, 130, 38, "Ticket_Status")

    # PASSENGER ATTRIBUTES (Cleanly positioned with ample margin)
    draw_conn((250, 296), (170, 380))
    draw_attr(170, 380, 145, 42, "Passenger_ID", is_pk=True)

    # MULTIVALUED ATTRIBUTE: Phone (Double Ellipse)
    draw_conn((240, 270), (110, 270))
    draw_attr(110, 270, 115, 42, "Phone", is_multi=True)

    # Email
    draw_conn((250, 244), (150, 170))
    draw_attr(150, 170, 110, 38, "Email")

    # Composite Attribute: Name -> First_Name, Last_Name
    draw_conn((320, 244), (320, 160))
    draw_attr(320, 160, 110, 38, "Name")

    draw_conn((280, 141), (210, 60))
    draw_attr(210, 60, 125, 40, "First_Name")

    draw_conn((360, 141), (430, 60))
    draw_attr(430, 60, 125, 40, "Last_Name")

    # -------------------------------------------------------------
    # 5. LEGEND BOX
    # -------------------------------------------------------------
    leg_x, leg_y = 1480, 280
    leg_w, leg_h = 420, 270
    leg_rect = patches.FancyBboxPatch((leg_x, leg_y - leg_h), leg_w, leg_h,
                                      boxstyle="round,pad=10", linewidth=1.5,
                                      edgecolor='#cbd5e1', facecolor='#f8fafc', zorder=9)
    ax.add_patch(leg_rect)

    ax.text(leg_x + 20, leg_y - 25, "ER NOTATION LEGEND", fontsize=11, fontweight='bold', color='#1e293b', zorder=10)

    # Legend 1: Total Participation (Double Line)
    ax.plot([leg_x + 20, leg_x + 90], [leg_y - 65, leg_y - 65], color='#1e293b', linewidth=1.5, zorder=10)
    ax.plot([leg_x + 20, leg_x + 90], [leg_y - 71, leg_y - 71], color='#1e293b', linewidth=1.5, zorder=10)
    ax.text(leg_x + 110, leg_y - 68, "Total Participation (Double Line)", fontsize=9.5, va='center', color='#334155', zorder=10)

    # Legend 2: Partial Participation (Single Line)
    ax.plot([leg_x + 20, leg_x + 90], [leg_y - 105, leg_y - 105], color=c_line, linewidth=1.5, zorder=10)
    ax.text(leg_x + 110, leg_y - 105, "Partial Participation (Single Line)", fontsize=9.5, va='center', color='#334155', zorder=10)

    # Legend 3: Multivalued Attribute (Double Ellipse)
    e_leg1 = patches.Ellipse((leg_x + 55, leg_y - 148), 65, 26, linewidth=1.4, edgecolor=c_attr_border, facecolor=c_attr_bg, zorder=10)
    e_leg2 = patches.Ellipse((leg_x + 55, leg_y - 148), 53, 18, linewidth=1.2, edgecolor=c_attr_border, facecolor='none', zorder=10)
    ax.add_patch(e_leg1)
    ax.add_patch(e_leg2)
    ax.text(leg_x + 110, leg_y - 148, "Multivalued Attribute (Double Ellipse)", fontsize=9.5, va='center', color='#334155', zorder=10)

    # Legend 4: Primary Key (Underline)
    e_leg_pk = patches.Ellipse((leg_x + 55, leg_y - 192), 65, 26, linewidth=1.4, edgecolor=c_attr_border, facecolor=c_attr_bg, zorder=10)
    ax.add_patch(e_leg_pk)
    ax.text(leg_x + 55, leg_y - 192, "Key", fontsize=8.5, fontweight='bold', ha='center', va='center', color='#14532d', zorder=10)
    ax.plot([leg_x + 43, leg_x + 67], [leg_y - 198, leg_y - 198], color='#14532d', linewidth=1.2, zorder=10)
    ax.text(leg_x + 110, leg_y - 192, "Key Attribute (Underlined)", fontsize=9.5, va='center', color='#334155', zorder=10)

    # Legend 5: Composite Attribute
    e_leg_comp = patches.Ellipse((leg_x + 55, leg_y - 235), 65, 26, linewidth=1.4, edgecolor=c_attr_border, facecolor=c_attr_bg, zorder=10)
    ax.add_patch(e_leg_comp)
    ax.text(leg_x + 110, leg_y - 235, "Composite Attribute (e.g. Name)", fontsize=9.5, va='center', color='#334155', zorder=10)

    # Save
    out_png = r"C:\Railway\railway-scheduling-system\docs\dbms_er_diagram_enhanced.png"
    out_svg = r"C:\Railway\railway-scheduling-system\docs\dbms_er_diagram_enhanced.svg"
    
    plt.tight_layout()
    with open(out_png, 'wb') as f:
        plt.savefig(f, format='png', dpi=300, bbox_inches='tight')
    with open(out_svg, 'w', encoding='utf-8') as f:
        plt.savefig(f, format='svg', bbox_inches='tight')
    plt.close()
    print("Enhanced ER Diagram saved successfully!")

if __name__ == '__main__':
    draw_er()
