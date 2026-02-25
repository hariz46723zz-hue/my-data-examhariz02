import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# --- CONFIGURATION & THEME ---
st.set_page_config(page_title="Data Analyst Level 4 - Retail Insights", layout="wide")

# Custom CSS เพื่อความทันสมัย
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stButton>button { width: 100%; border-radius: 5px; height: 3em; background-color: #007bff; color: white; }
    .status-card { background-color: white; padding: 20px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
    </style>
    """, unsafe_allow_html=True)

# --- CORE LOGIC: DATA ENGINE ---
def load_and_init_data():
    file_path = 'sales_data.csv'
    if not os.path.exists(file_path):
        # สร้างข้อมูลจำลองตามโครงสร้างโจทย์
        data = pd.DataFrame({
            "Date": ["2023-01-15", "2023-01-15", "2023-01-20", "2023-02-10", "2023-03-05"],
            "Product_ID": ["P001", "P001", "P002", "P003", "P004"],
            "Product_Name": ["Laptop", "Laptop", "Mouse", "Keyboard", "Monitor"],
            "Category": ["IT", "IT", "IT", "IT", "IT"],
            "Quantity": [10, 10, 50, -5, 20], # จงใจใส่ค่าลบและซ้ำเพื่อทดสอบ QA
            "Unit_Price": [25000, 25000, 500, 1200, 5000],
            "Region": ["North", "North", "South", "Central", "East"]
        })
        data.to_csv(file_path, index=False)
    return pd.read_csv(file_path)

df_raw = load_and_init_data()

# --- SIDEBAR NAVIGATION ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/4222/4222023.png", width=100)
    st.title("DA Level 4 System")
    st.markdown("---")
    menu = st.radio("📋 งานที่ต้องปฏิบัติ (Tasks)", [
        "1. ตรวจสอบคุณภาพข้อมูล", 
        "2. ทำความสะอาดข้อมูล", 
        "3. วิเคราะห์เชิงธุรกิจ",
        "4. ออกแบบความปลอดภัย",
        "5. Data Visualization"
    ])
    st.divider()
    st.caption("อ้างอิงโจทย์: วิเคราะห์ข้อมูลยอดขายร้านค้าปลีกออนไลน์")

# --- PAGE 1: VERIFY DATA QUALITY ---
if menu == "1. ตรวจสอบคุณภาพข้อมูล":
    st.header("🔍 1. ตรวจสอบคุณภาพข้อมูล (Verify Data Quality)")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Missing Values", df_raw.isnull().sum().sum())
    with col2:
        st.metric("Duplicate Rows", df_raw.duplicated().sum())
    with col3:
        st.metric("Data Columns", len(df_raw.columns))

    st.subheader("📋 รายละเอียดประเภทข้อมูล (Type Check)")
    st.write(df_raw.dtypes.to_frame(name="Data Type").T)
    
    with st.expander("👀 ดูข้อมูลดิบทั้งหมด (Raw Data)"):
        st.dataframe(df_raw, use_container_width=True)

# --- PAGE 2: DATA CLEANING ---
elif menu == "2. ทำความสะอาดข้อมูล":
    st.header("🧼 2. ทำความสะอาดข้อมูล (Data Cleaning)")
    
    
    if st.button("🚀 เริ่มต้นกระบวนการ Clean ข้อมูลตามเกณฑ์"):
        # 1. ลบข้อมูลซ้ำ
        df_clean = df_raw.drop_duplicates().copy()
        # 2. แก้ไขข้อมูลผิดรูปแบบ (ค่าต้องเป็นบวก)
        df_clean = df_clean[(df_clean['Quantity'] > 0) & (df_clean['Unit_Price'] > 0)]
        # 3. จัดรูปแบบวันที่
        df_clean['Date'] = pd.to_datetime(df_clean['Date'])
        
        st.session_state['df_clean'] = df_clean
        st.success("✅ ทำความสะอาดเสร็จสิ้น: ลบรายการซ้ำและรายการที่ค่าติดลบออกแล้ว")
        st.dataframe(df_clean, use_container_width=True)

# --- PAGE 3: BUSINESS ANALYSIS ---
elif menu == "3. วิเคราะห์เชิงธุรกิจ":
    st.header("📈 3. วิเคราะห์ข้อมูลเพื่อหาข้อสรุป")
    
    if 'df_clean' in st.session_state:
        data = st.session_state['df_clean'].copy()
        data['Total_Sales'] = data['Quantity'] * data['Unit_Price']
        
        # 3.1 ยอดขายรวมต่อเดือน
        st.subheader("🗓️ ยอดขายรวมต่อเดือน")
        data['Month'] = data['Date'].dt.to_period('M').astype(str)
        monthly = data.groupby('Month')['Total_Sales'].sum().reset_index()
        st.table(monthly)

        # 3.2 สินค้าขายดี 5 อันดับ
        st.subheader("🏆 สินค้าขายดีที่สุด 5 อันดับ (ตามจำนวน)")
        top_5 = data.groupby('Product_Name')['Quantity'].sum().sort_values(ascending=False).head(5).reset_index()
        st.table(top_5)

        # 3.4 ข้อเสนอแนะเชิงธุรกิจ
        st.info(f"💡 **สรุปข้อเสนอแนะ:** สินค้าที่สร้างรายได้หลักคือ {top_5.iloc[0]['Product_Name']} ควรขยายสต็อกในพื้นที่ภาค {data.groupby('Region')['Total_Sales'].sum().idxmax()}")
    else:
        st.warning("⚠️ โปรดไปที่เมนู 'ทำความสะอาดข้อมูล' ก่อน")

# --- PAGE 4: DATA SECURITY ---
elif menu == "4. ออกแบบความปลอดภัย":
    st.header("🛡️ 4. การออกแบบความปลอดภัยข้อมูล")
    
    
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("🔑 การกำหนดสิทธิ์ (Access Control)")
        st.markdown("""
        - **Admin:** เข้าถึงและแก้ไขได้ทุกส่วน (Full Access)
        - **Analyst:** อ่านและวิเคราะห์ข้อมูลได้ แต่ลบไม่ได้
        - **Viewer:** ดูได้เฉพาะ Dashboard สรุปผล
        """)
    with c2:
        st.subheader("🚫 การป้องกันข้อมูลรั่วไหล (DLP)")
        st.markdown("""
        - **Data Masking:** ปิดบังข้อมูลส่วนตัวลูกค้า
        - **Audit Logging:** บันทึกประวัติการเข้าใช้งานไฟล์
        - **Encryption:** เข้ารหัสไฟล์ CSV ในระดับ Server
        """)

# --- PAGE 5: VISUALIZATION & PRESENTATION ---
elif menu == "5. Data Visualization":
    st.header("📊 5. การแสดงผลข้อมูลและการนำเสนอ")
    
    if 'df_clean' in st.session_state:
        data = st.session_state['df_clean'].copy()
        data['Total_Sales'] = data['Quantity'] * data['Unit_Price']
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**แนวโน้มยอดขายรายเดือน**")
            fig1, ax1 = plt.subplots()
            data.groupby(data['Date'].dt.strftime('%Y-%m'))['Total_Sales'].sum().plot(kind='line', marker='o', ax=ax1)
            st.pyplot(fig1)
            
        with col2:
            st.write("**เปรียบเทียบยอดขายตามภูมิภาค**")
            fig2, ax2 = plt.subplots()
            sns.barplot(data=data, x='Region', y='Total_Sales', ax=ax2, palette='magma')
            st.pyplot(fig2)

        st.divider()
        st.subheader("🎤 บทสรุปการนำเสนอใน 5 นาที")
        st.success("""
        1. **สถานะข้อมูล:** ข้อมูลผ่านการ Clean และพร้อมใช้งาน 100%
        2. **Insight:** ยอดขายมีการเติบโตในโซน North เป็นพิเศษ
        3. **Action:** แนะนำให้ทำแคมเปญส่งเสริมการขายกลุ่มสินค้าไอทีในไตรมาสถัดไป
        """)
    else:
        st.error("⚠️ ข้อมูลยังไม่พร้อมแสดงผล กรุณากลับไปขั้นตอนที่ 2")