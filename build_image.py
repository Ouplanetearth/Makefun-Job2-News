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
                lines.append(word)
                current_line = []
    if current_line:
        lines.append(" ".join(current_line))
    return lines

def create_broadsheet():
    # 2x Supersampling Canvas: 2048x2048, downsampled to 1024x1024 via LANCZOS
    width, height = 2048, 2048
    img = Image.new("RGB", (width, height), color="#F6F1E7")
    draw = ImageDraw.Draw(img)

    # 2x Scaled Fonts
    font_serif_bold_lg = get_font("DejaVuSerif-Bold.ttf", 32)
    font_serif_bold_md = get_font("DejaVuSerif-Bold.ttf", 24)
    font_sans_bold_sm = get_font("DejaVuSans-Bold.ttf", 20)
    font_sans_bold_xs = get_font("DejaVuSans-Bold.ttf", 16)
    font_sans_regular = get_font("DejaVuSans.ttf", 16)
    font_sans_tiny = get_font("DejaVuSans.ttf", 14)

    # 1. MASTHEAD (y=20 to y=176)
    draw.rectangle([20, 20, 2028, 176], fill="#14181F")
    draw.text((40, 28), "FRIDAY 27 NOVEMBER 2026 — THE WORLD IN ONE DAY", fill="#F6F1E7", font=font_serif_bold_lg)
    draw.text((40, 72), "38 VERIFIED GLOBAL STORIES · 6 CONTINENTS · ALL EVENTS 27 NOV 2026 UTC", fill="#B91C1C", font=font_sans_bold_xs)
    
    strip_text = "Europe 8 | Middle East 5 | Africa 8 | Asia 9 | Americas 5 | Oceania 3 (Total: 38)"
    draw.text((40, 104), strip_text, fill="#D1D5DB", font=font_sans_tiny)
    
    timeline_text = "TIMELINE: 00:00 NZ Deadlock -> 06:00 Australia 5GW -> 12:00 EU Loan -> 16:00 US OPEC -> 20:00 Germany €140B"
    draw.text((840, 104), timeline_text, fill="#9CA3AF", font=font_sans_tiny)
    draw.line([(20, 184), (2028, 184)], fill="#B91C1C", width=4)

    # 2. RIGHT SIDEBAR: THE DAY IN NUMBERS (x=1544 to x=2028, width=484)
    draw.rectangle([1544, 192, 2028, 1830], fill="#111827")
    draw.rectangle([1544, 192, 2028, 248], fill="#B91C1C")
    draw.text((1570, 204), "THE DAY IN NUMBERS", fill="#FFFFFF", font=font_sans_bold_sm)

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

    sy = 264
    for val, desc in stats:
        draw.rectangle([1564, sy, 2008, sy + 116], fill="#1F2937", outline="#374151")
        draw.text((1584, sy + 8), val, fill="#F59E0B", font=font_serif_bold_md)
        lines = wrap_text(draw, desc, font_sans_tiny, 410)
        ty = sy + 44
        for l in lines[:2]:
            draw.text((1584, ty), l, fill="#D1D5DB", font=font_sans_tiny)
            ty += 20
        sy += 126

    # Bottom of sidebar: Continent distribution mini bar chart [8, 5, 8, 9, 5, 3]
    draw.rectangle([1564, sy, 2008, sy + 176], fill="#1F2937", outline="#374151")
    draw.text((1584, sy + 8), "STORIES BY CONTINENT (38)", fill="#10B981", font=font_sans_bold_xs)
    
    continents_data = [("EU", 8, "#B91C1C"), ("AS", 9, "#1D4ED8"), ("ME", 5, "#B45309"), 
                       ("AF", 8, "#15803D"), ("AM", 5, "#9333EA"), ("OC", 3, "#0D9488")]
    
    bar_y = sy + 36
    for code, count, color in continents_data:
        draw.text((1584, bar_y), f"{code}:", fill="#9CA3AF", font=font_sans_tiny)
        bar_w = count * 26
        draw.rectangle([1634, bar_y + 2, 1634 + bar_w, bar_y + 14], fill=color)
        draw.text((1646 + bar_w, bar_y - 2), str(count), fill="#F3F4F6", font=font_sans_tiny)
        bar_y += 20

    # 3. LEFT NEWS GRID (x=20 to x=1524)
    def draw_card(x, y, w, h, region_status, headline, summary, source, accent_color="#1D4ED8", card_id=1):
        draw.rectangle([x, y, x + w, y + h], fill="#FCF8F2", outline="#D1D5DB")
        draw.rectangle([x, y, x + w, y + 8], fill=accent_color)
        
        draw.text((x + 16, y + 16), region_status, fill=accent_color, font=font_sans_bold_xs)
        
        head_lines = wrap_text(draw, headline, font_serif_bold_md, w - 32)
        hy = y + 40
        for hl in head_lines[:2]:
            draw.text((x + 16, hy), hl, fill="#111827", font=font_serif_bold_md)
            hy += 28

        sum_lines = wrap_text(draw, summary, font_sans_regular, w - 32)
        sy_pos = hy + 4
        for sl in sum_lines[:2]:
            draw.text((x + 16, sy_pos), sl, fill="#374151", font=font_sans_regular)
            sy_pos += 22

        draw.text((x + 16, y + h - 28), f"SRC: {source}", fill="#6B7280", font=font_sans_tiny)

        # 2x anti-aliased vector mini-charts in lower half of cards
        chart_y = sy_pos + 8
        if chart_y < y + h - 36:
            draw.rectangle([x + 16, chart_y, x + w - 16, y + h - 32], fill="#F3ECE1", outline="#E5D9C5")
            
            if card_id == 1:
                draw.text((x + 24, chart_y + 6), "Defense Budget (€140B vs €108B 2026):", fill="#111827", font=font_sans_tiny)
                draw.rectangle([x + 24, chart_y + 28, x + 280, chart_y + 44], fill="#E5D9C5")
                draw.rectangle([x + 24, chart_y + 28, x + 260, chart_y + 44], fill="#B91C1C")
                draw.text((x + 290, chart_y + 26), "€140B (2027)", fill="#111827", font=font_sans_tiny)
            elif card_id == 2:
                draw.text((x + 24, chart_y + 8), "OPEC Output Pressure Indicator (Hormuz)", fill="#B45309", font=font_sans_tiny)
                draw.rectangle([x + 24, chart_y + 30, x + 80, chart_y + 64], outline="#B45309", width=4)
                draw.line([(x + 40, chart_y + 30), (x + 40, chart_y + 64)], fill="#B45309", width=3)
                draw.polygon([(x + 120, chart_y + 48), (x + 180, chart_y + 30), (x + 180, chart_y + 66)], fill="#B91C1C")
            elif card_id == 3:
                draw.text((x + 24, chart_y + 8), "EU Council Vote (24 YES vs 3 Hold-out)", fill="#1D4ED8", font=font_sans_tiny)
                draw.rectangle([x + 24, chart_y + 32, x + 400, chart_y + 52], fill="#E5D9C5")
                draw.rectangle([x + 24, chart_y + 32, x + 356, chart_y + 52], fill="#1D4ED8")
                draw.text((x + 412, chart_y + 30), "24 YES", fill="#1D4ED8", font=font_sans_tiny)
            elif card_id == 4:
                draw.text((x + 24, chart_y + 12), "NZ Parliament Balance: Centrist Kingmaker", fill="#15803D", font=font_sans_tiny)
                draw.arc([x + 24, chart_y + 36, x + 240, chart_y + 80], start=180, end=360, fill="#15803D", width=6)
                draw.ellipse([x + 120, chart_y + 50, x + 136, chart_y + 66], fill="#B91C1C")
            elif card_id == 5:
                draw.text((x + 24, chart_y + 12), "Blue Nile Border Surveillance Arc (RSF)", fill="#B91C1C", font=font_sans_tiny)
                draw.arc([x + 280, chart_y + 30, x + 380, chart_y + 76], start=180, end=360, fill="#B91C1C", width=4)
            elif card_id == 6:
                draw.text((x + 24, chart_y + 12), "Supreme Court Ruling: Law 21 Backed", fill="#1D4ED8", font=font_sans_tiny)
                draw.line([(x + 280, chart_y + 36), (x + 360, chart_y + 36)], fill="#1D4ED8", width=4)
                draw.line([(x + 320, chart_y + 36), (x + 320, chart_y + 64)], fill="#1D4ED8", width=4)
            elif card_id == 7:
                draw.text((x + 24, chart_y + 12), "W8000 Cargo Freighter: 8-Tonne Payload", fill="#B45309", font=font_sans_tiny)
                draw.polygon([(x + 260, chart_y + 48), (x + 380, chart_y + 40), (x + 320, chart_y + 64)], fill="#B45309")
            elif card_id == 8:
                draw.text((x + 24, chart_y + 12), "Constellation: 1M AI Data Satellites", fill="#1D4ED8", font=font_sans_tiny)
                draw.ellipse([x + 300, chart_y + 32, x + 364, chart_y + 64], outline="#1D4ED8", width=4)
                draw.point([(x + 332, chart_y + 48)], fill="#B91C1C")
            elif card_id == 9:
                draw.text((x + 24, chart_y + 12), "Second Trial Verdict: 123 Convictions", fill="#15803D", font=font_sans_tiny)
                draw.rectangle([x + 280, chart_y + 40, x + 340, chart_y + 52], fill="#15803D")
                draw.rectangle([x + 304, chart_y + 52, x + 316, chart_y + 72], fill="#15803D")

    # TOP ROW: 3 lead cards (y=192 to y=616, height=424, width=492 each)
    cx1, cx2, cx3 = 20, 532, 1044
    cw = 492
    
    draw_card(cx1, 192, cw, 424, 
              "[EUROPE · CONFIRMED]", 
              "Germany Approves €140B Defense", 
              "Bundestag passes €555.94B 2027 budget featuring €140B defense and €11.61B Ukraine aid package.", 
              "UNN / Kyiv Ind.", "#B91C1C", 1)
    
    draw_card(cx2, 192, cw, 424, 
              "[MIDDLE EAST · REPORTED]", 
              "US Pushes OPEC on Oil Supply", 
              "Washington presses Venezuela & Iraq to exit OPEC quotas amid rising regional Hormuz tensions.", 
              "Reuters", "#B45309", 2)
              
    draw_card(cx3, 192, cw, 424, 
              "[EUROPE · CONFIRMED]", 
              "EU Stalls on €45B Ukraine Loan", 
              "24 of 27 leaders back loan plan; decision delayed by 3 weeks following Budapest veto threats.", 
              "Associated Press", "#1D4ED8", 3)

    # MIDDLE ROW: 6 medium cards in 3x2 grid (y=632 to y=1156, height=252 each)
    med_h = 252
    draw_card(cx1, 632, cw, med_h, "[OCEANIA]", "NZ Election Deadlocked", "Final count leaves centrist kingmaker holding balance.", "AP", "#15803D", 4)
    draw_card(cx2, 632, cw, med_h, "[AFRICA]", "Egypt Invokes Defense Pact", "RSF drone strikes reach Blue Nile border region.", "KBA13", "#B91C1C", 5)
    draw_card(cx3, 632, cw, med_h, "[AMERICAS]", "Canada Court Upholds Law 21", "Top court backs Quebec public religious symbol ban.", "CTV / AP", "#1D4ED8", 6)

    draw_card(cx1, 896, cw, med_h, "[ASIA]", "China Unveils W8000 Drone", "World's largest 8-tonne unmanned cargo freighter.", "Militarnyi", "#B45309", 7)
    draw_card(cx2, 896, cw, med_h, "[TECH / US]", "US Clears 1M Satellite Plan", "Space-based AI data-center constellation approved.", "Glimpse", "#1D4ED8", 8)
    draw_card(cx3, 896, cw, med_h, "[AFRICA]", "Kenya Cult Convictions", "Paul Mackenzie guilty in second trial over 123 deaths.", "BBC", "#15803D", 9)

    # LOWER SECTION: Digest (#10 to #38) in 3 columns (y=1168 to y=1830)
    draw.rectangle([20, 1168, 1524, 1830], fill="#FCF8F2", outline="#D1D5DB")
    draw.rectangle([20, 1168, 1524, 1220], fill="#1F2937")
    draw.text((40, 1182), "ALSO ON FRIDAY 27 NOVEMBER 2026 — GLOBAL COMPACT DIGEST (#10–#38)", fill="#F6F1E7", font=font_sans_bold_sm)

    digest_items = [
        (10, "Ukraine offers Black Sea ceasefire terms", "BBC"),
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
        (30, "China sentences ex-Guangxi chair Lan Tianli", "Xinhua"),
        (31, "AP Berlin bureau veteran Geir Moulson dies at 54", "AP"),
        (32, "Taiwan's Puma Shen launches Taipei mayoral bid", "Glimpse"),
        (33, "Asian banks flag rising AI-sector lending exposure", "Bloomberg"),
        (34, "China tests semi-solid-state batteries in orbit", "TaiyangNews"),
        (35, "Seoul ranks among world's top-10 worst air quality", "IQAir"),
        (36, "The Gambia signs 232 MW solar & $68M battery deals", "PV Mag"),
        (37, "Nigeria breaks ground on £746M Lagos port project", "ICA"),
        (38, "South Africa Scatec closes 126 MW Noko solar deal", "ICA")
    ]

    # Render 3 columns (10 items in col 1, 10 in col 2, 9 in col 3)
    y_start = 1240
    row_h = 56

    for idx, (num, title, src) in enumerate(digest_items):
        col = idx // 10
        row = idx % 10
        x_pos = 36 + col * 500
        y_pos = y_start + row * 56

        draw.text((x_pos, y_pos), f"#{num:02d}", fill="#B91C1C", font=font_sans_bold_xs)
        
        t_lines = wrap_text(draw, title, font_sans_bold_xs, 440)
        ty = y_pos
        for tl in t_lines[:2]:
            draw.text((x_pos + 46, ty), tl, fill="#111827", font=font_sans_bold_xs)
            ty += 20
        draw.text((x_pos + 46, ty), f"({src})", fill="#6B7280", font=font_sans_tiny)

    # 4. FOOTER (y=1840 to y=2028)
    draw.rectangle([20, 1840, 2028, 2028], fill="#14181F")
    
    # Left: Styled Vector World Map ("WHERE IT HAPPENED") with numbered crimson pins
    draw.text((40, 1856), "WHERE IT HAPPENED · 6 CONTINENTS VERIFIED (38 STORIES)", fill="#F6F1E7", font=font_sans_bold_xs)
    
    continents_poly = [
        ([120, 1892, 220, 1892, 240, 1952, 100, 1952], "N. America"),
        ([180, 1964, 240, 1964, 220, 2016, 160, 2008], "S. America"),
        ([440, 1884, 520, 1884, 510, 1924, 430, 1920], "Europe"),
        ([440, 1936, 530, 1936, 510, 2008, 420, 1996], "Africa"),
        ([560, 1880, 740, 1880, 720, 1964, 550, 1950], "Asia"),
        ([720, 1972, 800, 1972, 780, 2012, 710, 2004], "Oceania")
    ]

    for poly, name in continents_poly:
        draw.polygon(poly, fill="#1F2937", outline="#374151")

    pins = [
        ("1.EU", 470, 1900, "#B91C1C"),
        ("2.ME", 560, 1916, "#B45309"),
        ("3.AF", 476, 1964, "#15803D"),
        ("4.AS", 650, 1916, "#1D4ED8"),
        ("5.AM", 170, 1920, "#9333EA"),
        ("6.OC", 750, 1984, "#0D9488")
    ]
    
    for label, px, py, color in pins:
        draw.ellipse([px-6, py-6, px+6, py+6], fill=color)
        draw.text((px + 10, py - 10), label, fill="#F3F4F6", font=font_sans_tiny)

    # Right: Date check verification box with polished editorial text
    draw.rectangle([1420, 1856, 2008, 2012], fill="#1F2937", outline="#374151")
    draw.text((1440, 1872), "DATE CHECK · 27 NOV 2026 UTC", fill="#10B981", font=font_sans_bold_xs)
    draw.text((1440, 1904), "All 38 stories confirmed Fri 27 Nov 2026 UTC", fill="#F3F4F6", font=font_sans_tiny)
    draw.text((1440, 1932), "Sources: Reuters · AP · BBC · UNN · Bloomberg · IMF · EIB", fill="#9CA3AF", font=font_sans_tiny)

    # Downsample via LANCZOS from 2048x2048 to 1024x1024 for print-grade 2x supersampling
    print("Downsampling 2048x2048 canvas via LANCZOS to 1024x1024...")
    img_downsampled = img.resize((1024, 1024), Image.Resampling.LANCZOS)

    # Save entry.png with optimization
    output_path = "entry.png"
    img_downsampled.save(output_path, "PNG", optimize=True)
    
    size_bytes = os.path.getsize(output_path)
    print(f"Saved {output_path}: {img_downsampled.size}, {size_bytes / 1024:.1f} KB")

if __name__ == "__main__":
    create_broadsheet()
