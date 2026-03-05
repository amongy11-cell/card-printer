import streamlit as st
from PIL import Image, ImageDraw, ImageFont, IoBase
import io
import math
import os

# إعداد الصفحة
st.set_page_config(page_title="🖨️ برنامج طباعة الكروت الاحترافي", page_icon="💳", layout="wide")

# تعريف الثوابت
STANDARD_CARD_W = 85.6
STANDARD_CARD_H = 53.98
A4_WIDTH_MM = 210
A4_HEIGHT_MM = 297

def mm_to_px(mm, dpi):
    return int(mm * dpi / 25.4)

def create_grid_page(image_path, dpi, margin_mm, spacing_mm, card_w_mm, card_h_mm, show_lines=True):
    """إنشاء صفحة الطباعة"""
    
    # أحجام الصفحة بالكارت
    page_w_mm, page_h_mm = A4_WIDTH_MM, A4_HEIGHT_MM
    
    # التحويل لبكسل
    card_w_px = mm_to_px(card_w_mm, dpi)
    card_h_px = mm_to_px(card_h_mm, dpi)
    margin_px = mm_to_px(margin_mm, dpi)
    spacing_px = mm_to_px(spacing_mm, dpi)
    
    page_w_px = mm_to_px(page_w_mm, dpi)
    page_h_px = mm_to_px(page_h_mm, dpi)
    
    # مساحة العمل المتاحة
    avail_w = page_w_px - 2 * margin_px
    avail_h = page_h_px - 2 * margin_px
    
    # حساب عدد الكروت
    cols = int((avail_w + spacing_px) / (card_w_px + spacing_px))
    rows = int((avail_h + spacing_px) / (card_h_px + spacing_px))
    
    if cols <= 0 or rows <= 0:
        return None, 0, 0
    
    total = cols * rows
    
    # فتح الصورة وتجهيزها
    img = Image.open(image_path)
    
    # إذا كانت الصورة شفافة (RGBA) نضيف خلفية بيضاء
    if img.mode == 'RGBA':
        bg = Image.new("RGB", img.size, (255, 255, 255))
        bg.paste(img, mask=img.split()[3])  # استخدام الشفافية
        img = bg
        
    # تصغير الحجم المناسب للكارت مع الحفاظ على الجودة
    img_resized = img.resize((card_w_px, card_h_px), Image.Resampling.LANCZOS)
    
    # إنشاء الصفحة البيضاء
    page = Image.new("RGB", (page_w_px, page_h_px), "#ffffff")
    draw = ImageDraw.Draw(page)
    
    # حساب نقطة البداية لتوسيط الشبكة
    total_grid_w = cols * card_w_px + (cols - 1) * spacing_px
    total_grid_h = rows * card_h_px + (rows - 1) * spacing_px
    start_x = (page_w_px - total_grid_w) // 2
    start_y = (page_h_px - total_grid_h) // 2
    
    # رسم الكروت
    for r in range(rows):
        for c in range(cols):
            x = start_x + c * (card_w_px + spacing_px)
            y = start_y + r * (card_h_px + spacing_px)
            
            # دمج الكارت مع الصفحة
            page.paste(img_resized, (x, y))
            
            # خطوط القص (Crop Marks)
            if show_lines:
                # حجم الخط (معتمد على DPI)
                line_len = max(3, int(5 * dpi / 150))
                draw.line([(x, y), (x, y + line_len)], fill="#00ff00", width=1)
                draw.line([(x, y), (x + line_len, y)], fill="#00ff00", width=1)
                
                draw.line([(x + card_w_px, y), (x + card_w_px, y + line_len)], fill="#00ff00", width=1)
                draw.line([(x + card_w_px, y), (x + card_w_px - line_len, y)], fill="#00ff00", width=1)
                
                draw.line([(x, y + card_h_px), (x, y + card_h_px + line_len)], fill="#00ff00", width=1)
                draw.line([(x, y + card_h_px), (x + line_len, y + card_h_px)], fill="#00ff00", width=1)
                
                draw.line([(x + card_w_px, y + card_h_px), (x + card_w_px, y + card_h_px - line_len)], fill="#00ff00", width=1)
                draw.line([(x + card_w_px, y + card_h_px), (x + card_w_px - line_len, y + card_h_px)], fill="#00ff00", width=1)

    return page, total, rows, cols


# ============================================
# واجهة المستخدم
# ============================================

st.title("🖨️ برنامج طباعة الكروت والبطاقات")
st.markdown("قم برفع تصميمك واضغط حفظ لتنزيل الصفحة جاهزة للطباعة!")

