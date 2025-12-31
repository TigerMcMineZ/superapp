import streamlit as st
from docxtpl import DocxTemplate
from io import BytesIO
import datetime
import time

# ส่วนของ Selenium (หุ่นยนต์)
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# --- ตั้งค่าหน้าเว็บ ---
st.set_page_config(page_title="Police Super App", layout="wide", page_icon="👮‍♂️")
st.title("👮‍♂️ Police Super App (รวมร่าง)")
st.caption("กรอกครั้งเดียว: ได้ทั้งไฟล์ Word 📝 และ หุ่นยนต์กรอกเว็บ 🤖")

# --- ฟังก์ชั่นแปลงวันที่เป็นไทย (สำหรับ Word) ---
def thai_date(date_obj):
    months = [
        "มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน",
        "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"
    ]
    return f"{date_obj.day} {months[date_obj.month - 1]} {date_obj.year + 543}"

# --- ฟังก์ชั่นเลือก Location (สำหรับหุ่นยนต์) ---
def select_location_step(driver, prov_id, dist_span_id, sub_span_id, prov_val, dist_val, sub_val):
    wait = WebDriverWait(driver, 15)
    
    # 1. เลือกจังหวัด
    st.text(f"📍 เลือกจังหวัด: {prov_val}")
    prov_elem = wait.until(EC.element_to_be_clickable((By.ID, prov_id)))
    Select(prov_elem).select_by_visible_text(prov_val)
    time.sleep(3) # รอช่องเก่าหาย
    
    # 2. เลือกอำเภอ (XPath หาช่อง Select ใหม่)
    st.text(f"   ↳ เลือกอำเภอ: {dist_val}")
    dist_xpath = f"//*[@id='{dist_span_id}']/select"
    dist_elem = wait.until(EC.presence_of_element_located((By.XPATH, dist_xpath)))
    Select(dist_elem).select_by_visible_text(dist_val)
    time.sleep(3)
    
    # 3. เลือกตำบล
    st.text(f"   ↳ เลือกตำบล: {sub_val}")
    sub_xpath = f"//*[@id='{sub_span_id}']/select"
    sub_elem = wait.until(EC.presence_of_element_located((By.XPATH, sub_xpath)))
    Select(sub_elem).select_by_visible_text(sub_val)

