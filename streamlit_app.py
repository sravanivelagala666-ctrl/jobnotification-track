import os
from datetime import date

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "jobify.settings")

import django

django.setup()

import streamlit as st
from django.db.models import Q

from delivery.models import (
    DEFAULT_COMPANY_LOGO,
    Customer,
    JobApplication,
    JobNotification,
    SavedJob,
)


COMPANY_LOGOS = {
    "infosys": "https://cdn.simpleicons.org/infosys",
    "tcs": "https://cdn.simpleicons.org/tcs",
    "tata consultancy services": "https://cdn.simpleicons.org/tcs",
    "wipro": "https://cdn.simpleicons.org/wipro",
    "accenture": "https://cdn.simpleicons.org/accenture",
    "cognizant": "https://cdn.simpleicons.org/cognizant",
    "cognizant technology solutions": "https://cdn.simpleicons.org/cognizant",
}
EMPLOYMENT_TYPES = ["Full-Time", "Part-Time", "Internship"]
JOB_STATUSES = ["Active", "Closed"]


def configure_page():
    st.set_page_config(page_title="Jobify | Hiring and Careers", page_icon="💼", layout="wide")
    st.markdown(
        """
        <style>
            :root { color-scheme: light; }
            .stApp {
                background-color: #f2f6f4;
                background-image: linear-gradient(125deg, #eaf2ee 0%, #f7f9f8 52%, #edf3f0 100%);
                color: #213a34;
            }
            [data-testid="stHeader"] { background: transparent; height: 2.5rem; }
            [data-testid="stSidebar"] {
                background: #fffdf8;
                border-right: 1px solid #e8e1d2;
            }
            [data-testid="stMainBlockContainer"] {
                max-width: 1180px;
                padding: 3rem 2.25rem 5rem;
            }
            #MainMenu, footer, [data-testid="stToolbar"] { visibility: hidden; }
            h1, h2, h3 { color: #183c35; letter-spacing: 0; }
            h1 { font-size: 2.2rem; font-weight: 700; }
            h2 { font-size: 1.5rem; }
            h3 { font-size: 1.15rem; }
            p, label, [data-testid="stMarkdownContainer"] { color: #34463d; }
            .page-kicker {
                margin: 0 0 .4rem;
                color: #24735d;
                font-size: .73rem;
                font-weight: 800;
                letter-spacing: .12em;
                text-transform: uppercase;
            }
            .auth-intro {
                max-width: 510px;
                padding: 2rem 0;
            }
            .auth-intro .brand-mark {
                display: inline-flex;
                width: 48px;
                height: 48px;
                align-items: center;
                justify-content: center;
                margin-bottom: 1.5rem;
                border-radius: 12px;
                background: #24735d;
                color: #fff;
                font-size: 1.3rem;
                font-weight: 800;
            }
            .auth-intro h1 {
                margin: 0 0 1rem;
                font-size: 3rem;
                line-height: 1.08;
            }
            .auth-intro p {
                max-width: 420px;
                color: #65736a;
                font-size: 1.05rem;
                line-height: 1.7;
            }
            .auth-points {
                display: flex;
                gap: 1.5rem;
                margin-top: 2rem;
                color: #486157;
                font-size: .88rem;
                font-weight: 650;
            }
            .sidebar-brand {
                color: #183c35;
                font-size: 1.35rem;
                font-weight: 800;
            }
            .sidebar-role {
                color: #7a837c;
                font-size: .82rem;
            }
            div[data-testid="stMetric"] {
                min-height: 120px;
                background: #fff;
                border: 1px solid #e8e1d2;
                border-radius: 9px;
                padding: 20px;
                box-shadow: 0 4px 14px rgba(36, 75, 56, .055);
            }
            div[data-testid="stMetricLabel"] { color: #69756e; font-weight: 650; }
            div[data-testid="stMetricValue"] { color: #24735d; font-weight: 750; }
            div[data-testid="stVerticalBlockBorderWrapper"] {
                border-color: #e1e9e5;
                border-radius: 10px;
                background: #fff;
                box-shadow: 0 16px 42px rgba(28, 57, 48, .09);
            }
            div[data-testid="stForm"] {
                border: 1px solid #e1e9e5;
                border-radius: 8px;
                background: #fff;
                padding: 1.15rem;
            }
            div[data-testid="stTextInput"] input,
            div[data-testid="stNumberInput"] input,
            div[data-testid="stDateInput"] input,
            div[data-testid="stSelectbox"] [role="combobox"],
            div[data-testid="stTextArea"] textarea {
                border-color: #d9dfd9;
                border-radius: 6px;
                background: #fff;
            }
            div.stButton > button, div.stFormSubmitButton > button,
            a[data-testid="stLinkButton"] {
                min-height: 2.55rem;
                border: 0;
                border-radius: 6px;
                background: #24735d;
                color: #fff;
                font-weight: 700;
                box-shadow: none;
            }
            div.stButton > button:hover, div.stFormSubmitButton > button:hover,
            a[data-testid="stLinkButton"]:hover {
                border: 0;
                background: #1b604d;
                color: #fff;
            }
            div[data-testid="stExpander"] {
                border: 1px solid #e1e9e5;
                border-radius: 8px;
                background: #fff;
            }
            [data-testid="stDataFrame"] {
                overflow: hidden;
                border: 1px solid #e1e9e5;
                border-radius: 8px;
            }
            [data-baseweb="tab-highlight"] { background-color: #24735d !important; }
            @media (max-width: 760px) {
                [data-testid="stMainBlockContainer"] { padding: 1.5rem 1rem 3rem; }
                .auth-intro { padding: .5rem 0; }
                .auth-intro h1 { font-size: 2.3rem; }
                .auth-points { flex-wrap: wrap; gap: .75rem; }
                h1 { font-size: 1.8rem; }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def logo_for(job):
    if job.company_logo and job.company_logo != DEFAULT_COMPANY_LOGO:
        return job.company_logo
    return COMPANY_LOGOS.get(job.company_name.strip().casefold(), "")


def show_logo(job, width=88):
    logo = logo_for(job)
    if logo:
        st.image(logo, width=width)
    else:
        st.markdown(
            f"<div style='width:{width}px;height:{width}px;display:grid;"
            "place-items:center;border-radius:8px;background:#e8eee6;"
            f"color:#24735d;font-size:30px;font-weight:700'>{job.company_name[:1].upper()}</div>",
            unsafe_allow_html=True,
        )


def logout():
    st.session_state.pop("customer_id", None)
    st.session_state.pop("page", None)
    st.rerun()


def current_customer():
    customer_id = st.session_state.get("customer_id")
    if not customer_id:
        return None
    customer = Customer.objects.filter(id=customer_id).first()
    if customer is None:
        st.session_state.pop("customer_id", None)
    return customer


def login_screen():
    left, right = st.columns([1.15, 0.9], gap="large", vertical_alignment="center")
    with left:
        st.markdown(
            """
            <section class="auth-intro">
                <div class="brand-mark">J</div>
                <p class="page-kicker">CAREERS, MADE CLEAR</p>
                <h1>Find your next opportunity.</h1>
                <p>Explore current roles, keep your applications organized, and make your next move with confidence.</p>
                <div class="auth-points"><span>Curated roles</span><span>Saved jobs</span><span>Application tracking</span></div>
            </section>
            """,
            unsafe_allow_html=True,
        )

    with right:
        with st.container(border=True):
            st.markdown('<p class="page-kicker">WELCOME TO JOBIFY</p>', unsafe_allow_html=True)
            st.subheader("Sign in to continue")
            sign_in_tab, sign_up_tab = st.tabs(["Sign In", "Create Account"])

            with sign_in_tab:
                role = st.radio("Sign in as", ["Job Seeker", "Admin"], horizontal=True)
                with st.form("signin_form", border=False):
                    username = st.text_input(
                        "Username", value="admin" if role == "Admin" else ""
                    ).strip()
                    password = st.text_input("Password", type="password")
                    submitted = st.form_submit_button("Sign In", width="stretch")
                if submitted:
                    customer = Customer.objects.filter(
                        username=username, password=password
                    ).first()
                    wants_admin = role == "Admin"
                    if customer is None:
                        st.error("Username or password is incorrect.")
                    elif (customer.username.casefold() == "admin") != wants_admin:
                        st.error("Choose the sign-in type that matches this account.")
                    else:
                        st.session_state.customer_id = customer.id
                        st.session_state.page = "Dashboard" if wants_admin else "Jobs"
                        st.rerun()

            with sign_up_tab:
                with st.form("signup_form", border=False):
                    new_username = st.text_input("Username", max_chars=20).strip()
                    new_password = st.text_input("Password", type="password", max_chars=20)
                    email = st.text_input("Email", max_chars=254)
                    mobile = st.text_input("Mobile", max_chars=10)
                    address = st.text_input("Address", max_chars=50)
                    submitted = st.form_submit_button("Create Account", width="stretch")
                if submitted:
                    if not all([new_username, new_password, email, mobile, address]):
                        st.error("Complete every field to create your account.")
                    elif new_username.casefold() == "admin":
                        st.error("The admin account name is reserved.")
                    elif Customer.objects.filter(username__iexact=new_username).exists():
                        st.error("That username is already in use.")
                    else:
                        Customer.objects.create(
                            username=new_username,
                            password=new_password,
                            email=email,
                            mobile=mobile,
                            address=address,
                        )
                        st.success("Account created. Sign in with your new credentials.")


def app_sidebar(customer):
    is_admin = customer.username.casefold() == "admin"
    pages = (
        ["Dashboard", "Post a Job", "Manage Jobs", "Applications"]
        if is_admin
        else ["Jobs", "Saved Jobs", "My Applications"]
    )
    st.sidebar.markdown('<div class="sidebar-brand">JOBIFY</div>', unsafe_allow_html=True)
    st.sidebar.markdown(
        f'<div class="sidebar-role">{"Administrator" if is_admin else "Job Seeker"}</div>',
        unsafe_allow_html=True,
    )
    st.sidebar.caption(f"Signed in as **{customer.username}**")
    st.sidebar.divider()
    current_page = st.session_state.get("page", pages[0])
    if current_page not in pages:
        current_page = pages[0]
    st.session_state.page = st.sidebar.radio(
        "Navigation", pages, index=pages.index(current_page)
    )
    st.sidebar.divider()
    if st.sidebar.button("Log Out", width="stretch"):
        logout()
    return is_admin, st.session_state.page


def admin_dashboard():
    st.markdown('<p class="page-kicker">JOBIFY / ADMINISTRATION</p>', unsafe_allow_html=True)
    st.title("Hiring Dashboard")
    st.caption("Manage job notifications and candidate applications.")
    metrics = st.columns(4)
    metrics[0].metric("Total jobs posted", JobNotification.objects.count())
    metrics[1].metric(
        "Active openings", JobNotification.objects.filter(job_status__iexact="Active").count()
    )
    metrics[2].metric("Applications received", JobApplication.objects.count())
    metrics[3].metric(
        "Registered job seekers",
        Customer.objects.exclude(username__iexact="admin").count(),
    )
    st.subheader("Hiring tools")
    actions = st.columns(3)
    for column, page, label in zip(
        actions,
        ["Post a Job", "Manage Jobs", "Applications"],
        ["＋ Post a new job", "Manage posted jobs", "View candidate applications"],
    ):
        if column.button(label, width="stretch"):
            st.session_state.page = page
            st.rerun()


def job_form(existing=None):
    title = "Edit Job Notification" if existing else "Post New Job Notification"
    st.markdown('<p class="page-kicker">ADMINISTRATION / JOB EDITOR</p>', unsafe_allow_html=True)
    st.title(title)
    st.caption("Publish a clear job opportunity for candidates.")
    with st.form("job_form"):
        first, second = st.columns(2)
        job_title = first.text_input("Job Title *", value=existing.job_title if existing else "")
        company_name = second.text_input(
            "Company Name *", value=existing.company_name if existing else ""
        )
        company_website = first.text_input(
            "Company Website", value=existing.company_website if existing else ""
        )
        company_logo = second.text_input(
            "Custom Company Logo URL (optional)",
            value=(existing.company_logo if existing and existing.company_logo != DEFAULT_COMPANY_LOGO else ""),
        )
        job_role = first.text_input("Job Role *", value=existing.job_role if existing else "")
        employment_type = second.selectbox(
            "Employment Type *",
            EMPLOYMENT_TYPES,
            index=EMPLOYMENT_TYPES.index(existing.employment_type)
            if existing and existing.employment_type in EMPLOYMENT_TYPES else 0,
        )
        experience = first.text_input(
            "Experience Required *", value=existing.experience_required if existing else ""
        )
        location = second.text_input(
            "Job Location *", value=existing.job_location if existing else ""
        )
        salary = first.text_input(
            "Salary / Package *", value=existing.salary_package if existing else ""
        )
        openings = second.number_input(
            "Number of Openings *", min_value=1,
            value=existing.number_of_openings if existing else 1,
        )
        deadline = first.date_input(
            "Application Deadline",
            value=existing.application_deadline or date.today() if existing else date.today(),
        )
        status = second.selectbox(
            "Job Status", JOB_STATUSES,
            index=JOB_STATUSES.index(existing.job_status)
            if existing and existing.job_status in JOB_STATUSES else 0,
        )
        skills = st.text_input(
            "Required Skills *", value=existing.required_skills if existing else ""
        )
        apply_link = st.text_input(
            "Apply Link", value=existing.apply_link if existing else ""
        )
        description = st.text_area(
            "Job Description *", value=existing.job_description if existing else "", height=150
        )
        submitted = st.form_submit_button("Save Job" if existing else "Post Job")

    if submitted:
        required = [job_title, company_name, job_role, experience, location, salary, skills, description]
        if not all(value.strip() for value in required):
            st.error("Fill in all fields marked with an asterisk.")
            return
        job = existing or JobNotification()
        job.job_title = job_title.strip()
        job.company_name = company_name.strip()
        job.company_website = company_website.strip()
        job.company_logo = company_logo.strip() or DEFAULT_COMPANY_LOGO
        job.job_role = job_role.strip()
        job.employment_type = employment_type
        job.experience_required = experience.strip()
        job.job_location = location.strip()
        job.salary_package = salary.strip()
        job.number_of_openings = openings
        job.application_deadline = deadline
        job.job_status = status
        job.required_skills = skills.strip()
        job.apply_link = apply_link.strip()
        job.job_description = description.strip()
        if not existing:
            job.posted_by_id = st.session_state.customer_id
        job.save()
        st.success("Job notification saved.")
        st.rerun()


def admin_manage_jobs():
    st.markdown('<p class="page-kicker">ADMINISTRATION / OPEN ROLES</p>', unsafe_allow_html=True)
    st.title("Manage Posted Job Notifications")
    jobs = list(JobNotification.objects.order_by("-posted_date"))
    if not jobs:
        st.info("No job notifications posted yet.")
        return
    st.dataframe(
        [
            {
                "Job Title": job.job_title,
                "Company": job.company_name,
                "Role": job.job_role,
                "Location": job.job_location,
                "Type": job.employment_type,
                "Openings": job.number_of_openings,
                "Salary": job.salary_package,
                "Status": job.job_status,
            }
            for job in jobs
        ],
        width="stretch",
        hide_index=True,
    )
    choices = {f"{job.job_title} · {job.company_name} · #{job.id}": job for job in jobs}
    selected_label = st.selectbox("Select a job to manage", list(choices))
    selected = choices[selected_label]
    with st.expander("Selected job details", expanded=True):
        left, right = st.columns([1, 4])
        with left:
            show_logo(selected)
        with right:
            st.subheader(selected.job_title)
            st.write(f"**{selected.company_name}** · {selected.job_role} · {selected.job_location}")
            st.write(selected.job_description)
        edit_col, delete_col = st.columns(2)
        if edit_col.button("Edit selected job", width="stretch"):
            st.session_state.edit_job_id = selected.id
        if delete_col.button("Delete selected job", type="secondary", width="stretch"):
            st.session_state.delete_job_id = selected.id
    if st.session_state.get("delete_job_id") == selected.id:
        st.warning(f"Delete {selected.job_title} at {selected.company_name}? This also deletes its applications and saved-job records.")
        confirm_col, cancel_col = st.columns(2)
        if confirm_col.button("Confirm delete", type="primary", width="stretch"):
            selected.delete()
            st.session_state.pop("delete_job_id", None)
            st.rerun()
        if cancel_col.button("Cancel", width="stretch"):
            st.session_state.pop("delete_job_id", None)
            st.rerun()
    if st.session_state.get("edit_job_id") == selected.id:
        st.divider()
        job_form(selected)


def admin_applications():
    st.markdown('<p class="page-kicker">ADMINISTRATION / CANDIDATES</p>', unsafe_allow_html=True)
    st.title("View Candidate Applications")
    applications = JobApplication.objects.select_related(
        "job", "applicant"
    ).order_by("-applied_at")
    rows = [
        {
            "Applicant": item.applicant.username,
            "Email": item.applicant_email,
            "Mobile": item.applicant_mobile,
            "Address": item.applicant_address,
            "Applied Job": item.job.job_title,
            "Company": item.job.company_name,
            "Applied Date": item.applied_at.strftime("%d %b %Y"),
            "Status": item.status,
        }
        for item in applications
    ]
    if rows:
        st.dataframe(rows, width="stretch", hide_index=True)
    else:
        st.info("No candidate applications received yet.")


def filter_jobs():
    st.subheader("Search & Filter Job Notifications")
    with st.form("search_jobs"):
        row_one = st.columns(2)
        query = row_one[0].text_input("Search title or company")
        location = row_one[1].text_input("Location")
        row_two = st.columns(2)
        skills = row_two[0].text_input("Required skills")
        experience = row_two[1].text_input("Experience")
        employment_type = st.selectbox("Employment Type", ["All types", *EMPLOYMENT_TYPES])
        st.form_submit_button("Search Jobs")
    jobs = JobNotification.objects.all()
    if query:
        jobs = jobs.filter(Q(job_title__icontains=query) | Q(company_name__icontains=query))
    if location:
        jobs = jobs.filter(job_location__icontains=location)
    if skills:
        jobs = jobs.filter(required_skills__icontains=skills)
    if experience:
        jobs = jobs.filter(experience_required__icontains=experience)
    if employment_type != "All types":
        jobs = jobs.filter(employment_type=employment_type)
    return list(jobs.order_by("-posted_date"))


def apply_to_job(job, customer):
    if job.job_status.casefold() != "active":
        st.warning("Applications are closed for this job.")
        return
    _, created = JobApplication.objects.get_or_create(
        job=job,
        applicant=customer,
        defaults={
            "applicant_email": customer.email,
            "applicant_mobile": customer.mobile,
            "applicant_address": customer.address,
        },
    )
    st.success("Application submitted." if created else "You have already applied to this job.")


def render_job(job, customer, saved_ids, applied_ids):
    with st.expander(f"{job.job_title} · {job.company_name} · {job.job_location}"):
        logo_col, details_col = st.columns([1, 5])
        with logo_col:
            show_logo(job)
        with details_col:
            st.markdown(f"### {job.job_title}")
            st.write(f"**{job.company_name}** · {job.job_role} · {job.employment_type}")
            st.write(f"{job.job_location} · {job.salary_package} · {job.number_of_openings} opening(s)")
            st.write(f"**Skills:** {job.required_skills}  \n**Experience:** {job.experience_required}")
            st.write(job.job_description)
            if job.apply_link:
                st.link_button("Company application page", job.apply_link)
        save_col, apply_col = st.columns(2)
        is_saved = job.id in saved_ids
        if save_col.button("Remove saved job" if is_saved else "Save job", key=f"save-{job.id}"):
            if is_saved:
                SavedJob.objects.filter(customer=customer, job=job).delete()
            else:
                SavedJob.objects.get_or_create(customer=customer, job=job)
            st.rerun()
        if job.id in applied_ids:
            apply_col.button("Already applied", key=f"applied-{job.id}", disabled=True)
        elif job.job_status.casefold() == "active":
            if apply_col.button("Apply now", key=f"apply-{job.id}"):
                apply_to_job(job, customer)
                st.rerun()
        else:
            apply_col.button("Applications closed", key=f"closed-{job.id}", disabled=True)


def seeker_jobs(customer):
    st.markdown('<p class="page-kicker">CAREER CENTER / OPEN ROLES</p>', unsafe_allow_html=True)
    st.title(f"Welcome, {customer.username}")
    st.caption("Explore live job alerts and track your career opportunities.")
    jobs = filter_jobs()
    st.subheader(f"Latest Job Notifications ({len(jobs)})")
    saved_ids = set(SavedJob.objects.filter(customer=customer).values_list("job_id", flat=True))
    applied_ids = set(JobApplication.objects.filter(applicant=customer).values_list("job_id", flat=True))
    if jobs:
        for job in jobs:
            render_job(job, customer, saved_ids, applied_ids)
    else:
        st.info("No job notifications match these filters.")


def seeker_saved_jobs(customer):
    st.markdown('<p class="page-kicker">CAREER CENTER / BOOKMARKS</p>', unsafe_allow_html=True)
    st.title("Saved Jobs")
    saved_jobs = list(
        SavedJob.objects.filter(customer=customer).select_related("job").order_by("-saved_at")
    )
    st.caption(f"Bookmarked job notifications ({len(saved_jobs)})")
    applied_ids = set(JobApplication.objects.filter(applicant=customer).values_list("job_id", flat=True))
    jobs = [saved.job for saved in saved_jobs]
    saved_ids = {job.id for job in jobs}
    if jobs:
        for job in jobs:
            render_job(job, customer, saved_ids, applied_ids)
        if st.button("Apply to all active saved jobs"):
            for job in jobs:
                if job.job_status.casefold() == "active":
                    apply_to_job(job, customer)
            st.rerun()
    else:
        st.info("You haven't bookmarked any jobs yet. Browse jobs to save one.")


def seeker_applications(customer):
    st.markdown('<p class="page-kicker">CAREER CENTER / TRACKING</p>', unsafe_allow_html=True)
    st.title("My Applications")
    applications = JobApplication.objects.filter(
        applicant=customer
    ).select_related("job").order_by("-applied_at")
    for application in applications:
        job = application.job
        with st.container(border=True):
            logo_col, info_col, action_col = st.columns([1, 4, 1])
            with logo_col:
                show_logo(job, 64)
            with info_col:
                st.subheader(job.job_title)
                st.write(f"{job.company_name} · {job.job_location}")
                applied_date = application.applied_at.strftime("%b %d, %Y").replace(" 0", " ")
                st.write(f"{application.status} · Applied {applied_date}")
            with action_col:
                if job.apply_link:
                    st.link_button("Company site", job.apply_link)
    if not applications.exists():
        st.info("You haven't applied to any jobs yet.")


def main():
    configure_page()
    customer = current_customer()
    if customer is None:
        login_screen()
        return

    is_admin, page = app_sidebar(customer)
    if is_admin:
        if page == "Dashboard":
            admin_dashboard()
        elif page == "Post a Job":
            job_form()
        elif page == "Manage Jobs":
            admin_manage_jobs()
        elif page == "Applications":
            admin_applications()
    elif page == "Jobs":
        seeker_jobs(customer)
    elif page == "Saved Jobs":
        seeker_saved_jobs(customer)
    elif page == "My Applications":
        seeker_applications(customer)


if __name__ == "__main__":
    main()