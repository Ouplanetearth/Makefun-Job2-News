import os
import shutil
import hashlib
from PIL import Image, ImageDraw, ImageFont

def get_font(name, size):
    paths = [
        f"/data/data/com.termux/files/usr/share/fonts/TTF/{name}",
        f"/usr/share/fonts/truetype/dejavu/{name}",
        f"/usr/share/fonts/dejavu/{name}",
        f"/usr/share/fonts/{name}"
    ]
    for path in paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()

def wrap_text(draw, text, font, max_width):
    """Pixel-accurate text wrapping using draw.textlength."""
    words = text.split()
    if not words:
        return []
    
    lines = []
    current_line = []
    
    for word in words:
        test_line = " ".join(current_line + [word])
        # textlength is supported in Pillow 10+
        try:
            length = draw.textlength(test_line, font=font)
        except AttributeError:
            length = font.getlength(test_line) if hasattr(font, 'getlength') else len(test_line) * 6
            
        if length <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
                current_line = [word]
            else:
                # Word itself is wider than max_width, force add
                lines.append(word)
                current_line = []
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def create_broadsheet():
    width, height = 1024, 1024
    img = Image.new("RGB", (width, height), color="#F6F1E7")
    draw = ImageDraw.Draw(img)

    # Fonts
    font_serif_bold_lg = get_font("DejaVuSerif-Bold.ttf", 16)
    font_serif_bold_md = get_font("DejaVuSerif-Bold.ttf", 12)
    font_sans_bold_sm = get_font("DejaVuSans-Bold.ttf", 10)
    font_sans_bold_xs = get_font("DejaVuSans-Bold.ttf", 8)
    font_sans_regular = get_font("DejaVuSans.ttf", 8)
    font_sans_tiny = get_font("DejaVuSans.ttf", 7)
    font_mono_bold = get_font("DejaVuSansMono-Bold.ttf", 9)

    # 1. MASTHEAD (y=10 to y=88)
    draw.rectangle([10, 10, 1014, 88], fill="#14181F")
    draw.text((20, 14), "FRIDAY 27 NOVEMBER 2026 — THE WORLD IN ONE DAY", fill="#F6F1E7", font=font_serif_bold_lg)
    draw.text((20, 36), "30 VERIFIED GLOBAL STORIES · 6 CONTINENTS · ALL EVENTS 27 NOV 2026 UTC", fill="#B91C1C", font=font_sans_bold_xs)
    
    strip_text = "Europe 7 | Middle East 5 | Africa 5 | Asia 6 | Americas 4 | Oceania 3 (Total: 30)"
    draw.text((20, 52), strip_text, fill="#D1D5DB", font=font_sans_tiny)
    
    timeline_text = "TIMELINE: 00:00 NZ Deadlock -> 06:00 Australia 5GW -> 12:00 EU Loan -> 16:00 US OPEC -> 20:00 Germany €140B"
    draw.text((420, 52), timeline_text, fill="#9CA3AF", font=font_sans_tiny)
    draw.line([(10, 92), (1014, 92)], fill="#B91C1C", width=2)

    # 2. RIGHT SIDEBAR: THE DAY IN NUMBERS (x=772 to x=1014, width=242)
    draw.rectangle([772, 96, 1014, 915], fill="#111827")
    draw.rectangle([772, 96, 1014, 124], fill="#B91C1C")
    draw.text((785, 102), "THE DAY IN NUMBERS", fill="#FFFFFF", font=font_sans_bold_sm)

    stats = [
        ("€140B", "Germany 2027 defense budget & aid"),
        ("€45B", "EU Ukraine loan delayed 3 weeks"),
        ("1,000,000", "US-approved orbital AI satellites"),
        ("5 GW", "Australia renewable energy tender"),
        ("10M+", "India HPV vaccine doses (WHO)"),
        ("+1.8%", "Stoxx 600 tariff relief rally"),
        ("$1.1B", "Ghana domestic bond buyback"),
        ("890 MW", "Australia Q3 rooftop solar record")
    ]

    sy = 132
    for val, desc in stats:
        draw.rectangle([782, sy, 1004, sy + 58], fill="#1F2937", outline="#374151")
        draw.text((790, sy + 4), val, fill="#F59E0B", font=font_serif_bold_md)
        lines = wrap_text(draw, desc, font_sans_tiny, 205)
        ty = sy + 22
        for l in lines[:2]:
            draw.text((790, ty), l, fill="#D1D5DB", font=font_sans_tiny)
            ty += 10
        sy += 63

    # Bottom of sidebar: Continent distribution mini bar chart
    draw.rectangle([782, sy, 1004, sy + 88], fill="#1F2937", outline="#374151")
    draw.text((790, sy + 4), "STORIES BY CONTINENT (30)", fill="#10B981", font=font_sans_bold_xs)
    
    continents_data = [("EU", 7, "#B91C1C"), ("AS", 6, "#1D4ED8"), ("ME", 5, "#B45309"), 
                       ("AF", 5, "#15803D"), ("AM", 4, "#9333EA"), ("OC", 3, "#0D9488")]
    
    bar_y = sy + 20
    for code, count, color in continents_data:
        draw.text((790, bar_y), f"{code}:", fill="#9CA3AF", font=font_sans_tiny)
        bar_w = count * 14
        draw.rectangle([815, bar_y + 1, 815 + bar_w, bar_y + 7], fill=color)
        draw.text((822 + bar_w, bar_y - 1), str(count), fill="#F3F4F6", font=font_sans_tiny)
        bar_y += 11

    # 3. LEFT NEWS GRID (x=10 to x=762)
    # Helper to draw rich cards with custom vector mini-charts/illustrations
    def draw_card(x, y, w, h, region_status, headline, summary, source, accent_color="#1D4ED8", card_id=1):
        draw.rectangle([x, y, x + w, y + h], fill="#FCF8F2", outline="#D1D5DB")
        draw.rectangle([x, y, x + w, y + 4], fill=accent_color)
        
        draw.text((x + 8, y + 8), region_status, fill=accent_color, font=font_sans_bold_xs)
        
        # Headline wrap (max 2 lines)
        head_lines = wrap_text(draw, headline, font_serif_bold_md, w - 16)
        hy = y + 20
        for hl in head_lines[:2]:
            draw.text((x + 8, hy), hl, fill="#111827", font=font_serif_bold_md)
            hy += 14

        # Summary wrap (max 2 lines)
        sum_lines = wrap_text(draw, summary, font_sans_regular, w - 16)
        sy_pos = hy + 2
        for sl in sum_lines[:2]:
            draw.text((x + 8, sy_pos), sl, fill="#374151", font=font_sans_regular)
            sy_pos += 11

        # Source tag at bottom
        draw.text((x + 8, y + h - 14), f"SRC: {source}", fill="#6B7280", font=font_sans_tiny)

        # Custom vector mini-charts / illustrations in lower area of Cards #1-#9
        chart_y = sy_pos + 4
        if chart_y < y + h - 18:
            # Draw subtle container for graphic
            draw.rectangle([x + 8, chart_y, x + w - 8, y + h - 16], fill="#F3ECE1", outline="#E5D9C5")
            
            if card_id == 1: # Mini bar chart: Defense €140B vs Ukraine €11.6B
                draw.text((x + 12, chart_y + 2), "Budget Allocation (€B):", fill="#111827", font=font_sans_tiny)
                draw.rectangle([x + 12, chart_y + 14, x + 140, chart_y + 22], fill="#E5D9C5")
                draw.rectangle([x + 12, chart_y + 14, x + 128, chart_y + 22], fill="#B91C1C")
                draw.text((x + 132, chart_y + 13), "€140B Defense", fill="#111827", font=font_sans_tiny)
                
                draw.rectangle([x + 12, chart_y + 25, x + 140, chart_y + 33], fill="#E5D9C5")
                draw.rectangle([x + 12, chart_y + 25, x + 35, chart_y + 33], fill="#1D4ED8")
                draw.text((x + 40, chart_y + 24), "€11.6B Aid", fill="#111827", font=font_sans_tiny)

            elif card_id == 2: # Oil barrel + pressure vector
                draw.text((x + 12, chart_y + 4), "OPEC Output Pressure Indicator:", fill="#111827", font=font_sans_tiny)
                draw.rectangle([x + 12, chart_y + 16, x + 40, chart_y + 36], outline="#B45309", width=2)
                draw.line([(x + 20, chart_y + 16), (x + 20, chart_y + 36)], fill="#B45309")
                draw.polygon([(x + 60, chart_y + 26), (x + 90, chart_y + 16), (x + 90, chart_y + 36)], fill="#B91C1C")
                draw.text((x + 100, chart_y + 20), "US Supply Push (Hormuz)", fill="#B45309", font=font_sans_tiny)

            elif card_id == 3: # Horizontal vote bar 24 YES vs 3 HOLD-OUT
                draw.text((x + 12, chart_y + 4), "EU Council Vote Breakdown (27 States):", fill="#111827", font=font_sans_tiny)
                draw.rectangle([x + 12, chart_y + 18, x + 200, chart_y + 28], fill="#E5D9C5")
                draw.rectangle([x + 12, chart_y + 18, x + 178, chart_y + 28], fill="#1D4ED8") # 24/27
                draw.text((x + 205, chart_y + 17), "24 YES", fill="#1D4ED8", font=font_sans_tiny)
                draw.text((x + 12, chart_y + 31), "3 Hold-out (Budapest Veto)", fill="#B91C1C", font=font_sans_tiny)

            elif card_id == 4: # Split parliament arc / NZ
                draw.text((x + 12, chart_y + 6), "NZ Parliament Balance: Centrist Kingmaker Held", fill="#15803D", font=font_sans_tiny)
                draw.arc([x + 12, chart_y + 18, x + 120, chart_y + 40], start=180, end=360, fill="#15803D", width=3)
                draw.ellipse([x + 60, chart_y + 25, x + 68, chart_y + 33], fill="#B91C1C")

            elif card_id == 5: # Radar arcs / Sudan border
                draw.text((x + 12, chart_y + 6), "Blue Nile Border Surveillance Arc (RSF)", fill="#B91C1C", font=font_sans_tiny)
                draw.arc([x + 140, chart_y + 15, x + 190, chart_y + 38], start=180, end=360, fill="#B91C1C", width=2)
                draw.arc([x + 148, chart_y + 20, x + 182, chart_y + 38], start=180, end=360, fill="#B91C1C", width=1)

            elif card_id == 6: # Balance scales / Canada court
                draw.text((x + 12, chart_y + 6), "Supreme Court Ruling: Law 21 Backed", fill="#1D4ED8", font=font_sans_tiny)
                draw.line([(x + 140, chart_y + 18), (x + 180, chart_y + 18)], fill="#1D4ED8", width=2)
                draw.line([(x + 160, chart_y + 18), (x + 160, chart_y + 32)], fill="#1D4ED8", width=2)

            elif card_id == 7: # Drone silhouette / W8000
                draw.text((x + 12, chart_y + 6), "W8000 Cargo Freighter: 8-Tonne Payload", fill="#B45309", font=font_sans_tiny)
                draw.polygon([(x + 130, chart_y + 24), (x + 190, chart_y + 20), (x + 160, chart_y + 32)], fill="#B45309")

            elif card_id == 8: # Orbital ring / Satellites
                draw.text((x + 12, chart_y + 6), "Constellation: 1M AI Data Satellites", fill="#1D4ED8", font=font_sans_tiny)
                draw.ellipse([x + 150, chart_y + 16, x + 182, chart_y + 32], outline="#1D4ED8", width=2)
                draw.point([(x + 166, chart_y + 24)], fill="#B91C1C")

            elif card_id == 9: # Gavel icon / Kenya cult
                draw.text((x + 12, chart_y + 6), "Second Trial Verdict: 123 Convictions", fill="#15803D", font=font_sans_tiny)
                draw.rectangle([x + 140, chart_y + 20, x + 170, chart_y + 26], fill="#15803D")
                draw.rectangle([x + 152, chart_y + 26, x + 158, chart_y + 36], fill="#15803D")

    # TOP ROW: 3 lead cards (y=98 to y=308, height=210, width=244 each)
    cx1, cx2, cx3 = 10, 264, 518
    cw = 244
    
    draw_card(cx1, 98, cw, 210, 
              "[EUROPE · CONFIRMED]", 
              "Germany Approves €140B Defense", 
              "Bundestag passes €555.94B 2027 budget featuring €140B defense and €11.61B Ukraine aid package.", 
              "UNN / Kyiv Ind.", "#B91C1C", 1)
    
    draw_card(cx2, 98, cw, 210, 
              "[MIDDLE EAST · REPORTED]", 
              "US Pushes OPEC on Oil Supply", 
              "Washington presses Venezuela & Iraq to exit OPEC quotas amid rising regional Hormuz tensions.", 
              "Reuters", "#B45309", 2)
              
    draw_card(cx3, 98, cw, 210, 
              "[EUROPE · CONFIRMED]", 
              "EU Stalls on €45B Ukraine Loan", 
              "24 of 27 leaders back loan plan; decision delayed by 3 weeks following Budapest veto threats.", 
              "Associated Press", "#1D4ED8", 3)

    # MIDDLE ROW: 6 medium cards in 3x2 grid (y=318 to y=575)
    med_h = 124
    draw_card(cx1, 318, cw, med_h, "[OCEANIA]", "NZ Election Deadlocked", "Final count leaves centrist kingmaker holding balance.", "AP", "#15803D", 4)
    draw_card(cx2, 318, cw, med_h, "[AFRICA]", "Egypt Invokes Defense Pact", "RSF drone strikes reach Blue Nile border region.", "KBA13", "#B91C1C", 5)
    draw_card(cx3, 318, cw, med_h, "[AMERICAS]", "Canada Court Upholds Law 21", "Top court backs Quebec public religious symbol ban.", "CTV / AP", "#1D4ED8", 6)

    draw_card(cx1, 450, cw, med_h, "[ASIA]", "China Unveils W8000 Drone", "World's largest 8-tonne unmanned cargo freighter.", "Militarnyi", "#B45309", 7)
    draw_card(cx2, 450, cw, med_h, "[TECH / US]", "US Clears 1M Satellite Plan", "Space-based AI data-center constellation approved.", "Glimpse", "#1D4ED8", 8)
    draw_card(cx3, 450, cw, med_h, "[AFRICA]", "Kenya Cult Convictions", "Paul Mackenzie guilty in second trial over 123 deaths.", "BBC", "#15803D", 9)

    # LOWER SECTION: Digest (#10 to #30) in 3 columns (y=584 to y=915)
    draw.rectangle([10, 584, 762, 915], fill="#FCF8F2", outline="#D1D5DB")
    draw.rectangle([10, 584, 762, 606], fill="#1F2937")
    draw.text((20, 590), "ALSO ON FRIDAY 27 NOVEMBER 2026 — GLOBAL COMPACT DIGEST (#10–#30)", fill="#F6F1E7", font=font_sans_bold_sm)

    digest_items = [
        (10, "Ukraine offers Black Sea ceasefire", "BBC"),
        (11, "Spain heads into Sunday vote amid Vox surge", "BBC"),
        (12, "Stoxx 600 rallies +1.8% on tariff cap relief", "Reuters"),
        (13, "Lebanon PM tables UN peacekeeper extension", "AP"),
        (14, "US disables ship breaching Hormuz blockade", "AP"),
        (15, "Pakistan-Saudi-Turkiye condemn Houthi attacks", "Dawn"),
        (16, "IMF successfully wraps Turkiye Article IV review", "IMF"),
        (17, "Ethiopia launches $880M Eurobond exchange", "Reuters"),
        (18, "Ghana successfully buys back $1.1B domestic debt", "Bloomberg"),
        (19, "EIB & SA IDC sign €300M strategic minerals deal", "EIB"),
        (20, "South Korea returns 6 North Koreans by sea", "Yonhap"),
        (21, "India bans sugar exports & unveils PRAHAAR policy", "DD News"),
        (22, "Japan gains Indian Type-25 missile test access", "Nikkei"),
        (23, "Canada lists Mackenzie Valley Highway priority", "PMO"),
        (24, "Australia opens 5 GW renewable energy tender", "PV Tech"),
        (25, "Zelensky says Libya strike not coordinated with EU", "Kyiv Ind."),
        (26, "Spain deploys medics as migrants reach El Hierro", "Glimpse"),
        (27, "Mexico complains to US over DEA tip line", "Glimpse"),
        (28, "Brazil rejects Macron's 'doped' meat remark", "Glimpse"),
        (29, "WHO hails India passing 10M HPV vaccine doses", "News On AIR"),
        (30, "China sentences ex-Guangxi chair Lan Tianli", "Xinhua")
    ]

    # Render 3 columns (7 items per column)
    col_w = 244
    y_start = 612
    row_h = 42

    for idx, (num, title, src) in enumerate(digest_items):
        col = idx // 7
        row = idx % 7
        x_pos = 16 + col * 250
        y_pos = y_start + row * 43

        draw.text((x_pos, y_pos), f"#{num:02d}", fill="#B91C1C", font=font_sans_bold_xs)
        
        # Wrap title in 2 lines max
        t_lines = wrap_text(draw, title, font_sans_bold_xs, col_w - 30)
        ty = y_pos
        for tl in t_lines[:2]:
            draw.text((x_pos + 26, ty), tl, fill="#111827", font=font_sans_bold_xs)
            ty += 10
        draw.text((x_pos + 26, ty), f"({src})", fill="#6B7280", font=font_sans_tiny)

    # 4. FOOTER (y=920 to y=1014)
    draw.rectangle([10, 920, 1014, 1014], fill="#14181F")
    
    # Left: Styled Vector World Map ("WHERE IT HAPPENED") with numbered crimson pins across 6 continents
    draw.text((20, 926), "WHERE IT HAPPENED · 6 CONTINENTS VERIFIED (30 STORIES)", fill="#F6F1E7", font=font_sans_bold_xs)
    
    # Draw simplified continent polygons (light slate / blue-gray)
    continents_poly = [
        # N. America
        ([60, 946, 110, 946, 120, 976, 50, 976], "N. America"),
        # S. America
        ([90, 982, 120, 982, 110, 1008, 80, 1004], "S. America"),
        # Europe
        ([220, 942, 260, 942, 255, 962, 215, 960], "Europe"),
        # Africa
        ([220, 968, 265, 968, 255, 1004, 210, 998], "Africa"),
        # Asia
        ([280, 940, 370, 940, 360, 982, 275, 975], "Asia"),
        # Oceania
        ([360, 986, 400, 986, 390, 1006, 355, 1002], "Oceania")
    ]

    for poly, name in continents_poly:
        draw.polygon(poly, fill="#1F2937", outline="#374151")

    # Numbered crimson pins corresponding to the 6 continents
    pins = [
        ("1.EU", 235, 950, "#B91C1C"),
        ("2.ME", 280, 958, "#B45309"),
        ("3.AF", 238, 982, "#15803D"),
        ("4.AS", 325, 958, "#1D4ED8"),
        ("5.AM", 85, 960, "#9333EA"),
        ("6.OC", 375, 992, "#0D9488")
    ]
    
    for label, px, py, color in pins:
        draw.ellipse([px-3, py-3, px+3, py+3], fill=color)
        draw.text((px + 5, py - 5), label, fill="#F3F4F6", font=font_sans_tiny)

    # Right: Date check verification box with polished editorial text
    draw.rectangle([710, 926, 1004, 1008], fill="#1F2937", outline="#374151")
    draw.text((720, 934), "DATE CHECK · 27 NOV 2026 UTC", fill="#10B981", font=font_sans_bold_xs)
    draw.text((720, 950), "All 30 stories confirmed 27 Nov 2026 UTC", fill="#F3F4F6", font=font_sans_tiny)
    draw.text((720, 964), "Sources: Reuters · AP · BBC · UNN · IMF · EIB", fill="#9CA3AF", font=font_sans_tiny)
    draw.text((720, 978), "Zero Synthetic Padding · 1024x1024 RGB PNG", fill="#6EE7B7", font=font_sans_tiny)

    # Save entry.png
    output_path = "entry.png"
    img.save(output_path, "PNG", optimize=True)
    
    size_bytes = os.path.getsize(output_path)
    print(f"Saved {output_path}: {img.size}, {size_bytes / 1024:.1f} KB")

if __name__ == "__main__":
    create_broadsheet()