# =========================================================
# ส่วนฟอร์มรับข้อมูล (รวมทุกอย่างไว้ที่นี่)
# =========================================================
with st.form("main_form"):
    st.success("📝 กรอกข้อมูลผู้ต้องหา")
    
    # --- 1. ข้อมูลส่วนตัว ---
    c1, c2, c3 = st.columns(3)
    fname = c1.text_input("ชื่อจริง", "นายสมชาย")
    lname = c2.text_input("นามสกุล", "สายเมา")
    id_card = c3.text_input("เลขบัตรประชาชน", "1234567890123")
    
    c4, c5, c6 = st.columns(3)
    gender = c4.selectbox("เพศ", ["ชาย", "หญิง"])
    age = c5.text_input("อายุ", "45")
    job = c6.text_input("อาชีพ", "รับจ้างทั่วไป")
    
    # --- 2. ที่อยู่ ---
    st.markdown("---")
    st.info("🏠 ที่อยู่ตามบัตรประชาชน")
    a1, a2 = st.columns(2)
    address_no = a1.text_input("บ้านเลขที่/หมู่บ้าน", "99/1")
    moo = a2.text_input("หมู่ที่", "1")
    
    a3, a4, a5 = st.columns(3)
    province = a3.text_input("จังหวัด (ที่อยู่)", "สุพรรณบุรี")
    amphoe = a4.text_input("อำเภอ (ที่อยู่)", "หนองหญ้าไซ")
    tambon = a5.text_input("ตำบล (ที่อยู่)", "หนองหญ้าไซ")
    
    phone = st.text_input("เบอร์โทรศัพท์", "0812345678")

    # --- 3. ข้อมูลการจับกุม ---
    st.markdown("---")
    st.info("🚔 ข้อมูลการจับกุม")
    d1, d2, d3, d4 = st.columns(4)
    # รับค่าวันที่แบบ Date Picker เพื่อความง่ายใน Word
    arrest_date_obj = d1.date_input("วันที่จับ (ปฏิทิน)", datetime.date.today())
    
    # รับค่าแบบ Dropdown เพื่อความง่ายในหุ่นยนต์
    arrest_day_str = str(arrest_date_obj.day)
    arrest_month_list = ["มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน", "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"]
    arrest_month_str = arrest_month_list[arrest_date_obj.month - 1]
    arrest_year_str = str(arrest_date_obj.year + 543)
    
    t1, t2 = st.columns(2)
    arrest_hour = t1.text_input("เวลาจับ (ชม.)", "21")
    arrest_min = t2.text_input("เวลาจับ (นาที.)", "30")
    
    arrest_place = st.text_input("สถานที่จับกุม (จุดที่ตั้งด่าน)", "ด่านตรวจหน้าวัดหนองหญ้าไซ")
    
    st.write("📍 **สถานที่จับ (ระบุพิกัดสำหรับหุ่นยนต์)**")
    p1, p2, p3 = st.columns(3)
    arr_prov = p1.text_input("จ. ที่จับ", "สุพรรณบุรี")
    arr_amp = p2.text_input("อ. ที่จับ", "หนองหญ้าไซ")
    arr_tam = p3.text_input("ต. ที่จับ", "แจงงาม")

    charge = st.text_area("ข้อหา", "ขับขี่รถในขณะเมาสุรา หรือของเมาอย่างอื่น")

    # --- 4. ปลายทาง ---
    st.markdown("---")
    st.info("🏢 สถานที่ควบคุมตัว (ปลายทาง)")
    control_place = st.text_input("สถานที่คุมตัว", "สภ.หนองหญ้าไซ")
    cp1, cp2, cp3 = st.columns(3)
    con_prov = cp1.text_input("จ. ปลายทาง", "สุพรรณบุรี")
    con_amp = cp2.text_input("อ. ปลายทาง", "หนองหญ้าไซ")
    con_tam = cp3.text_input("ต. ปลายทาง", "หนองหญ้าไซ")

    # --- 5. เจ้าหน้าที่ ---
    st.markdown("---")
    st.info("👮‍♂️ เจ้าหน้าที่ชุดจับกุม")
    # แยกยศ ชื่อ นามสกุล เพื่อความยืดหยุ่น
    police_rank = st.text_input("ยศ (เช่น ร.ต.อ.)", "ร.ต.อ.")
    police_fullname = st.text_input("ชื่อ-สกุล", "ประสิทธิชัย เพชรปานกัน")
    police_pos = st.text_input("ตำแหน่ง", "รอง สว(จร.)")
    police_phone = st.text_input("เบอร์โทร", "089-8373732")
    
    # เพิ่มส่วนผู้บันทึก/พยาน (สำหรับ Word)
    with st.expander("คลิกเพื่อแก้ชื่อ ผู้บันทึก/พยาน (สำหรับไฟล์ Word)"):
        rc1, rc2, rc3 = st.columns(3)
        recorder_rank = rc1.text_input("ยศ (ผู้บันทึก)", "ส.ต.ท.")
        recorder_name = rc2.text_input("ชื่อ (ผู้บันทึก)", "กษิดิศ ทองแก้ว")
        recorder_pos = rc3.text_input("ตำแหน่ง (ผู้บันทึก)", "ผบ.หมู่(ป.)ฯ")

        wt1, wt2, wt3 = st.columns(3)
        witness_rank = wt1.text_input("ยศ (พยาน)", "ด.ต.")
        witness_name = wt2.text_input("ชื่อ (พยาน)", "เฉลิม สีทน")
        witness_pos = wt3.text_input("ตำแหน่ง (พยาน)", "ผบ.หมู่(ป.)ฯ")

    # ปุ่มยืนยันข้อมูล
    submitted = st.form_submit_button("✅ ยืนยันข้อมูล (กดเพื่อไปต่อ)")

