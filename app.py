import streamlit as st

st.set_page_config(page_title="სტუდენტების მართვა", page_icon="🎓", layout="wide")

CITIES = ["თბილისი", "ქუთაისი", "ბათუმი", "რუსთავი", "ზუგდიდი", "გორი", "თელავი", "სხვა"]
LANGUAGES = ["Python", "JavaScript", "Java", "C++", "C#"]

# Session State: სტუდენტები ინახება სიაში (List), თითოეული როგორც ლექსიკონი (Dictionary)
if "students" not in st.session_state:
    st.session_state.students = []


def average_score(students):
    if not students:
        return 0.0
    return sum(s["შეფასება"] for s in students) / len(students)


def chart_data(students):
    # რიგითი ნომერი ერთნაირი სახელის სტუდენტებს გრაფიკზე ცალ-ცალკე აჩვენებს
    return {
        "სტუდენტი": [f"{i:03d}. {s['სახელი და გვარი']}" for i, s in enumerate(students, 1)],
        "შეფასება": [s["შეფასება"] for s in students],
    }


def home_page():
    st.title("🎓 სტუდენტების მართვის სისტემა")
    st.markdown(
        "დაამატეთ სტუდენტები, დაათვალიერეთ სია და ნახეთ **შეფასებების სტატისტიკა**. "
        "გვერდებს შორის გადასართავად გამოიყენეთ მარცხენა მენიუ."
    )
    students = st.session_state.students
    best = max((s["შეფასება"] for s in students), default=0)

    col1, col2, col3 = st.columns(3)
    col1.metric("სტუდენტების რაოდენობა", len(students))
    col2.metric("საშუალო ქულა", f"{average_score(students):.1f}")
    col3.metric("საუკეთესო ქულა", best)


def add_student_page():
    st.title("➕ სტუდენტის დამატება")

    with st.form("student_form"):
        name = st.text_input("სახელი და გვარი")
        age = st.number_input("ასაკი (10–100)", value=18, step=1)
        city = st.selectbox("ქალაქი", CITIES)
        language = st.radio("პროგრამირების ენა", LANGUAGES, horizontal=True)
        score = st.slider("შეფასება (0–100)", 0, 100, 50)
        comment = st.text_area("დამატებითი კომენტარი")
        submitted = st.form_submit_button("სტუდენტის დამატება")

    if submitted:
        errors = []
        if not name.strip():
            errors.append("სახელი და გვარი არ უნდა იყოს ცარიელი.")
        if not 10 <= age <= 100:
            errors.append("ასაკი უნდა იყოს 10-დან 100-მდე.")
        if not 0 <= score <= 100:
            errors.append("შეფასება უნდა იყოს 0-დან 100-მდე.")

        if errors:
            for error in errors:
                st.error(error)
        else:
            st.session_state.students.append(
                {
                    "სახელი და გვარი": name.strip(),
                    "ასაკი": int(age),
                    "ქალაქი": city,
                    "ენა": language,
                    "შეფასება": score,
                    "კომენტარი": comment.strip(),
                }
            )
            st.success(f"სტუდენტი „{name.strip()}“ წარმატებით დაემატა!")


def students_page():
    st.title("📋 სტუდენტების სია")
    students = st.session_state.students

    if not students:
        st.info("სტუდენტები ჯერ არ არიან დამატებული.")
        return

    cities = sorted({s["ქალაქი"] for s in students})
    selected = st.selectbox("გაფილტვრა ქალაქის მიხედვით", ["ყველა"] + cities)
    filtered = [s for s in students if selected in ("ყველა", s["ქალაქი"])]

    st.dataframe(filtered, hide_index=True)

    with st.expander("შეფასებების ნახვა"):
        for s in filtered:
            st.write(f"{s['სახელი და გვარი']}: {s['შეფასება']} ქულა")


def statistics_page():
    st.title("📊 სტატისტიკა")
    students = st.session_state.students

    if not students:
        st.info("სტატისტიკის სანახავად ჯერ დაამატეთ სტუდენტი.")
        return

    scores = [s["შეფასება"] for s in students]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("საშუალო შეფასება", f"{average_score(students):.1f}")
    col2.metric("ყველაზე მაღალი", max(scores))
    col3.metric("ყველაზე დაბალი", min(scores))
    col4.metric("90+ ქულის მქონე", sum(score >= 90 for score in scores))

    data = chart_data(students)
    st.subheader("შეფასებების გრაფიკი")
    st.line_chart(data, x="სტუდენტი", y="შეფასება")
    st.subheader("სტუდენტების ქულები")
    st.bar_chart(data, x="სტუდენტი", y="შეფასება")


PAGES = {
    "🏠 მთავარი": home_page,
    "➕ სტუდენტის დამატება": add_student_page,
    "📋 სტუდენტების სია": students_page,
    "📊 სტატისტიკა": statistics_page,
}

choice = st.sidebar.radio("ნავიგაცია", list(PAGES))
PAGES[choice]()