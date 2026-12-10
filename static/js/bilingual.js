/**
 * GEN'X VISION SCHOOL SYSTEM - Client-Side Bilingual Localization Engine
 * Ensures dynamic elements, modals, AJAX content, and inputs reflect Urdu / English.
 */

(function () {
    'use strict';

    // Only activate auto-translation when document language is Urdu
    const isUrdu = (
        document.documentElement.lang === 'ur' ||
        document.documentElement.getAttribute('dir') === 'rtl'
    );

    if (!isUrdu) {
        return; // Pure English mode: do nothing
    }

    // Comprehensive client-side translation map
    const UR_DICT = {
        // App Shell & Modules
        "Dashboard": "ڈیش بورڈ",
        "Overview": "جائزہ",
        "Students Directory": "طلباء کی ڈائرکٹری",
        "Student Directory": "طلباء کی ڈائرکٹری",
        "Student Portal": "اسٹوڈنٹ پورٹل",
        "My Dashboard": "میرا ڈیش بورڈ",
        "Classes & Sections": "کلاسز اور سیکشنز",
        "Class Timetable": "کلاس ٹائم ٹیبل",
        "Timetable": "ٹائم ٹیبل",
        "Daily Attendance": "روزانہ حاضری",
        "Attendance Register": "حاضری کا رجسٹر",
        "Homework & Diary": "ہوم ورک اور ڈائری",
        "Class Lectures & Audio": "کلاس لیکچرز اور آڈیو",
        "Exams & Results": "امتحانات اور نتائج",
        "Exams & Marks Entry": "امتحانات اور نمبرات",
        "Examinations": "امتحانات",
        "Reports & Analytics": "رپورٹس اور تجزئیات",
        "Fee Management": "فیس مینجمنٹ",
        "Finance & Fees": "فیس اور مالیات",
        "Daily Expenses": "روزانہ کے اخراجات",
        "Teachers & Staff": "اساتذہ اور عملہ",
        "Notice Board": "نوٹس بورڈ",
        "WhatsApp Broadcast": "واٹس ایپ براڈکاسٹ",
        "Stock Dashboard": "اسٹاک ڈیش بورڈ",
        "Stock Items": "اسٹاک کی اشیاء",
        "Inventory & Stock": "اسٹاک اور سامان",
        "School Settings": "اسکول سیٹنگز",
        "System Administration": "سسٹم سیٹنگز",
        "Audit Trail Log": "آڈٹ لاگ",
        "Notifications": "اطلاعات",
        "My Profile": "میرا پروفائل",
        "Profile Settings": "پروفائل سیٹنگز",
        "Logout": "لاگ آؤٹ",
        "You do not have permission to access this module.": "آپ کو اس ماڈیول تک رسائی کی اجازت نہیں ہے۔",
        "You do not have permission to access this module": "آپ کو اس ماڈیول تک رسائی کی اجازت نہیں ہے۔",
        "Permission Denied": "رسائی کی اجازت نہیں ہے",
        "Access Denied": "رسائی کی اجازت نہیں ہے",

        // Actions & Buttons
        "Add New Student": "نیا طالب علم شامل کریں",
        "Promote / Demote": "ترقی و تنزلی (پروموشن)",
        "Add Student": "طالب علم شامل کریں",
        "Add New Teacher": "نیا استاد شامل کریں",
        "Add Teacher": "استاد شامل کریں",
        "Add Class": "کلاس شامل کریں",
        "Add Section": "سیکشن شامل کریں",
        "Add Subject": "مضمون شامل کریں",
        "Add Exam": "امتحان شامل کریں",
        "Add Invoice": "چالان بنائیں",
        "Add Expense": "خرچہ درج کریں",
        "Collect Fee": "فیس وصول کریں",
        "Generate Invoices": "چالان جاری کریں",
        "Filter": "فلٹر کریں",
        "Reset": "ری سیٹ",
        "Search": "تلاش کریں",
        "Save": "محفوظ کریں",
        "Save Changes": "تبدیلیاں محفوظ کریں",
        "Submit": "جمع کروائیں",
        "Cancel": "منسوخ کریں",
        "Delete": "حذف کریں",
        "Edit": "ترمیم",
        "View": "دیکھیں",
        "Print": "پرنٹ کریں",
        "Download": "ڈاؤن لوڈ",
        "Export": "ایکسپورٹ",
        "Import": "امپورٹ",
        "Back": "واپس",
        "Actions": "اقدامات",
        "Action": "کارروائی",
        "Close": "بند کریں",
        "Card": "شناختی کارڈ",
        "ID Card": "شناختی کارڈ",

        // Table & Directory Headers
        "Student Records": "طلباء کے ریکارڈ",
        "Student Info": "طالب علم کی معلومات",
        "Admission ID": "داخلہ نمبر",
        "Class & Section": "کلاس اور سیکشن",
        "Guardian & WhatsApp": "سرپرست اور واٹس ایپ",
        "Status": "اسٹیٹس",
        "Roll No": "رول نمبر",
        "Roll Number": "رول نمبر",
        "All Classes": "تمام کلاسز",
        "All Sections": "تمام سیکشنز",
        "All Statuses": "تمام کیفیات",
        "Active": "فعال",
        "Inactive": "غیر فعال",
        "Graduated": "فارغ التحصیل",
        "Transferred": "تبادلہ شدہ",
        "Pending": "زیر التواء",
        "Gender": "جنس",
        "Male": "مرد",
        "MALE": "مرد",
        "Female": "خواتین",
        "FEMALE": "خواتین",
        "Other": "دیگر",
        "Date of Birth": "تاریخ پیدائش",
        "Blood Group": "بلڈ گروپ",
        "Total": "کل",
        "Subtotal": "ذیلی کل",
        "Amount": "رقم",
        "Balance": "بقایا",
        "Due Date": "آخری تاریخ",
        "Paid": "ادا شدہ",
        "Unpaid": "غیر ادا شدہ",
        "Partial": "جزوی",
        "Overdue": "واجب الادا",
        "Present": "حاضر",
        "Absent": "غیر حاضر",
        "Late": "دیر سے",
        "Leave": "رخصت",
        "Excused": "معاف شدہ",
        "Pass": "پاس",
        "Fail": "فیل",
        "Grade": "گریڈ",
        "Marks": "نمبرات",
        "Subject": "مضمون",
        "Teacher": "استاد",
        "Date": "تاریخ",
        "Time": "وقت",
        "Room": "کمرہ",
        "Designation": "عہدہ",
        "Salary": "تنخواہ",
        "Enter student biodata, academic placement, guardian information, and document details.": "طالب علم کا بائیو ڈیٹا، تعلیمی تفصیلات، سرپرست کی معلومات اور دستاویزات درج کریں۔",
        "New Student Admission Form": "نئے طالب علم کا داخلہ فارم",
        "New Student Admission": "نئے طالب علم کا داخلہ",
        "Edit Student Profile": "طالب علم کے پروفائل میں ترمیم",
        "Edit Student": "طالب علم میں ترمیم",
        "Academic Placement & Enrollment": "تعلیمی داخلہ و کلاس کی تفصیلات",
        "1. Academic Placement & Enrollment": "1. تعلیمی داخلہ و کلاس کی تفصیلات",
        "Student Personal Information": "طالب علم کی ذاتی معلومات",
        "2. Student Personal Information": "2. طالب علم کی ذاتی معلومات",
        "Guardian & Contact Details": "سرپرست اور رابطے کی تفصیلات",
        "3. Guardian & Contact Details": "3. سرپرست اور رابطے کی تفصیلات",
        "Health, Previous School & Hardware ID": "طبی تفصیلات، سابقہ اسکول اور بائیو میٹرک آئی ڈی",
        "4. Health, Previous School & Hardware ID": "4. طبی تفصیلات، سابقہ اسکول اور بائیو میٹرک آئی ڈی",
        "Admission / Student ID": "داخلہ نمبر / طالب علم آئی ڈی",
        "Class Level": "کلاس کا درجہ / لیول",
        "Enrollment Status": "داخلے کی حیثیت",
        "Last Name / Surname": "آخری نام / خاندانی نام",
        "Student Passport Photo": "طالب علم کی پاسپورٹ سائز تصویر",
        "Father / Guardian Name": "والد یا سرپرست کا نام",
        "Relationship": "رشتہ / تعلق",
        "Guardian CNIC / B-Form": "سرپرست کا شناختی کارڈ / بے فارم",
        "Primary WhatsApp / Phone": "بنیادی واٹس ایپ / فون نمبر",
        "Emergency Contact Phone": "ہنگامی رابطہ فون نمبر",
        "Guardian Email": "سرپرست کا ای میل پتہ",
        "Guardian Occupation": "سرپرست کا پیشہ / ملازمت",
        "Residential Address": "رہائشی پتہ",
        "Previous School Attended": "پچھلا اسکول جہاں تعلیم حاصل کی",
        "Biometric ID (Reserved for Future)": "بائیو میٹرک شناختی نمبر",
        "Medical & Emergency Instructions": "طبی و ہنگامی ہدایات",
        "Save & Update Student": "معلومات محفوظ اور اپ ڈیٹ کریں",
        "Save Student Admission": "داخلہ فارم محفوظ کریں",
        "Back to Students Directory": "طلباء کی ڈائرکٹری پر واپس جائیں",
        "Back to Directory": "ڈائرکٹری پر واپس جائیں",
        "Batch Student Promotion & Demotion": "طلباء کی کلاس پروموشن اور تنزلی",
        "Batch Student Promotion & Demotion Workflow": "طلباء کی کلاس پروموشن اور تنزلی کا عمل",
        "Placement & Session Parameters": "کلاس اور سیشن کے پیرامیٹرز",
        "Workflow Action": "عمل کی نوعیت",
        "Source Class (Current)": "موجودہ کلاس",
        "Destination Target Class": "اگلی کلاس",
        "Target Section": "مطلوبہ سیکشن",
        "Target Academic Session": "مطلوبہ تعلیمی سیشن",
        "Action Remarks": "کارروائی کے ریمارکس",
        "Promote": "ترقی دیں (پروموٹ)",
        "Demote": "تنزلی کریں (ڈیموٹ)",

        // People Names: Teachers, Staff, Students & Guardians
        "Muhammad Tariq (Owner/Admin)": "محمد طارق (ڈائریکٹر)",
        "Muhammad Tariq": "محمد طارق",
        "Ahmed Bilal": "احمد بلال",
        "Sadia Kamran": "سعدیہ کامران",
        "Usman Tariq": "عثمان طارق",
        "Fatima Zahra": "فاطمہ زہرا",
        "Dr. Asim Munir": "ڈاکٹر عاصم منیر",
        "Asim Munir": "عاصم منیر",
        "Tariq Mehmood": "طارق محمود",
        "Sadia Rehman": "سعدیہ رحمان",
        "Imran Khan": "عمران خان",
        "Rashid Ali": "راشد علی",
        "Ali Hassan": "علی حسن",
        "Ayesha Malik": "عائشہ ملک",
        "Hamza Nadeem": "حمزہ ندیم",
        "Bilal Rehman": "بلال رحمان",
        "Zainab Fatima": "زینب فاطمہ",
        "Saim Ali": "صائم علی",
        "Fatima Noor": "فاطمہ نور",
        "fatima noor": "فاطمہ نور",
        "Ayesha Noor": "عائشہ نور",
        "ayesha noor": "عائشہ نور",
        "ali ahmad": "علی احمد",
        "Ali Ahmad": "علی احمد",
        "Zahra noor": "زہرا نور",
        "Zahra Noor": "زہرا نور",
        "zahra noor": "زہرا نور",
        "Zunaisha Zaryab": "زنیشہ زریاب",
        "zunaisha zaryab": "زنیشہ زریاب",
        "Muhammad Hassan": "محمد حسن",
        "Malik Usman": "ملک عثمان",
        "Nadeem Akhtar": "ندیم اختر",
        "Abdul Rehman": "عبدالرحمٰن",
        "Mazhar": "مظہر",
        "mazhar": "مظہر",
        "Muhammad": "محمد",
        "Mohammad": "محمد",
        "Tariq": "طارق",
        "Ahmed": "احمد",
        "Ahmad": "احمد",
        "ahmad": "احمد",
        "Bilal": "بلال",
        "Sadia": "سعدیہ",
        "Kamran": "کامران",
        "Usman": "عثمان",
        "Fatima": "فاطمہ",
        "fatima": "فاطمہ",
        "Zahra": "زہرا",
        "zahra": "زہرا",
        "Asim": "عاصم",
        "Munir": "منیر",
        "Mehmood": "محمود",
        "Mahmood": "محمود",
        "Rehman": "رحمان",
        "Imran": "عمران",
        "Khan": "خان",
        "Rashid": "راشد",
        "Ali": "علی",
        "ali": "علی",
        "Hassan": "حسن",
        "Ayesha": "عائشہ",
        "ayesha": "عائشہ",
        "Malik": "ملک",
        "Hamza": "حمزہ",
        "Nadeem": "ندیم",
        "Akhtar": "اختر",
        "Zainab": "زینب",
        "Saim": "صائم",
        "saim": "صائم",
        "Noor": "نور",
        "noor": "نور",
        "Zunaisha": "زنیشہ",
        "zunaisha": "زنیشہ",
        "Zaryab": "زریاب",
        "zaryab": "زریاب",
        "Abdul": "عبدال",
        "Shahid": "شاہد",
        "Kashif": "کاشف",
        "Waqas": "وقاص",
        "Zubair": "زبیر",
        "Irfan": "عرفان",
        "Rizwan": "رضوان",
        "Farhan": "فرحان",
        "Adnan": "عدنان",
        "Sohail": "سہیل",
        "Nasir": "ناصر",
        "Naveed": "نوید",
        "Junaid": "جنید",
        "Shoaib": "شعیب",
        "Babar": "بابر",
        "Akram": "اکرم",
        "Aslam": "اسلم",
        "Iqbal": "اقبال",
        "Hussain": "حسین",
        "Abbas": "عباس",
        "Mustafa": "مصطفیٰ",
        "Murtaza": "مرتضیٰ",
        "Sana": "ثنا",
        "Hina": "حنا",
        "Maryam": "مریم",
        "Khadija": "خدیجہ",
        "Amna": "آمنہ",
        "Iqra": "اقراء",
        "Sidra": "سدرہ",
        "Rabia": "رابعہ",
        "Bushra": "بشریٰ",
        "Shazia": "شازیہ",
        "Noreen": "نورین",
        "Tahira": "طاہرہ",
        "Farzana": "فرزانہ",
        "Farah": "فرح",
        "Saba": "صبا",
        "Nida": "ندا",
        "Hira": "حرا",
        "Maham": "ماہم",
        "Kiran": "کرن",
        "Anum": "انعم",
        "Maimoona": "میمونہ",
        "Samina": "ثمینہ",
        "Shaheen": "شاہین",
        "Rukhsana": "رخسانہ"
    };

    // Sorted keys by length descending for greedy replacement
    const sortedKeys = Object.keys(UR_DICT).sort((a, b) => b.length - a.length);

    function translateText(text) {
        if (!text) return text;
        const trimmed = text.trim();
        if (!trimmed) return text;

        if (UR_DICT[trimmed]) {
            return text.replace(trimmed, UR_DICT[trimmed]);
        }

        // Check without leading/trailing emojis: e.g. "👤 Usman Tariq"
        const cleanNoEmoji = trimmed.replace(/^[\s\uD800-\uDBFF\uDC00-\uDFFF\u2600-\u27BF👤➕🚀🎓👨‍🎓👩‍🏫📅🏫🕒📖📝📈💳🧾📢💬📦📋⚙️🛡️🔔🚪🔍]+\s*/, '').replace(/\s*[\s\uD800-\uDBFF\uDC00-\uDFFF\u2600-\u27BF👤➕🚀🎓👨‍🎓👩‍🏫📅🏫🕒📖📝📈💳🧾📢💬📦📋⚙️🛡️🔔🚪🔍]+$/, '');
        if (cleanNoEmoji && UR_DICT[cleanNoEmoji]) {
            return text.replace(cleanNoEmoji, UR_DICT[cleanNoEmoji]);
        }

        // Check without trailing colon
        if (trimmed.endsWith(':') && UR_DICT[trimmed.slice(0, -1)]) {
            return text.replace(trimmed, UR_DICT[trimmed.slice(0, -1)] + ':');
        }

        // Check for bullet or pipe separated tokens: e.g. "Roll No: 1 • MALE"
        for (const sep of [' • ', ' | ', ' - ']) {
            if (trimmed.includes(sep)) {
                const parts = trimmed.split(sep);
                const transParts = parts.map(p => translateText(p));
                if (transParts.some((p, i) => p !== parts[i])) {
                    return text.replace(trimmed, transParts.join(sep));
                }
            }
        }

        // Greedy phrase / word substitution for compound names or tokens
        let modified = text;
        for (const key of sortedKeys) {
            if (key.length >= 3 && modified.includes(key)) {
                const escaped = key.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
                const regex = new RegExp('\\b' + escaped + '\\b', 'g');
                if (regex.test(modified)) {
                    modified = modified.replace(regex, UR_DICT[key]);
                }
            }
        }
        return modified;
    }

    function translateNode(node) {
        if (!node) return;

        // Skip scripts, styles, pre, code
        const tagName = node.tagName ? node.tagName.toLowerCase() : '';
        if (['script', 'style', 'code', 'pre', 'textarea'].includes(tagName)) {
            return;
        }

        // Translate attributes on elements
        if (node.nodeType === Node.ELEMENT_NODE) {
            if (node.placeholder) {
                node.placeholder = translateText(node.placeholder);
            }
            if (node.title) {
                node.title = translateText(node.title);
            }
            if (node.tagName === 'INPUT' && (node.type === 'submit' || node.type === 'button') && node.value) {
                node.value = translateText(node.value);
            }
        }

        // Translate text nodes
        if (node.nodeType === Node.TEXT_NODE) {
            const raw = node.nodeValue;
            if (raw && raw.trim().length > 0) {
                const translated = translateText(raw);
                if (translated !== raw) {
                    node.nodeValue = translated;
                }
            }
        }

        // Recursively traverse children
        for (let child = node.firstChild; child; child = child.nextSibling) {
            translateNode(child);
        }
    }

    function runClientTranslation() {
        if (document.body) {
            translateNode(document.body);
        }
    }

    // Run on initial load
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', runClientTranslation);
    } else {
        runClientTranslation();
    }

    // Observe dynamic insertions (modals, AJAX, dynamic rows)
    const observer = new MutationObserver((mutations) => {
        mutations.forEach((mutation) => {
            mutation.addedNodes.forEach((node) => {
                translateNode(node);
            });
        });
    });

    if (document.body) {
        observer.observe(document.body, { childList: true, subtree: true });
    } else {
        document.addEventListener('DOMContentLoaded', () => {
            observer.observe(document.body, { childList: true, subtree: true });
        });
    }
})();