with st.sidebar:
    st.header("⚙️ الإعدادات")
    
    col1, col2 = st.columns(2)
    with col1:
        card_type = st.selectbox(
            "نوع الكارت",
            ["فيزا (CVC)", "كارت أعمال"],
            index=0
        )
        if card_type == "فيزا (CVC)":
            card_w = STANDARD_CARD_W
            card_h = STANDARD_CARD_H
        else:
            card_w = 90.0
            card_h = 55.0
            
    with col2:
        custom_size = st.checkbox("تعديل الأبعاد يدوياً")
        
    if custom_size:
        card_w = st.number_input("العرض (مم)", value=85.6, step=0.1)
        card_h = st.number_input("الارتفاع (مم)", value=53.98, step=0.1)

    st.divider()
    
    dpi = st.slider("جودة الطباعة (DPI)", min_value=150, max_value=600, value=300, step=50)
    margin = st.slider("الهامش الداخلي (مم)", min_value=0.0, max_value=20.0, value=5.0, step=0.5)
    spacing = st.slider("المسافة بين الكروت (مم)", min_value=0.0, max_value=10.0, value=2.0, step=0.5)
    
    show_lines = st.checkbox("❌ خطوط قص خضراء", value=True)

st.divider()

# رفع الملف
uploaded_file = st.file_uploader("📁 اختر صورة التصميم هنا", type=["png", "jpg", "jpeg"])

if uploaded_file is not None:
    # عرض الصورة الأصلية
    col_img, col_stats = st.columns([3, 1])
    
    with col_img:
        with st.expander("👁️ معاينة الصورة الأصلية"):
            display_image = Image.open(uploaded_file)
            st.image(display_image, caption="الصورة المدخلة", use_container_width=True)
    
    # زر المعالجة
    st.info("💡 قم بتحميل الصورة أولاً ثم اضغط زر التحضير.")
    
    btn_generate = st.button("🔥 تجهيز الطباعة الآن", type="primary")
    
    if btn_generate:
        try:
            # إظهار مؤشر تحميل
            with st.spinner('جاري إعداد شبكة الطباعة...'):
                result_page, total_rows, total_cols = create_grid_page(
                    uploaded_file, 
                    dpi, 
                    margin, 
                    spacing, 
                    card_w, 
                    card_h, 
                    show_lines
                )
            
            if result_page:
                # تحديث الإحصائيات
                info_html = f"""
                <div style="text-align:center; padding:10px; background:#e8f5e9; border-radius:5px;">
                    <h3>✅ تم النجاح!</h3>
                    <p>عدد الكروت الكلية: <b>{total_rows}</b> | الأبعاد: <b>{int(total_rows * card_w)} × {int(total_rows * card_h)}</b></p>
                </div>
                """
                st.markdown(info_html, unsafe_allow_html=True)
                
                # المعاينة النهائية (مخفضة للحجم لكي تعمل بسرعة على المتصفح)
                final_small = result_page.copy()
                final_small.thumbnail((800, 1200)) # تصغير للمعاينة
                
                st.image(final_small, caption="معاينة الصفحة الجاهزة (ضغط عالي)", use_container_width=True)
                
                # تجهيز للتنزيل
                buffer = io.BytesIO()
                filename_base = os.path.splitext(uploaded_file.name)[0]
                
                # اختيار تنسيق الحفظ
                file_format = st.radio("صيغة الحفظ", ["PNG (صورة)", "PDF (مستند)"])
                
                ext = ".png"
                mime = "image/png"
                
                if file_format == "PDF":
                    ext = ".pdf"
                    mime = "application/pdf"
                    # تحويل PDF يحتاج معالجة خاصة أحياناً، لكن Pillow يدعمه
                    result_page.save(buffer, format="PDF", resolution=dpi)
                else:
                    result_page.save(buffer, format="PNG", dpi=(dpi, dpi))

                # زر التحميل
                st.download_button(
                    label=f"💾 تحميل الملف ({ext.upper()})",
                    data=buffer.getvalue(),
                    file_name=f"{filename_base}_print_card{ext}",
                    mime=mime,
                    key="download_btn",
                    use_container_width=True
                )
            else:
                st.error("❌ حدث خطأ أثناء التهيئة. تأكد أن الأبعاد مناسبة لحجم الصفحة.")

        except Exception as e:
            st.error(f"خطأ تقني: {str(e)}")
else:
    st.markdown("""
    <div style="text-align:center; color:#888; padding:50px;">
        📷 <br> ضع صورتك هنا وسيتم تحويلها تلقائياً
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")
st.caption("برنامح مجاني ومفتوح المصدر | تم بناؤه باستخدام Streamlit & Python")