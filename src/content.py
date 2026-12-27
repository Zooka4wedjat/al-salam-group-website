# -*- coding: utf-8 -*-
"""All site copy and data in one place.

Every string the site shows lives here so the Arabic and English versions stay
in sync and nothing is buried inside markup. Anything the company has not
confirmed yet is marked with a ``ph`` flag and rendered as a dashed placeholder
on the page, never as real data.
"""

BRAND_AR = "السلام جروب"
BRAND_EN = "El Salam Group"

# ---- Confirmed contact details (from the company's own page) -----------------
PHONE_DISPLAY = "010 70793553"
PHONE_HREF = "tel:+201070793553"
WHATSAPP_DISPLAY = "+20 10 00815026"
WHATSAPP_HREF = "https://wa.me/201000815026"
ADDRESS_AR = "44 شارع محمد جلال حماد، متفرع من شارع جمال عبد الناصر، ميامي، الإسكندرية"
ADDRESS_EN = "44 Mohamed Galal Hammad St., off Gamal Abdel Nasser St., Miami, Alexandria"
MAP_HREF = ("https://www.google.com/maps/search/?api=1&query="
            "44+Mohamed+Galal+Hammad+St+Miami+Alexandria+Egypt")
HOURS_AR = "السبت – الخميس، 10 ص – 8 م"
HOURS_EN = "Sat – Thu, 10 am – 8 pm"
FOUNDED = "2001"

# Navigation: key, Arabic label, English label, file
NAV = [
    ("home", "الرئيسية", "Home", "index.html"),
    ("about", "عن الشركة", "About", "about.html"),
    ("products", "المنتجات", "Products", "products.html"),
    ("careers", "الوظائف", "Careers", "careers.html"),
    ("branches", "الفروع", "Branches", "branches.html"),
    ("contact", "اتصل بنا", "Contact", "contact.html"),
]