# =========================================================
# ส่วนประมวลผล (เมื่อกดปุ่มยืนยัน)
# =========================================================
if submitted:
    # เก็บข้อมูลลง Session State (เพื่อให้กดปุ่มแยกได้โดยข้อมูลไม่หาย)
    st.session_state['data_ready'] = True
    
    # เตรียมข้อมูลสำหรับ Word (Mapping variables)
    st.session_state['word_context'] = {
        'suspect_name':     f"{fname} {lname}",
        'suspect_age':      age,
        'suspect_id':       id_card,
        'suspect_address':  f"บ้านเลขที่ {address_no} หมู่ {moo} ต.{tambon} อ.{amphoe} จ.{province}",
        'arrest_date':      thai_date(arrest_date_obj),
        'arrest_time':      f"{arrest_hour}:{arrest_min}",
        'arrest_location':  arrest_place,
        'charge':           charge,
        'officer_rank':     police_rank,
        'officer_name':     police_fullname,
        'officer_pos':      police_pos,
        'officer_phone':    police_phone,
        'recorder_rank':    recorder_rank,
        'recorder_name':    recorder_name,
        'recorder_pos':     recorder_pos,
        'witness_rank':     witness_rank,
        'witness_name':     witness_name,
        'witness_pos':      witness_pos
    }

    # เตรียมข้อมูลสำหรับ Robot
    st.session_state['robot_data'] = {
        'fname': fname, 'lname': lname, 'id_card': id_card, 'gender': gender,
        'age': age, 'job': job, 'address_no': address_no, 'moo': moo,
        'province': province, 'amphoe': amphoe, 'tambon': tambon, 'phone': phone,
        'arrest_day': arrest_day_str, 'arrest_month': arrest_month_str, 'arrest_year': arrest_year_str,
        'arrest_hour': arrest_hour, 'arrest_min': arrest_min,
        'arrest_place': arrest_place,
        'arr_prov': arr_prov, 'arr_amp': arr_amp, 'arr_tam': arr_tam,
        'charge': charge,
        'control_place': control_place,
        'con_prov': con_prov, 'con_amp': con_amp, 'con_tam': con_tam,
        'police_name': f"{police_rank} {police_fullname}",
        'police_pos': police_pos, 'police_phone': police_phone
    }

