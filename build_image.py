import os
import shutil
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

def create_broadsheet():
    width, height = 1024, 1024
    img = Image.new("RGB", (width, height), color="#F6F1E7")
    draw = ImageDraw.Draw(img)

    # Fonts
    font_serif_bold_lg = get_font("DejaVuSerif-Bold.ttf", 18)
    font_serif_bold_md = get_font("DejaVuSerif-Bold.ttf", 13)
    font_sans_bold_sm = get_font("DejaVuSans-Bold.ttf", 11)
    font_sans_bold_xs = get_font("DejaVuSans-Bold.ttf", 9)
    font_sans_regular = get_font("DejaVuSans.ttf", 9)
    font_sans_tiny = get_font("DejaVuSans.ttf", 8)

    # 1. MASTHEAD (~76px: y=10 to y=88)
    draw.rectangle([10, 10, 1014, 88], fill="#14181F")
    
    # Title
    draw.text((20, 14), "FRIDAY 27 NOVEMBER 2026 — THE WORLD IN ONE DAY", fill="#F6F1E7", font=font_serif_bold_lg)
    
    # Subtitle with exact story count (24 stories)
    draw.text((20, 36), "24 VERIFIED GLOBAL STORIES · 6 CONTINENTS · ALL EVENTS 27 NOV 2026 UTC", fill="#B91C1C", font=font_sans_bold_xs)
    
    # Regional count strip & timeline bar
    strip_text = "Europe 7 | Middle East 5 | Africa 5 | Asia 6 | Americas 4 | Oceania 3"
    draw.text((20, 52), strip_text, fill="#D1D5DB", font=font_sans_tiny)
    
    timeline_text = "TIMELINE: 00:00 NZ Deadlock -> 06:00 Australia 5GW -> 12:00 EU Loan -> 16:00 US OPEC -> 20:00 Germany €140B"
    draw.text((430, 52), timeline_text, fill="#9CA3AF", font=font_sans_tiny)

    # Divider line
    draw.line([(10, 92), (1014, 92)], fill="#B91C1C", width=2)

    # 2. MAIN BODY (y=96 to y=915)
    # --- RIGHT SIDEBAR: THE DAY IN NUMBERS ---
    draw.rectangle([772, 96, 1014, 915], fill="#111827")
    draw.rectangle([772, 96, 1014, 126], fill="#B91C1C")
    draw.text((785, 104), "THE DAY IN NUMBERS", fill="#FFFFFF", font=font_sans_bold_sm)

    stats = [
        ("€140B", "Germany 2027 defense budget & aid"),
        ("€45B", "EU Ukraine loan delayed 3 weeks"),
        ("1,000,000", "US-approved orbital AI satellites"),
        ("5 GW", "Australia renewable energy tender"),
        ("10M+", "India HPV vaccine doses (WHO)"),
        ("+1.8%", "Stoxx 600 tariff relief rally"),
        ("123", "Extra convictions Kenyan cult leader")
    ]

    sy = 138
    for val, desc in stats:
        draw.rectangle([782, sy, 1004, sy + 64], fill="#1F2937", outline="#374151")
        draw.text((792, sy + 6), val, fill="#F59E0B", font=font_serif_bold_lg)
        
        words = desc.split()
        line1 = " ".join(words[:3])
        line2 = " ".join(words[3:])
        draw.text((792, sy + 28), line1, fill="#F3F4F6", font=font_sans_regular)
        if line2:
            draw.text((792, sy + 40), line2, fill="#9CA3AF", font=font_sans_tiny)
        sy += 70

    # --- LEFT NEWS GRID ---
    def draw_card(x, y, w, h, region_status, headline, summary, source, accent_color="#1D4ED8"):
        draw.rectangle([x, y, x + w, y + h], fill="#FCF8F2", outline="#D1D5DB")
        draw.rectangle([x, y, x + w, y + 4], fill=accent_color)
        
        draw.text((x + 8, y + 10), region_status, fill=accent_color, font=font_sans_bold_xs)
        draw.text((x + 8, y + 24), headline, fill="#111827", font=font_serif_bold_md)
        
        # Clean word wrap for summary
        words = summary.split()
        l1, l2, l3 = [], [], []
        for word in words:
            if len(" ".join(l1 + [word])) < 46:
                l1.append(word)
            elif len(" ".join(l2 + [word])) < 46:
                l2.append(word)
            else:
                l3.append(word)
        
        ty = y + 42
        if l1:
            draw.text((x + 8, ty), " ".join(l1), fill="#374151", font=font_sans_regular)
            ty += 12
        if l2:
            draw.text((x + 8, ty), " ".join(l2), fill="#374151", font=font_sans_regular)
            ty += 12
        if l3:
            draw.text((x + 8, ty), " ".join(l3), fill="#374151", font=font_sans_regular)
            
        draw.text((x + 8, y + h - 16), f"SOURCE: {source}", fill="#6B7280", font=font_sans_tiny)

    # TOP ROW: 3 lead cards (y=98 to y=308, height=210, width=244 each)
    cx1, cx2, cx3 = 10, 264, 518
    cw = 244
    
    draw_card(cx1, 98, cw, 210, 
              "[EUROPE · CONFIRMED]", 
              "Germany Approves €140B Defense", 
              "Bundestag passes €555.94B 2027 budget featuring €140B defense and €11.61B Ukraine aid package.", 
              "UNN / Kyiv Independent", "#B91C1C")
    
    draw_card(cx2, 98, cw, 210, 
              "[MIDDLE EAST · REPORTED]", 
              "US Pushes OPEC on Oil Supply", 
              "Washington presses Venezuela & Iraq to exit OPEC quotas amid rising regional Hormuz tensions.", 
              "Reuters", "#B45309")
              
    draw_card(cx3, 98, cw, 210, 
              "[EUROPE · CONFIRMED]", 
              "EU Stalls on €45B Ukraine Loan", 
              "24 of 27 leaders back loan plan; decision delayed by 3 weeks following Budapest veto threats.", 
              "Associated Press", "#1D4ED8")

    # MIDDLE ROW: 6 medium cards in 3x2 grid (y=318 to y=575)
    med_h = 124
    draw_card(cx1, 318, cw, med_h, "[OCEANIA]", "NZ Election Deadlocked", "Final count leaves centrist kingmaker holding balance.", "AP", "#15803D")
    draw_card(cx2, 318, cw, med_h, "[AFRICA]", "Egypt Invokes Defense Pact", "RSF drone strikes reach Blue Nile border region.", "KBA13", "#B91C1C")
    draw_card(cx3, 318, cw, med_h, "[AMERICAS]", "Canada Court Upholds Law 21", "Top court backs Quebec public religious symbol ban.", "CTV / AP", "#1D4ED8")

    draw_card(cx1, 450, cw, med_h, "[ASIA]", "China Unveils W8000 Drone", "World's largest 8-tonne unmanned cargo freighter.", "Militarnyi", "#B45309")
    draw_card(cx2, 450, cw, med_h, "[TECH / US]", "US Clears 1M Satellite Plan", "Space-based AI data-center constellation approved.", "Glimpse", "#1D4ED8")
    draw_card(cx3, 450, cw, med_h, "[AFRICA]", "Kenya Cult Convictions", "Paul Mackenzie guilty in second trial over 123 deaths.", "BBC", "#15803D")

    # LOWER SECTION: Digest (#10 to #24) in 3 columns (y=584 to y=915)
    draw.rectangle([10, 584, 762, 915], fill="#FCF8F2", outline="#D1D5DB")
    draw.rectangle([10, 584, 762, 610], fill="#1F2937")
    draw.text((20, 592), "ALSO ON FRIDAY 27 NOVEMBER 2026 — GLOBAL COMPACT DIGEST (#10–#24)", fill="#F6F1E7", font=font_sans_bold_sm)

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
        (21, "India bans sugar exports & unveils PRAHAAR missile", "DD News"),
        (22, "Japan gains Indian Type-25 missile test access", "Nikkei"),
        (23, "Canada lists Mackenzie Valley Highway priority", "PMO"),
        (24, "Australia opens 5 GW renewable energy tender", "PV Tech")
    ]

    y_start = 620
    for idx, (num, title, src) in enumerate(digest_items):
        col = idx // 5
        row = idx % 5
        x_pos = 20 + col * 248
        y_pos = y_start + row * 56

        draw.text((x_pos, y_pos), f"#{num:02d}", fill="#B91C1C", font=font_sans_bold_xs)
        
        words = title.split()
        t1, t2 = [], []
        for w in words:
            if len(" ".join(t1 + [w])) < 34:
                t1.append(w)
            else:
                t2.append(w)
        
        draw.text((x_pos + 28, y_pos), " ".join(t1), fill="#111827", font=font_sans_bold_xs)
        if t2:
            draw.text((x_pos + 28, y_pos + 12), " ".join(t2), fill="#374151", font=font_sans_tiny)
        draw.text((x_pos + 28, y_pos + 24), f"({src})", fill="#6B7280", font=font_sans_tiny)

    # 3. FOOTER (~95px: y=920 to y=1014)
    draw.rectangle([10, 920, 1014, 1014], fill="#14181F")
    
    # Left: Map / Where it happened
    draw.text((20, 928), "WHERE IT HAPPENED · 6 CONTINENTS VERIFIED", fill="#F6F1E7", font=font_sans_bold_xs)
    
    pins = [
        ("1. Europe", 60, 952, "#B91C1C"),
        ("2. Mid-East", 160, 952, "#B45309"),
        ("3. Africa", 260, 952, "#15803D"),
        ("4. Asia", 360, 952, "#1D4ED8"),
        ("5. Americas", 480, 952, "#9333EA"),
        ("6. Oceania", 600, 952, "#0D9488"),
    ]
    for label, px, py, color in pins:
        draw.ellipse([px, py, px + 8, py + 8], fill=color)
        draw.text((px + 12, py - 1), label, fill="#D1D5DB", font=font_sans_tiny)

    # Right: Date check verification box with polished editorial text
    draw.rectangle([710, 928, 1004, 1004], fill="#1F2937", outline="#374151")
    draw.text((722, 936), "DATE CHECK · 27 NOV 2026 UTC", fill="#10B981", font=font_sans_bold_xs)
    draw.text((722, 952), "All stories confirmed 27 Nov 2026 UTC", fill="#F3F4F6", font=font_sans_tiny)
    draw.text((722, 966), "Sources: Reuters · AP · BBC · UNN · IMF · EIB", fill="#9CA3AF", font=font_sans_tiny)

    # Save entry.png
    output_path = "entry.png"
    img.save(output_path, "PNG", optimize=True)
    
    size_bytes = os.path.getsize(output_path)
    print(f"Saved {output_path}: {img.size}, {size_bytes / 1024:.1f} KB")

if __name__ == "__main__":
    create_broadsheet()