AR = {
    "lang": "ar",
    "dir": "rtl",
    "brand": BRAND_AR,
    "brand_sub": "تصنيع وتجارة الملابس الجاهزة",
    "nav_home": "الرئيسية",
    "topbar": {
        "phone": PHONE_DISPLAY,
        "address": ADDRESS_AR,
        "hours": HOURS_AR,
    },
    "header": {
        "search": "ابحث",
        "search_hint": "دوّر على منتج أو صفحة",
        "search_action": "ابحث",
        "lang": "EN",
        "lang_title": "English version",
        "menu": "القائمة",
        "skip": "تخطَّ إلى المحتوى",
        "whatsapp": "واتساب",
    },
    "hero": {
        "eyebrow": "من سنة 2001 · أكثر من 25 عاماً في السوق",
        "title": "السلام جروب",
        "lead": "مجموعة مصرية في تصنيع وتجارة الملابس الجاهزة، من الإسكندرية لكل المحافظات. "
                "شغلنا مبني على الجودة والالتزام، ومن سنة 2001 وإحنا على نفس الطريق.",
        "cta1": "اعرف عن الشركة",
        "cta2": "كلمنا على واتساب",
        "photo_alt": "فرع من فروع السلام جروب",
        "badge": "من سنة 2001",
    },
    "features": {
        "title": "ليه السلام جروب",
        "items": [
            ("pin", "فروع متعددة", "30 فرع في المحافظات"),
            ("briefcase", "فرص عمل", "وظايف في الفروع والمخازن"),
            ("box", "نوع المنتجات", "تشكيلات ملابس جاهزة"),
            ("shield", "جودة مضمونة", "مراجعة على كل قطعة"),
        ],
    },
    "cards": {
        "title": "أهم الأقسام",
        "more": "الكل",
        "items": [
            ("products", "المتجر", "تشكيلات الملابس", "products.html"),
            ("careers", "الوظايف", "انضم لفريق السلام جروب", "careers.html"),
            ("branches", "فروعنا", "30 فرع في المحافظات", "branches.html"),
        ],
    },
    "about_block": {
        "eyebrow": "عن الشركة",
        "title": "مجموعة مصرية في تصنيع وتجارة الملابس الجاهزة",
        "body": "السلام جروب شركة مصرية بتشتغل في تصنيع وتجارة الملابس الجاهزة، مركزها في "
                "الإسكندرية، وبتخدم المحافظات من خلال شبكة فروع. بدأنا سنة 2001، وكملنا "
                "على نفس المبدأ: منتج يليق بالناس اللي بتشتريه.",
        "points": [
            "تصنيع وتجارة الملابس الجاهزة",
            "شبكة فروع في المحافظات",
            "فريق بيكبر مع الشركة",
        ],
        "cta": "اقرأ المزيد",
        "stats": [
            ("25+", "سنة خبرة"),
            ("30", "فرع"),
            ("—", "محافظة", True),
        ],
        "stats_note": "الأرقام المعلَّمة بالخط المتقطع بتتأكد من الشركة.",
    },
    "cta_strip": {
        "title": "عندك سؤال أو عايز تطلب؟",
        "body": "كلمنا على واتساب أو على التليفون، وهنرد عليك في أسرع وقت.",
        "btn": "كلمنا على واتساب",
        "btn2": "كل الأرقام",
    },
    "footer": {
        "about": "السلام جروب — تصنيع وتجارة الملابس الجاهزة. من سنة 2001.",
        "quick": "روابط سريعة",
        "services": "خدماتنا",
        "services_items": [
            ("المتجر", "products.html"),
            ("الوظايف", "careers.html"),
            ("الفروع", "branches.html"),
            ("اتصل بنا", "contact.html"),
        ],
        "newsletter": "خليك على تواصل",
        "newsletter_body": "سيب رقمك أو ايميلك وهنبعتلك كل جديد. (الخدمة لسه مش مفعّلة)",
        "newsletter_ph": "رقم الموبايل أو الايميل",
        "newsletter_btn": "اشترك",
        "newsletter_note": "الفورم مش متوصل بخدمة بعد — بيتعرض كتصميم.",
        "social": "حساباتنا",
        "social_ph": "لينك الحساب بيتضاف",
        "rights": "كل الحقوق محفوظة",
        "made": "السلام جروب",
    },
    "ph_note": "الحقول المعلَّمة بالخط المتقطع بيانات مبدئية، بانتظار المحتوى الرسمي من الشركة.",
    "pages": {
        "about": {
            "title": "عن الشركة",
            "lead": "من سنة 2001، السلام جروب بتشتغل في تصنيع وتجارة الملابس الجاهزة من الإسكندرية.",
            "sections": [
                {
                    "title": "مين إحنا",
                    "body": [
                        "السلام جروب مجموعة مصرية مقرها الإسكندرية، بتشتغل في تصنيع وتجارة "
                        "الملابس الجاهزة. الشغل بدأ سنة 2001، ومن وقتها الشركة بتكبر في "
                        "التصنيع وفي شبكة الفروع.",
                        "بنشتغل على تشكيلات ملابس جاهزة، وبنوصل للمحافظات من خلال فروع "
                        "الشركة. الفريق بيكبر مع الشركة، والوظايف متاحة بشكل مستمر في "
                        "الفروع والمخازن.",
                    ],
                },
                {
                    "title": "مبدأ الشغل",
                    "body": [
                        "كل قطعة بتخرج باسم الشركة لازم تعدّي على مراجعة، وكل فرع بيمثل "
                        "الاسم قدام الناس. عشان كده الجودة والالتزام عندنا مش شعارات، "
                        "دي طريقة شغل يومية.",
                    ],
                },
            ],
            "timeline_title": "المسيرة",
            "timeline": [
                ("2001", "التأسيس", "بداية الشغل في تصنيع وتجارة الملابس الجاهزة."),
                ("اليوم", "شبكة فروع", "30 فرع في المحافظات (بيتأكد)."),
                ("بعد كده", "مرحلة جديدة", "التوسع في الفروع والمنتجات — التفاصيل بتتكتب هنا.", True),
            ],
            "values_title": "بنشتغل على إيه",
            "values": [
                ("shield", "الجودة", "مراجعة على كل قطعة قبل ما توصل للعميل."),
                ("users", "الناس", "فريق بيكبر مع الشركة، وفرص عمل متاحة."),
                ("pin", "الانتشار", "فروع بتقرب المنتج من المحافظات."),
            ],
            "stats_title": "الشركة في أرقام",
        },
        "products": {
            "title": "المنتجات",
            "lead": "تشكيلات ملابس جاهزة من تصنيع السلام جروب. المنتجات المعروضة هنا "
                    "نماذج تصميم لحد ما تتضاف التشكيلة الرسمية.",
            "filters": ["كل المنتجات", "رجالي", "حريمي", "أطفال"],
            "all": "المنتجات",
            "item_name": "اسم المنتج",
            "item_cat": "القسم",
            "item_price": "السعر",
            "price_ph": "— ج.م",
            "order": "اطلب على واتساب",
            "empty": "مفيش منتجات مطابقة للبحث.",
            "note": "الكروت دي أماكن محجوزة للمنتجات — الاسم والسعر والصورة بيتحطوا من "
                    "كتالوج الشركة.",
        },
        "careers": {
            "title": "الوظايف",
            "lead": "السلام جروب بتوظف بشكل مستمر في الفروع والمخازن. لو حابب تنضم "
                    "للفريق، ابعتلنا على واتساب.",
            "perks_title": "ليه تشتغل معانا",
            "perks": [
                ("home", "سكن مجهز للمغتربين", False),
                ("truck", "مواصلات حسب الفرع", True),
                ("star", "باقي المزايا تتكتب هنا", True),
            ],
            "jobs_title": "الوظايف المتاحة",
            "job_name": "اسم الوظيفة",
            "job_dept": "القسم",
            "job_type": "دوام كامل",
            "job_place": "الفرع",
            "apply": "قدّم على وظيفة",
            "note": "الوظايف المعروضة نماذج بانتظار قائمة الوظايف الرسمية من الشركة.",
            "cta_title": "مفيش وظيفة مناسبة؟",
            "cta_body": "ابعتلنا على واتساب وقولنا بتدور على إيه، وهنكلمك لو فيه مكان.",
        },
        "branches": {
            "title": "الفروع",
            "lead": "شبكة فروع السلام جروب في المحافظات. فرع ميامي هو العنوان الرسمي "
                    "المتاح، وباقي الفروع بتتضاف.",
            "real_label": "الفرع الرئيسي",
            "real_name": "فرع ميامي — الإسكندرية",
            "details": "التفاصيل",
            "branch_name": "اسم الفرع",
            "branch_addr": "العنوان",
            "branch_hours": "المواعيد",
            "directions": "الاتجاهات على الخريطة",
            "call": "اتصل",
            "note": "الفروع المعلَّمة بالخط المتقطع بانتظار بياناتها الرسمية.",
        },
        "contact": {
            "title": "اتصل بنا",
            "lead": "كلمنا على التليفون أو واتساب، أو تعالى لفرع ميامي.",
            "phone_t": "تليفون",
            "wa_t": "واتساب",
            "addr_t": "العنوان",
            "hours_t": "مواعيد العمل",
            "social_t": "حسابات التواصل",
            "map": "افتح على الخريطة",
            "note": "الشركة مش بتستخدم ايميل للتواصل حالياً، فالتواصل على التليفون أو "
                    "واتساب. لينكات الحسابات بتتضاف لما تتأكد.",
        },
    },
}

