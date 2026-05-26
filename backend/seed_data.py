"""
Seed database with sample users, FAQs, and leave balances.
Run from backend folder: python seed_data.py
"""
import asyncio
from app.database import SessionLocal, engine, Base
from app.models.user import User, UserRole
from app.models.faq import FAQ, FAQCategory
from app.models.leave import LeaveBalance
from app.utils.security import get_password_hash
from app.services.ai_engine import embed_faq_text

SAMPLE_FAQS = [
    # Leave policies
    {
        "question": "How many annual leave days do employees get?",
        "answer": "Full-time employees receive 18 annual leave days per calendar year. Part-time employees receive pro-rated leave based on their work schedule. Unused annual leave up to 5 days can be carried forward to the next year with manager approval.",
        "category": FAQCategory.leave,
        "tags": "annual leave, vacation, PTO",
        "language": "en",
    },
    {
        "question": "What is the sick leave policy?",
        "answer": "Employees are entitled to 10 sick leave days per year. Sick leave can be used for personal illness or medical appointments. For absences of 3+ consecutive days, a medical certificate is required. Notify your manager before 10 AM on the day of absence.",
        "category": FAQCategory.leave,
        "tags": "sick leave, medical, absence",
        "language": "en",
    },
    {
        "question": "How do I apply for leave?",
        "answer": "Submit leave requests through the HR portal at least 3 business days in advance for planned leave. Select leave type, dates, and add a reason. Your manager will approve or reject within 2 business days. Emergency leave can be applied retroactively within 48 hours.",
        "category": FAQCategory.leave,
        "tags": "apply leave, request, portal",
        "language": "en",
    },
    {
        "question": "कर्मचारियों को कितने वार्षिक अवकाश मिलते हैं?",
        "answer": "पूर्णकालिक कर्मचारियों को प्रति कैलेंडर वर्ष 18 वार्षिक अवकाश मिलते हैं। अप्रयुक्त अवकाश (अधिकतम 5 दिन) प्रबंधक की स्वीकृति से अगले वर्ष के लिए स्थानांतरित किया जा सकता है।",
        "category": FAQCategory.leave,
        "tags": "annual leave, hindi",
        "language": "hi",
    },
    # Payroll
    {
        "question": "When is salary credited?",
        "answer": "Salaries are credited on the last working day of each month by 6 PM IST. If the last day falls on a weekend or public holiday, salary is credited on the preceding working day. You will receive an SMS and email notification once credited.",
        "category": FAQCategory.payroll,
        "tags": "salary, payment date, credit",
        "language": "en",
    },
    {
        "question": "How can I download my payslip?",
        "answer": "Log in to the HR portal → Payroll → Payslips. Select the month and year, then click Download PDF. Payslips are available from the 1st of the following month. For payslips older than 24 months, contact payroll@company.com.",
        "category": FAQCategory.payroll,
        "tags": "payslip, download, salary slip",
        "language": "en",
    },
    {
        "question": "What tax deductions appear on my payslip?",
        "answer": "Standard deductions include: Professional Tax (PT), Provident Fund (PF) employee contribution (12% of basic), Income Tax (TDS) as per your tax declaration, and ESI if applicable. Review Form 16 annually in the tax documents section.",
        "category": FAQCategory.payroll,
        "tags": "tax, TDS, PF, deductions",
        "language": "en",
    },
    {
        "question": "वेतन कब जमा होता है?",
        "answer": "वेतन प्रत्येक माह के अंतिम कार्य दिवस को शाम 6 बजे तक जमा किया जाता है। यदि अंतिम दिन सप्ताहांत या सार्वजनिक अवकाश पर पड़ता है, तो वेतन पिछले कार्य दिवस को जमा किया जाता है।",
        "category": FAQCategory.payroll,
        "tags": "salary, hindi",
        "language": "hi",
    },
    # Benefits
    {
        "question": "What health insurance does the company provide?",
        "answer": "The company provides group health insurance covering employee, spouse, and up to 2 children. Coverage includes hospitalization (₹5 lakh), OPD (₹25,000/year), and maternity benefits. Insurance cards are issued within 30 days of joining. Contact benefits@company.com for claims.",
        "category": FAQCategory.benefits,
        "tags": "health insurance, medical, coverage",
        "language": "en",
    },
    {
        "question": "Is there a retirement benefits plan?",
        "answer": "Yes. The company contributes 12% of basic salary to your Provident Fund (PF) account, matched by an equal employee contribution. Additionally, employees with 3+ years of service are eligible for gratuity as per the Payment of Gratuity Act.",
        "category": FAQCategory.benefits,
        "tags": "PF, retirement, gratuity",
        "language": "en",
    },
    # Attendance
    {
        "question": "What are the office working hours?",
        "answer": "Standard working hours are 9:00 AM to 6:00 PM, Monday to Friday, with a 1-hour lunch break (1-2 PM). Flexible timing is allowed between 8:00 AM - 10:00 AM start, provided 9 hours are completed. Saturday-Sunday are weekly offs.",
        "category": FAQCategory.attendance,
        "tags": "working hours, office timing, schedule",
        "language": "en",
    },
    {
        "question": "How is attendance tracked?",
        "answer": "Attendance is tracked via biometric/card swipe at office entry and the HR mobile app for remote check-in. Employees must mark attendance by 10:30 AM. More than 3 late marks in a month may result in a warning. WFH days must be pre-approved.",
        "category": FAQCategory.attendance,
        "tags": "attendance, biometric, WFH",
        "language": "en",
    },
    # Reimbursement
    {
        "question": "How do I claim travel reimbursement?",
        "answer": "Submit travel reimbursement claims within 30 days of travel via HR portal → Reimbursements → Travel. Attach tickets, invoices, and manager approval. Local travel: auto/taxi up to ₹500/trip. Outstation: as per company travel policy. Processing takes 7-10 business days.",
        "category": FAQCategory.reimbursement,
        "tags": "travel, reimbursement, claim",
        "language": "en",
    },
    {
        "question": "What expenses are eligible for reimbursement?",
        "answer": "Eligible: business travel, client meals (with approval), mobile/internet (₹1,500/month for remote roles), and training/certification fees (pre-approved). Not eligible: personal expenses, alcohol, and commute from home to office.",
        "category": FAQCategory.reimbursement,
        "tags": "expenses, eligible, claim",
        "language": "en",
    },
    # Workplace
    {
        "question": "What is the dress code policy?",
        "answer": "Business casual is the standard dress code Monday-Thursday. Fridays are casual dress days. Avoid ripped clothing, flip-flops, and offensive graphics. Client-facing roles should maintain business formal attire on meeting days.",
        "category": FAQCategory.workplace,
        "tags": "dress code, attire, policy",
        "language": "en",
    },
    {
        "question": "How do I report workplace harassment?",
        "answer": "Report any harassment immediately to your HR Business Partner, email ethics@company.com, or use the anonymous whistleblower hotline at 1800-XXX-XXXX. All reports are investigated within 5 business days. Retaliation against reporters is strictly prohibited.",
        "category": FAQCategory.workplace,
        "tags": "harassment, ethics, complaint",
        "language": "en",
    },
    {
        "question": "What is the probation period for new employees?",
        "answer": "The standard probation period is 6 months from the date of joining. During probation, either party may terminate with 2 weeks notice. Upon successful completion, employees receive confirmation and full benefits eligibility.",
        "category": FAQCategory.workplace,
        "tags": "probation, joining, new employee",
        "language": "en",
    },
]


