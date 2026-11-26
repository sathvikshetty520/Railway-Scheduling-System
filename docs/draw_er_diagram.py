import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

def draw_er():
    # Setup canvas dimensions
    fig_w, fig_h = 19, 13
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=300)
    ax.set_xlim(0, 1900)
    ax.set_ylim(0, 1300)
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
        # Diamond patch
        pts = np.array([
            [x, y + h/2],
            [x + w/2, y],
            [x, y - h/2],
            [x - w/2, y]
        ])
        poly = patches.Polygon(pts, linewidth=2, edgecolor=c_rel_border,
                               facecolor=c_rel_bg, zorder=5)
        ax.add_patch(poly)
        ax.text(x, y, name, fontsize=10, fontweight='bold',
                ha='center', va='center', color='#7c2d12', zorder=6)
        return (x, y, w, h)

    def draw_attr(x, y, w, h, name, is_pk=False, is_multi=False):
        # Attribute oval
        ellipse = patches.Ellipse((x, y), w, h, linewidth=1.6,
                                  edgecolor=c_attr_border, facecolor=c_attr_bg, zorder=5)
        ax.add_patch(ellipse)

        # Multivalued attribute: Draw double ellipse!
        if is_multi:
            ellipse2 = patches.Ellipse((x, y), w - 12, h - 9, linewidth=1.5,
                                       edgecolor=c_attr_border, facecolor='none', zorder=6)
            ax.add_patch(ellipse2)

        txt = ax.text(x, y, name, fontsize=9.5, fontweight='bold' if is_pk else 'normal',
                      ha='center', va='center', color='#14532d', zorder=7)

        # Primary Key underline
        if is_pk:
            tw = len(name) * 6.2
            ax.plot([x - tw/2, x + tw/2], [y - 6.5, y - 6.5],
                    color='#14532d', linewidth=1.4, zorder=8)

        return (x, y, w, h)

    def draw_conn(p1, p2, is_total=False, card_text=None, card_pos=None):
        x1, y1 = p1
        x2, y2 = p2

        if not is_total:
            # Single line for partial participation
            ax.plot([x1, x2], [y1, y2], color=c_line, linewidth=1.5, zorder=3)
        else:
            # Double line for total participation
            dx = x2 - x1
            dy = y2 - y1
            dist = np.hypot(dx, dy)
            if dist > 0:
                # Perpendicular offset vector (2.5 units each side)
                ox = -dy / dist * 2.8
                oy = dx / dist * 2.8
                ax.plot([x1 + ox, x2 + ox], [y1 + oy, y2 + oy], color='#1e293b', linewidth=1.5, zorder=3)
                ax.plot([x1 - ox, x2 - ox], [y1 - oy, y2 - oy], color='#1e293b', linewidth=1.5, zorder=3)

        if card_text and card_pos:
            cx, cy = card_pos
            ax.text(cx, cy, card_text, fontsize=11, fontweight='bold', color=c_card, zorder=8)

    # -------------------------------------------------------------
    # 1. ENTITIES
    # -------------------------------------------------------------
    E = {}
    E['ROUTE']     = draw_entity(300, 1050, 150, 52, "ROUTE")
    E['STATION']   = draw_entity(800, 1050, 160, 52, "STATION")
    E['PLATFORM']  = draw_entity(1330, 1080, 160, 52, "PLATFORM")
    E['TRAIN']     = draw_entity(1150, 680, 150, 52, "TRAIN")
    E['SCHEDULE']  = draw_entity(700, 680, 160, 52, "SCHEDULE")
    E['DELAY']     = draw_entity(1600, 720, 150, 52, "DELAY")
    E['TICKET']    = draw_entity(700, 360, 150, 52, "TICKET")
    E['PASSENGER'] = draw_entity(300, 200, 160, 52, "PASSENGER")

    # -------------------------------------------------------------
    # 2. RELATIONSHIPS (Diamonds)
    # -------------------------------------------------------------
    R = {}
    R['PASSES_THROUGH'] = draw_relationship(550, 1050, 150, 55, "PASSES_\nTHROUGH")
    R['HAS_PLATFORM']   = draw_relationship(1070, 1070, 110, 48, "HAS")
    R['OPERATES']       = draw_relationship(520, 880, 120, 50, "OPERATES")
    R['AT']             = draw_relationship(740, 880, 110, 50, "AT")
    R['HAS_SCHEDULE']   = draw_relationship(925, 680, 110, 50, "HAS")
    R['OCCURS_AT']      = draw_relationship(1200, 930, 140, 50, "OCCURS_AT")
    R['EXPERIENCES']    = draw_relationship(1380, 700, 140, 50, "EXPERIENCES")
    R['FOR']            = draw_relationship(920, 520, 110, 50, "FOR")
    R['BOOKS']          = draw_relationship(500, 280, 110, 50, "BOOKS")

    # -------------------------------------------------------------
    # 3. RELATIONSHIP CONNECTIONS WITH PARTICIPATION & CARDINALITY
    # -------------------------------------------------------------
    # ROUTE - PASSES_THROUGH - STATION (M:N)
    # ROUTE has Total Participation (Double Line) in PASSES_THROUGH
    draw_conn((E['ROUTE'][0] + 75, 1050), (R['PASSES_THROUGH'][0] - 75, 1050),
              is_total=True, card_text="M", card_pos=(420, 1065))
    draw_conn((R['PASSES_THROUGH'][0] + 75, 1050), (E['STATION'][0] - 80, 1050),
              is_total=False, card_text="N", card_pos=(680, 1065))

    # STATION - HAS - PLATFORM (1:N)
    # PLATFORM has Total Participation (Double Line) in HAS
    draw_conn((E['STATION'][0] + 80, 1055), (R['HAS_PLATFORM'][0] - 55, 1065),
              is_total=False, card_text="1", card_pos=(930, 1075))
    draw_conn((R['HAS_PLATFORM'][0] + 55, 1070), (E['PLATFORM'][0] - 80, 1075),
              is_total=True, card_text="N", card_pos=(1210, 1090))

    # ROUTE - OPERATES - TRAIN (M:N)
    draw_conn((E['ROUTE'][0] + 40, 1024), (R['OPERATES'][0] - 40, 900),
              is_total=False, card_text="M", card_pos=(430, 970))
    draw_conn((R['OPERATES'][0] + 50, 865), (E['TRAIN'][0] - 50, 706),
              is_total=False, card_text="N", card_pos=(860, 780))

    # STATION - AT - SCHEDULE (1:N)
    # SCHEDULE has Total Participation (Double Line) in AT
    draw_conn((E['STATION'][0] - 30, 1024), (R['AT'][0] + 10, 905),
              is_total=False, card_text="1", card_pos=(775, 960))
    draw_conn((R['AT'][0] - 10, 855), (E['SCHEDULE'][0] + 20, 706),
              is_total=True, card_text="N", card_pos=(740, 780))

    # TRAIN - HAS - SCHEDULE (1:N)
    # SCHEDULE has Total Participation (Double Line) in HAS
    draw_conn((E['TRAIN'][0] - 75, 680), (R['HAS_SCHEDULE'][0] + 55, 680),
              is_total=False, card_text="1", card_pos=(1045, 695))
    draw_conn((R['HAS_SCHEDULE'][0] - 55, 680), (E['SCHEDULE'][0] + 80, 680),
              is_total=True, card_text="N", card_pos=(815, 695))

    # STATION - OCCURS_AT - DELAY (1:N)
    # DELAY has Total Participation (Double Line) in OCCURS_AT
    draw_conn((E['STATION'][0] + 60, 1024), (R['OCCURS_AT'][0] - 50, 945),
              is_total=False, card_text="1", card_pos=(960, 995))
    draw_conn((R['OCCURS_AT'][0] + 50, 915), (E['DELAY'][0] - 40, 746),
              is_total=True, card_text="N", card_pos=(1440, 810))

    # TRAIN - EXPERIENCES - DELAY (1:N)
    # DELAY has Total Participation (Double Line) in EXPERIENCES
    draw_conn((E['TRAIN'][0] + 75, 685), (R['EXPERIENCES'][0] - 70, 695),
              is_total=False, card_text="1", card_pos=(1260, 705))
    draw_conn((R['EXPERIENCES'][0] + 70, 705), (E['DELAY'][0] - 75, 715),
              is_total=True, card_text="N", card_pos=(1500, 725))

    # TRAIN - FOR - TICKET (1:N)
    # TICKET has Total Participation (Double Line) in FOR
    draw_conn((E['TRAIN'][0] - 40, 654), (R['FOR'][0] + 20, 545),
              is_total=False, card_text="1", card_pos=(1030, 600))
    draw_conn((R['FOR'][0] - 25, 495), (E['TICKET'][0] + 40, 386),
              is_total=True, card_text="N", card_pos=(815, 450))

    # PASSENGER - BOOKS - TICKET (1:N)
    # TICKET has Total Participation (Double Line) in BOOKS
    draw_conn((E['PASSENGER'][0] + 60, 226), (R['BOOKS'][0] - 40, 265),
              is_total=False, card_text="1", card_pos=(425, 260))
    draw_conn((R['BOOKS'][0] + 40, 295), (E['TICKET'][0] - 60, 340),
              is_total=True, card_text="N", card_pos=(600, 340))

    # -------------------------------------------------------------
    # 4. ATTRIBUTES (Ovals)
    # -------------------------------------------------------------
    # ROUTE Attributes
    draw_conn((300, 1076), (250, 1190))
    draw_attr(250, 1190, 115, 40, "Route_ID", is_pk=True)

    draw_conn((230, 1070), (120, 1120))
    draw_attr(120, 1120, 130, 40, "Route_Name")

    draw_conn((230, 1030), (130, 970))
    draw_attr(130, 970, 140, 40, "Total_Distance")

    # STATION Attributes
    draw_conn((780, 1076), (670, 1180))
    draw_attr(670, 1180, 100, 38, "City")

    draw_conn((830, 1076), (880, 1190))
    draw_attr(880, 1190, 140, 40, "Station_Name")

    draw_conn((860, 1070), (1010, 1140))
    draw_attr(1010, 1140, 140, 40, "Station_Code", is_pk=True)

    draw_conn((740, 1070), (600, 1120))
    draw_attr(600, 1120, 100, 38, "State")

    # PLATFORM Attributes
    draw_conn((1330, 1106), (1450, 1200))
    draw_attr(1450, 1200, 140, 40, "Platform_Type")

    draw_conn((1380, 1060), (1550, 1060))
    draw_attr(1550, 1060, 160, 40, "Platform_Number", is_pk=True)

    # TRAIN Attributes
    draw_conn((1150, 706), (1170, 800))
    draw_attr(1170, 800, 100, 38, "Status")

    draw_conn((1220, 680), (1330, 640))
    draw_attr(1330, 640, 110, 38, "Capacity")

    draw_conn((1200, 654), (1380, 560))
    draw_attr(1380, 560, 120, 38, "Train_Type")

    draw_conn((1160, 654), (1240, 500))
    draw_attr(1240, 500, 130, 38, "Train_Name")

    draw_conn((1120, 654), (1050, 490))
    draw_attr(1050, 490, 140, 40, "Train_Number", is_pk=True)

    # SCHEDULE Attributes
    draw_conn((650, 706), (530, 780))
    draw_attr(530, 780, 140, 40, "Schedule_ID", is_pk=True)

    draw_conn((620, 680), (490, 690))
    draw_attr(490, 690, 140, 38, "Schedule_Date")

    draw_conn((630, 654), (490, 600))
    draw_attr(490, 600, 130, 38, "Arrival_Time")

    draw_conn((670, 654), (570, 530))
    draw_attr(570, 530, 140, 38, "Departure_Time")

    # DELAY Attributes
    draw_conn((1620, 746), (1700, 840))
    draw_attr(1700, 840, 150, 40, "Recorded_Time")

    draw_conn((1675, 730), (1800, 760))
    draw_attr(1800, 760, 110, 38, "Reason")

    draw_conn((1675, 710), (1780, 660))
    draw_attr(1780, 660, 140, 38, "Delay_Minutes")

    draw_conn((1630, 694), (1670, 570))
    draw_attr(1670, 570, 120, 40, "Delay_ID", is_pk=True)

    # TICKET Attributes
    draw_conn((630, 370), (470, 440))
    draw_attr(470, 440, 120, 40, "Ticket_ID", is_pk=True)

    draw_conn((650, 334), (570, 230))
    draw_attr(570, 230, 140, 38, "Booking_Date")

    draw_conn((710, 334), (740, 200))
    draw_attr(740, 200, 140, 38, "Journey_Date")

    draw_conn((760, 334), (880, 250))
    draw_attr(880, 250, 100, 38, "Fare")

    draw_conn((775, 365), (900, 380))
    draw_attr(900, 380, 130, 38, "Ticket_Status")

    # PASSENGER Attributes
    draw_conn((250, 226), (180, 310))
    draw_attr(180, 310, 140, 40, "Passenger_ID", is_pk=True)

    # MULTIVALUED ATTRIBUTE: Phone (Double Ellipse)
    draw_conn((220, 200), (110, 220))
    draw_attr(110, 220, 110, 40, "Phone", is_multi=True)

    draw_conn((250, 174), (160, 120))
    draw_attr(160, 120, 100, 38, "Email")

    # Composite Attribute: Name -> First_Name, Last_Name
    draw_conn((330, 174), (330, 90))
    draw_attr(330, 90, 110, 38, "Name")

    draw_conn((300, 71), (220, -10))
    draw_attr(220, -10, 120, 38, "First_Name")

    draw_conn((360, 71), (430, -10))
    draw_attr(430, -10, 120, 38, "Last_Name")

    # -------------------------------------------------------------
    # 5. LEGEND BOX
    # -------------------------------------------------------------
    leg_x, leg_y = 1450, 240
    leg_w, leg_h = 390, 260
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
    e_leg1 = patches.Ellipse((leg_x + 55, leg_y - 145), 65, 26, linewidth=1.4, edgecolor=c_attr_border, facecolor=c_attr_bg, zorder=10)
    e_leg2 = patches.Ellipse((leg_x + 55, leg_y - 145), 53, 18, linewidth=1.2, edgecolor=c_attr_border, facecolor='none', zorder=10)
    ax.add_patch(e_leg1)
    ax.add_patch(e_leg2)
    ax.text(leg_x + 110, leg_y - 145, "Multivalued Attribute (e.g. Phone)", fontsize=9.5, va='center', color='#334155', zorder=10)

    # Legend 4: Primary Key (Underline)
    e_leg_pk = patches.Ellipse((leg_x + 55, leg_y - 190), 65, 26, linewidth=1.4, edgecolor=c_attr_border, facecolor=c_attr_bg, zorder=10)
    ax.add_patch(e_leg_pk)
    ax.text(leg_x + 55, leg_y - 190, "Key", fontsize=8.5, fontweight='bold', ha='center', va='center', color='#14532d', zorder=10)
    ax.plot([leg_x + 43, leg_x + 67], [leg_y - 196, leg_y - 196], color='#14532d', linewidth=1.2, zorder=10)
    ax.text(leg_x + 110, leg_y - 190, "Key Attribute (Underlined)", fontsize=9.5, va='center', color='#334155', zorder=10)

    # Legend 5: Composite Attribute
    ax.text(leg_x + 110, leg_y - 230, "Composite Attribute (e.g. Name)", fontsize=9.5, va='center', color='#334155', zorder=10)
    e_leg_comp = patches.Ellipse((leg_x + 55, leg_y - 230), 65, 26, linewidth=1.4, edgecolor=c_attr_border, facecolor=c_attr_bg, zorder=10)
    ax.add_patch(e_leg_comp)

    # Save
    out_png = "c:/Railway/railway-scheduling-system/docs/dbms_er_diagram_enhanced.png"
    out_svg = "c:/Railway/railway-scheduling-system/docs/dbms_er_diagram_enhanced.svg"
    plt.tight_layout()
    plt.savefig(out_png, dpi=300, bbox_inches='tight')
    plt.savefig(out_svg, bbox_inches='tight')
    plt.close()
    print("Enhanced ER Diagram saved successfully to:")
    print(out_png)
    print(out_svg)

if __name__ == '__main__':
    draw_er()