EN = {
    "lang": "en",
    "dir": "ltr",
    "brand": BRAND_EN,
    "brand_sub": "Garment manufacturing & trade",
    "nav_home": "Home",
    "topbar": {
        "phone": PHONE_DISPLAY,
        "address": ADDRESS_EN,
        "hours": HOURS_EN,
    },
    "header": {
        "search": "Search",
        "search_hint": "Find a product or a page",
        "search_action": "Search",
        "lang": "AR",
        "lang_title": "النسخة العربية",
        "menu": "Menu",
        "skip": "Skip to content",
        "whatsapp": "WhatsApp",
    },
    "hero": {
        "eyebrow": "Since 2001 · more than 25 years in the market",
        "title": "El Salam Group",
        "lead": "An Egyptian group in garment manufacturing and trade, based in Alexandria "
                "and serving the governorates through its branch network. We have worked to "
                "the same standard since 2001: quality and commitment.",
        "cta1": "About the company",
        "cta2": "Chat on WhatsApp",
        "photo_alt": "An El Salam Group branch",
        "badge": "Since 2001",
    },
    "features": {
        "title": "Why El Salam Group",
        "items": [
            ("pin", "Branch network", "30 branches across the governorates"),
            ("briefcase", "Careers", "Jobs in branches and warehouses"),
            ("box", "Products", "Ready-made garment collections"),
            ("shield", "Quality", "Every piece is checked"),
        ],
    },
    "cards": {
        "title": "Main sections",
        "more": "All",
        "items": [
            ("products", "Store", "Garment collections", "products.html"),
            ("careers", "Careers", "Join the El Salam Group team", "careers.html"),
            ("branches", "Branches", "30 branches across the governorates", "branches.html"),
        ],
    },
    "about_block": {
        "eyebrow": "About the company",
        "title": "An Egyptian group in garment manufacturing and trade",
        "body": "El Salam Group is an Egyptian company working in garment manufacturing and "
                "trade, based in Alexandria and serving the governorates through a branch "
                "network. We started in 2001 and have kept the same principle since: a product "
                "that earns the people who buy it.",
        "points": [
            "Garment manufacturing and trade",
            "A branch network across the governorates",
            "A team that grows with the company",
        ],
        "cta": "Read more",
        "stats": [
            ("25+", "Years of experience"),
            ("30", "Branches"),
            ("—", "Governorates", True),
        ],
        "stats_note": "Figures marked with a dashed line are being confirmed by the company.",
    },
    "cta_strip": {
        "title": "A question, or ready to order?",
        "body": "Message us on WhatsApp or call, and we will get back to you quickly.",
        "btn": "Chat on WhatsApp",
        "btn2": "All numbers",
    },
    "footer": {
        "about": "El Salam Group — garment manufacturing and trade. Since 2001.",
        "quick": "Quick links",
        "services": "Our services",
        "services_items": [
            ("Store", "products.html"),
            ("Careers", "careers.html"),
            ("Branches", "branches.html"),
            ("Contact", "contact.html"),
        ],
        "newsletter": "Stay in touch",
        "newsletter_body": "Leave your number or email and we will send you what is new. "
                           "(Not connected yet.)",
        "newsletter_ph": "Phone number or email",
        "newsletter_btn": "Subscribe",
        "newsletter_note": "This form is not connected to a service yet — shown as a design.",
        "social": "Follow us",
        "social_ph": "Profile link to be added",
        "rights": "All rights reserved",
        "made": "El Salam Group",
    },
    "ph_note": "Fields marked with a dashed line are provisional, pending official content "
               "from the company.",
    "pages": {
        "about": {
            "title": "About",
            "lead": "Since 2001, El Salam Group has worked in garment manufacturing and trade "
                    "from Alexandria.",
            "sections": [
                {
                    "title": "Who we are",
                    "body": [
                        "El Salam Group is an Egyptian group based in Alexandria, working in "
                        "garment manufacturing and trade. The work started in 2001, and the "
                        "company has grown in both manufacturing and its branch network since.",
                        "We work on ready-made garment collections and reach the governorates "
                        "through the company's branches. The team grows with the company, and "
                        "roles are regularly open in branches and warehouses.",
                    ],
                },
                {
                    "title": "How we work",
                    "body": [
                        "Every piece that leaves with the company's name is checked, and every "
                        "branch represents that name in front of customers. Quality and "
                        "commitment are a daily practice here, not a slogan.",
                    ],
                },
            ],
            "timeline_title": "Our story",
            "timeline": [
                ("2001", "Founded", "The start of garment manufacturing and trade."),
                ("Today", "Branch network", "30 branches across the governorates (to confirm)."),
                ("Next", "A new phase", "Growth in branches and products — details to come.", True),
            ],
            "values_title": "What we work on",
            "values": [
                ("shield", "Quality", "Every piece is checked before it reaches a customer."),
                ("users", "People", "A team that grows with the company, with roles open."),
                ("pin", "Reach", "Branches that bring the product closer to the governorates."),
            ],
            "stats_title": "The company in numbers",
        },
        "products": {
            "title": "Products",
            "lead": "Ready-made garment collections made by El Salam Group. The products shown "
                    "here are design placeholders until the official collection is added.",
            "filters": ["All products", "Men", "Women", "Kids"],
            "all": "Products",
            "item_name": "Product name",
            "item_cat": "Category",
            "item_price": "Price",
            "price_ph": "— EGP",
            "order": "Order on WhatsApp",
            "empty": "No products match that search.",
            "note": "These cards are placeholders for products — name, price and photo come "
                    "from the company's catalogue.",
        },
        "careers": {
            "title": "Careers",
            "lead": "El Salam Group hires regularly in branches and warehouses. If you would "
                    "like to join the team, message us on WhatsApp.",
            "perks_title": "Why work with us",
            "perks": [
                ("home", "Housing for relocating staff", False),
                ("truck", "Transport depends on the branch", True),
                ("star", "More benefits to be added", True),
            ],
            "jobs_title": "Open roles",
            "job_name": "Job title",
            "job_dept": "Department",
            "job_type": "Full time",
            "job_place": "Branch",
            "apply": "Apply for a role",
            "note": "The roles shown are placeholders, pending the company's official list.",
            "cta_title": "No role that fits?",
            "cta_body": "Message us on WhatsApp and tell us what you are looking for. We will "
                        "call you if a place opens.",
        },
        "branches": {
            "title": "Branches",
            "lead": "The El Salam Group branch network across the governorates. The Miami "
                    "branch is the official address available so far; the rest are being added.",
            "real_label": "Main branch",
            "real_name": "Miami branch — Alexandria",
            "details": "Details",
            "branch_name": "Branch name",
            "branch_addr": "Address",
            "branch_hours": "Opening hours",
            "directions": "Directions",
            "call": "Call",
            "note": "Branches marked with a dashed line are awaiting their official details.",
        },
        "contact": {
            "title": "Contact",
            "lead": "Call or message us on WhatsApp, or visit the Miami branch.",
            "phone_t": "Phone",
            "wa_t": "WhatsApp",
            "addr_t": "Address",
            "hours_t": "Opening hours",
            "social_t": "Social profiles",
            "map": "Open in maps",
            "note": "The company does not use email for contact at the moment, so please call "
                    "or message on WhatsApp. Profile links are added once confirmed.",
        },
    },
}

CONTENT = {"ar": AR, "en": EN}