async def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Admin user
        if not db.query(User).filter(User.email == "admin@company.com").first():
            admin = User(
                email="admin@company.com",
                full_name="HR Admin",
                hashed_password=get_password_hash("admin123"),
                employee_id="ADM001",
                department="Human Resources",
                role=UserRole.admin,
            )
            db.add(admin)
            print("Created admin: admin@company.com / admin123")

        # Demo employee
        if not db.query(User).filter(User.email == "employee@company.com").first():
            emp = User(
                email="employee@company.com",
                full_name="John Doe",
                hashed_password=get_password_hash("employee123"),
                employee_id="EMP001",
                department="Engineering",
                role=UserRole.employee,
            )
            db.add(emp)
            db.flush()
            for lt, total, used in [("annual", 18, 5), ("sick", 10, 2), ("casual", 5, 1)]:
                db.add(
                    LeaveBalance(
                        user_id=emp.id, leave_type=lt, total_days=total, used_days=used, year=2026
                    )
                )
            print("Created employee: employee@company.com / employee123")

        db.commit()

        # FAQs
        existing = db.query(FAQ).count()
        if existing == 0:
            print("Seeding FAQs (embeddings may take a minute)...")
            for item in SAMPLE_FAQS:
                text = f"{item['question']}\n{item['answer']}"
                embedding = await embed_faq_text(text)
                faq = FAQ(**item, embedding=embedding)
                db.add(faq)
            db.commit()
            print(f"Seeded {len(SAMPLE_FAQS)} FAQs")
        else:
            print(f"FAQs already exist ({existing}), skipping.")

        print("\nSeed complete!")
        print("  Admin:    admin@company.com / admin123")
        print("  Employee: employee@company.com / employee123")
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(seed())