# =========================================================
# ส่วนแสดงปุ่มคำสั่ง (แสดงเฉพาะเมื่อยืนยันข้อมูลแล้ว)
# =========================================================
if st.session_state.get('data_ready'):
    st.divider()
    st.header("🎯 เลือกการทำงาน")
    
    col_word, col_robot = st.columns(2)
    
    # --- ปุ่มที่ 1: สร้างไฟล์ Word ---
    with col_word:
        st.subheader("1. เอกสาร Word")
        # สร้างไฟล์ในหน่วยความจำ
        def make_doc(template_name, context_data):
            doc = DocxTemplate(template_name)
            doc.render(context_data)
            bio = BytesIO()
            doc.save(bio)
            bio.seek(0)
            return bio

        try:
            # สร้างไฟล์เตรียมไว้เลย
            ctx = st.session_state['word_context']
            file_22 = make_doc("template_22.docx", ctx)
            file_23 = make_doc("template_23.docx", ctx)
            
            st.download_button(
                label="📥 ดาวน์โหลด แจ้งนายอำเภอ (22)",
                data=file_22,
                file_name=f"22_{ctx['suspect_name']}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
            st.download_button(
                label="📥 ดาวน์โหลด บันทึกควบคุม (23)",
                data=file_23,
                file_name=f"23_{ctx['suspect_name']}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
        except Exception as e:
            st.error(f"ไม่พบไฟล์ Template: {e}")

    # --- ปุ่มที่ 2: เรียกหุ่นยนต์ ---
    with col_robot:
        st.subheader("2. หุ่นยนต์กรอกเว็บ")
        if st.button("🚀 เปิดหุ่นยนต์ (Run Robot)"):
            st.info("🤖 กำลังเริ่มภารกิจ... เปิด Chrome")
            data = st.session_state['robot_data']
            
            try:
                # 1. เปิด Browser
                options = webdriver.ChromeOptions()
                options.add_experimental_option("detach", True)
                driver = webdriver.Chrome(options=options, service=Service(ChromeDriverManager().install()))
                
                # 2. เข้าหน้าแรก & กดปุ่ม
                driver.get("https://ptd.ago.go.th/index.php")
                wait = WebDriverWait(driver, 5)

                try:
                    pre_login_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(@onclick, 'toggleLoginPost')]")))
                    pre_login_btn.click()
                    time.sleep(1)
                except:
                    pass

                # 3. Login
                try:
                    WebDriverWait(driver, 3).until(EC.visibility_of_element_located((By.NAME, "user_name")))
                    driver.find_element(By.NAME, "user_name").send_keys("org1343")
                    driver.find_element(By.NAME, "password").send_keys("Nys72240")
                    driver.find_element(By.XPATH, "//button[@type='submit']").click()
                except:
                    pass

                # 4. หน้าฟอร์ม
                driver.get("https://ptd.ago.go.th/add_report.php?the_id=-1")
                WebDriverWait(driver, 60).until(EC.presence_of_element_located((By.NAME, "case_first_name")))
                
                # 5. กรอกข้อมูล
                driver.find_element(By.NAME, "case_first_name").send_keys(data['fname'])
                driver.find_element(By.NAME, "case_last_name").send_keys(data['lname'])
                driver.find_element(By.NAME, "case_idcard").send_keys(data['id_card'])
                Select(driver.find_element(By.NAME, "case_gender")).select_by_visible_text(data['gender'])
                driver.find_element(By.NAME, "case_age").send_keys(data['age'])
                driver.find_element(By.NAME, "case_occupation").send_keys(data['job'])
                
                driver.find_element(By.NAME, "case_person_address").send_keys(data['address_no'])
                driver.find_element(By.NAME, "case_person_moo").send_keys(data['moo'])
                
                # เลือกที่อยู่
                select_location_step(driver, "province_code", "div_district_code", "div_subdistrict_code", data['province'], data['amphoe'], data['tambon'])
                
                driver.find_element(By.NAME, "case_person_phone").send_keys(data['phone'])
                
                # วันเวลา
                Select(driver.find_element(By.NAME, "case_arrested_datetime_day")).select_by_visible_text(data['arrest_day'])
                Select(driver.find_element(By.NAME, "case_arrested_datetime_month")).select_by_visible_text(data['arrest_month'])
                Select(driver.find_element(By.NAME, "case_arrested_datetime_year")).select_by_visible_text(data['arrest_year'])
                Select(driver.find_element(By.NAME, "case_arrested_datetime_hour")).select_by_visible_text(data['arrest_hour'])
                Select(driver.find_element(By.NAME, "case_arrested_datetime_minute")).select_by_visible_text(data['arrest_min'])
                
                driver.find_element(By.ID, "case_imprisoned_address").send_keys(data['arrest_place'])
                
                # สถานที่จับ
                select_location_step(driver, "province_code_2", "div_district_code_2", "div_subdistrict_code_2", data['arr_prov'], data['arr_amp'], data['arr_tam'])
                
                driver.find_element(By.NAME, "case_person_charge").send_keys(data['charge'])
                
                # ปลายทาง
                driver.find_element(By.NAME, "case_arrested_address").send_keys(data['control_place'])
                select_location_step(driver, "province_code_1", "div_district_code_1", "div_subdistrict_code_1", data['con_prov'], data['con_amp'], data['con_tam'])

                # เจ้าหน้าที่
                driver.find_element(By.NAME, "case_submitted_by_name").send_keys(data['police_name'])
                driver.find_element(By.NAME, "case_arrested_by_position").send_keys(data['police_pos'])
                driver.find_element(By.NAME, "case_arrested_by_telephone").send_keys(data['police_phone'])

                st.balloons()
                st.success("✅ ภารกิจเสร็จสิ้น!")

            except Exception as e:
                st.error(f"❌ Error: {e}")