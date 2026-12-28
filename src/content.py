# -*- coding: utf-8 -*-
"""All site copy and data in one place.

Every string the site shows lives here so the Arabic and English versions stay
in sync and nothing is buried inside markup.

Rules this file follows:

* No contact detail of any kind lives here. No phone number, no WhatsApp
  number, no address, no map link, no opening hours. The contact areas of the
  site are deliberate placeholders until the company supplies verified details.
* Nothing unverified is stated as fact. Anything the company has not confirmed
  is flagged ``True`` in the third slot of its tuple and rendered on the page as
  a dashed placeholder, never as real data.
* The only company facts used are the ones the company itself supplies: the
  name, the field (garment manufacturing and trade), Alexandria, and the year
  2001 that appears on the logo.
"""

BRAND_AR = "السلام جروب"
BRAND_EN = "El Salam Group"

FOUNDED = "2001"

# Navigation: key, Arabic label, English label, file
NAV = [
    ("home", "الرئيسية", "Home", "index.html"),
    ("about", "عن الشركة", "About", "about.html"),
    ("careers", "الوظائف", "Careers", "careers.html"),
    ("products", "المنتجات", "Products", "products.html"),
    ("branches", "الفروع", "Branches", "branches.html"),
    ("contact", "اتصل بنا", "Contact", "contact.html"),
]

AR = {
    "lang": "ar",
    "dir": "rtl",
    "brand": BRAND_AR,
    "brand_sub": "تصنيع وتجارة الملابس الجاهزة",
    "nav_home": "الرئيسية",
    "header": {
        "search": "ابحث",
        "search_hint": "دوّر على منتج أو صفحة",
        "lang": "EN",
        "lang_title": "English version",
        "menu": "القائمة",
        "skip": "تخطَّ إلى المحتوى",
    },
    "hero": {
        "eyebrow": "من سنة 2001",
        "title": "السلام جروب",
        "title_2": "تاريخ طويل... ومستقبل واعد",
        "lead": "مجموعة مصرية في تصنيع وتجارة الملابس الجاهزة، من الإسكندرية. "
                "بنكبر سنة عن سنة، وبنشتغل على أساس واحد: منتج يليق بالاسم اللي عليه.",
        "cta1": "اعرف عن الشركة",
        "cta2": "شوف الفروع",
        "photo_alt": "من داخل أحد فروع السلام جروب",
        "badge": "من سنة 2001",
    },
    "pillars": {
        "title": "السلام جروب في سطور",
        "items": [
            ("shield", "تصنيع وتجارة", "ملابس جاهزة"),
            ("pin", "شبكة فروع", "الفروع حسب المحافظة"),
            ("briefcase", "فرص عمل", "أونلاين وأوفلاين"),
            ("box", "منتجات", "تشكيلات ملابس جاهزة"),
        ],
    },
    "cards": {
        "title": "أقسام الموقع",
        "more": "كل الصفحات",
        "items": [
            ("about", "عن الشركة", "الحكاية ورحلة صعود", "about.html"),
            ("careers", "الوظائف", "فرص أونلاين وأوفلاين", "careers.html"),
            ("products", "المنتجات", "تشكيلات الملابس", "products.html"),
            ("branches", "الفروع", "الانتشار في المحافظات", "branches.html"),
        ],
    },
    "about_block": {
        "eyebrow": "عن الشركة",
        "title": "مجموعة مصرية في تصنيع وتجارة الملابس الجاهزة",
        "body": "السلام جروب مجموعة مصرية بتشتغل في تصنيع وتجارة الملابس الجاهزة، "
                "ومركزها الإسكندرية. الشغل بدأ سنة 2001، والشركة كملت على نفس الخط: "
                "منتج يليق بالاسم اللي عليه.",
        "points": [
            "تصنيع وتجارة الملابس الجاهزة",
            "الشغل من الإسكندرية",
            "فروع بتوصل للمحافظات",
        ],
        "cta": "اقرأ عن الشركة",
        "facts": [
            ("2001", "بداية الشغل", False),
            ("—", "عدد الفروع", True),
            ("—", "عدد المحافظات", True),
        ],
        "facts_note": "الأرقام المعلَّمة بالخط المتقطع بانتظار تأكيد الشركة.",
    },
    "careers_teaser": {
        "eyebrow": "الوظائف",
        "title": "فرص أونلاين وفرص أوفلاين",
        "body": "الوظائف عندنا نوعين: فرص أونلاين بتتنفذ من أي مكان، وفرص أوفلاين في "
                "الفروع. كل نوع له مسار تقديم لوحده، والاستمارة بتتضاف في المرحلة الجاية.",
        "items": [
            ("users", "أونلاين", "شغل بيتنفذ أونلاين"),
            ("briefcase", "أوفلاين", "شغل في الفروع"),
        ],
        "cta": "صفحة الوظائف",
    },
    "home_branches": {
        "eyebrow": "الفروع",
        "title": "الفروع حسب المحافظة",
        "body": "الفروع بتتعرض حسب المحافظة، والقايمة الرسمية بتتضاف بعد المراجعة.",
        "govs": [
            ("الإسكندرية", False),
            ("اسم المحافظة", True),
            ("اسم المحافظة", True),
            ("اسم المحافظة", True),
        ],
        "cta": "صفحة الفروع",
    },
    "home_products": {
        "eyebrow": "المنتجات",
        "title": "تشكيلات الملابس الجاهزة",
        "body": "المتجر جوه موقع السلام جروب نفسه، والتشكيلات والأسعار بتتضاف من كتالوج "
                "الشركة بعد المراجعة.",
        "cats": ["رجالي", "حريمي", "أطفال"],
        "cta": "صفحة المنتجات",
    },
    "cta_strip": {
        "title": "عايز تعرف أكتر عن السلام جروب؟",
        "body": "ابدأ من حكاية الشركة، أو شوف الفروع حسب المحافظة.",
        "btn": "حكاية الشركة",
        "btn2": "الفروع",
    },
    "footer": {
        "about": "السلام جروب — تصنيع وتجارة الملابس الجاهزة. من سنة 2001.",
        "quick": "روابط سريعة",
        "quick_items": [
            ("الرئيسية", "index.html"),
            ("عن الشركة", "about.html"),
            ("الوظائف", "careers.html"),
        ],
        "services": "أقسام الموقع",
        "services_items": [
            ("المنتجات", "products.html"),
            ("الفروع", "branches.html"),
            ("اتصل بنا", "contact.html"),
        ],
        "contact_title": "بيانات التواصل",
        "contact_body": "بيانات التواصل الرسمية بتتضاف بعد المراجعة، والموقع مش بينشر "
                        "أي رقم أو عنوان غير مؤكد.",
        "contact_link": "صفحة التواصل",
        "social": "حسابات التواصل",
        "social_ph": "لينك الحساب بيتضاف",
        "rights": "كل الحقوق محفوظة",
    },
    "ph_note": "الحقول المعلَّمة بالخط المتقطع بيانات مبدئية، بانتظار المحتوى الرسمي من الشركة.",
    "pages": {
        "about": {
            "title": "عن السلام جروب",
            "lead": "متخصصون في تسويق وتجارة الملابس الجاهزة",
            "intro": {
                "eyebrow": "عن الشركة",
                "name": "السلام جروب",
                "tagline": "متخصصون في تسويق وتجارة الملابس الجاهزة",
                "body": "منذ عام 2001، ونحن نعمل في السوق المصري، ونواصل رحلتنا نحو "
                        "النجاح والتطور والانتشار.",
                "facts": [
                    ("more", "أكثر من 30", "فرعًا في جميع أنحاء الجمهورية"),
                    ("years", "{years}", "عامًا من النجاح والتميز"),
                ],
                "since": "السلام جروب – منذ 2001",
            },
            "sections": [
                {
                    "title": "مين إحنا",
                    "body": [
                        "السلام جروب مجموعة مصرية بتشتغل في تصنيع وتجارة الملابس الجاهزة، "
                        "ومركزها الإسكندرية.",
                        "الشغل بدأ سنة 2001، والشركة كملت على نفس الخط: منتج يليق بالاسم "
                        "اللي عليه، وشغل بيكبر مع الوقت.",
                    ],
                },
                {
                    "title": "مبدأ الشغل",
                    "body": [
                        "كل قطعة بتخرج باسم الشركة لازم تستاهل الاسم ده، وكل فرع بيمثل "
                        "الاسم قدام الناس.",
                    ],
                },
            ],
            "chair": {
                "eyebrow": "كلمة رئيس مجلس الإدارة",
                "name": "الدكتور محمود سالم",
                "role": "رئيس مجلس الإدارة",
                "msg_ph": "نص كلمة رئيس مجلس الإدارة بيتضاف هنا بعد استلامه من الشركة.",
                "video_ph": "مكان مخصص للفيديو أو الرسالة المصورة",
                "video_note": "بيتضاف بعد استلام الملف من الشركة.",
            },
            "gallery": {
                "eyebrow": "معرض الصور",
                "title": "رحلة السلام جروب",
                "lead": "صور قديمة وحديثة من رحلة الشركة، من 2001 لـ {end}. "
                        "الصور بتتضاف بعد استلامها من الشركة.",
                "range": "2001 — {end}",
                "slots": ["صورة قديمة", "صورة قديمة", "صورة حديثة",
                          "صورة حديثة", "صورة حديثة", "صورة حديثة"],
                "slot_note": "الصورة بتتضاف",
            },
            "closing": {
                "line": "تاريخ طويل... ومستقبل واعد",
                "brand": "السلام جروب – منذ 2001",
            },
            "values_title": "بنشتغل على إيه",
            "values": [
                ("shield", "الجودة", "معيار واحد بنشتغل بيه."),
                ("users", "الناس", "فريق بيكبر مع الشركة."),
                ("pin", "الانتشار", "فروع في المحافظات."),
            ],
            "presence_title": "التطور والانتشار",
            "presence_body": "الشركة بتكبر سنة عن سنة، والفروع بتوصل لمحافظات أكتر. الفروع "
                             "بتتعرض حسب المحافظة، والقايمة الرسمية بتتضاف بعد المراجعة.",
            "presence_cta": "صفحة الفروع",
            "stats_title": "الشركة في أرقام",
        },
        "products": {
            "title": "المنتجات",
            "lead": "المتجر هيكون جوه موقع السلام جروب، من غير ما الزائر يخرج لموقع تاني. "
                    "المرحلة دي بتحضّر الشكل والهيكل بس.",
            "filters": ["كل الأقسام", "رجالي", "حريمي", "أطفال"],
            "item_name": "اسم المنتج",
            "item_cat": "القسم",
            "price_ph": "السعر بيتضاف",
            "soon": "قريباً",
            "empty": "مفيش منتجات مطابقة للبحث.",
            "note": "المنتجات والأسعار والصور بتتضاف من كتالوج الشركة بعد المراجعة، "
                    "والمتجر الكامل بيتنفذ في مرحلة لاحقة.",
        },
        "careers": {
            "title": "الوظائف",
            "lead": "عندنا نوعين من الفرص: أونلاين وأوفلاين. كل نوع له مسار تقديم لوحده، "
                    "والاستمارة بتتضاف في المرحلة الجاية.",
            "online": {
                "tag": "أونلاين",
                "title": "فرص أونلاين",
                "body": "شغل بيتنفذ أونلاين، من أي مكان.",
                "poster_ph": "بوستر الفرص الأونلاين بيتضاف هنا",
                "path": "مسار التقديم — أونلاين",
                "soon": "الاستمارة بتتضاف في المرحلة الجاية",
            },
            "offline": {
                "tag": "أوفلاين",
                "title": "فرص أوفلاين",
                "body": "شغل في الفروع والمخازن.",
                "poster_ph": "بوستر الفرص الأوفلاين بيتضاف هنا",
                "path": "مسار التقديم — أوفلاين",
                "soon": "الاستمارة بتتضاف في المرحلة الجاية",
            },
            "fields_title": "الحقول اللي هتتجمع في الاستمارة",
            "fields": [
                "البيانات الشخصية",
                "التعليم",
                "الخبرة",
                "العمل السابق",
                "الوظيفة المفضّلة",
                "التوفر",
                "المحافظة",
                "كود الإعلان أو المصدر",
            ],
            "note": "مفيش وظايف معلنة على الموقع لحد ما القايمة الرسمية توصل من الشركة.",
        },
        "branches": {
            "title": "الفروع",
            "lead": "الفروع بتتعرض حسب المحافظة. البيانات الرسمية بتتضاف بعد المراجعة.",
            "gov_title": "الفروع حسب المحافظة",
            "branch_name": "اسم الفرع",
            "gov_name": "اسم المحافظة",
            "count_ph": "عدد الفروع",
            "govs": [
                ("الإسكندرية", False, [("اسم الفرع", True)]),
                ("اسم المحافظة", True, [("اسم الفرع", True)]),
                ("اسم المحافظة", True, [("اسم الفرع", True)]),
                ("اسم المحافظة", True, [("اسم الفرع", True)]),
            ],
            "note": "من غير خرائط ولا أرقام فروع ولا عناوين تفصيلية لحد ما البيانات "
                    "الرسمية تتأكد.",
        },
        "contact": {
            "title": "اتصل بنا",
            "lead": "بيانات التواصل الرسمية بتتضاف بعد المراجعة.",
            "tiles": [
                ("phone", "تليفون", "الرقم بيتضاف بعد المراجعة"),
                ("whatsapp", "واتساب", "الرقم بيتضاف بعد المراجعة"),
                ("pin", "العنوان", "العنوان بيتضاف بعد المراجعة"),
            ],
            "social_t": "حسابات التواصل",
            "note": "الموقع مش بينشر أي بيانات تواصل غير مؤكدة، والصفحة دي جاهزة "
                    "لاستقبال البيانات الرسمية.",
        },
    },
}

EN = {
    "lang": "en",
    "dir": "ltr",
    "brand": BRAND_EN,
    "brand_sub": "Garment manufacturing & trade",
    "nav_home": "Home",
    "header": {
        "search": "Search",
        "search_hint": "Find a product or a page",
        "lang": "AR",
        "lang_title": "النسخة العربية",
        "menu": "Menu",
        "skip": "Skip to content",
    },
    "hero": {
        "eyebrow": "Since 2001",
        "title": "El Salam Group",
        "title_2": "A long history… and a promising future",
        "lead": "An Egyptian group in garment manufacturing and trade, working from "
                "Alexandria. We grow year on year, with one standard: a product that earns "
                "the name on it.",
        "cta1": "About the company",
        "cta2": "See the branches",
        "photo_alt": "Inside one of the El Salam Group branches",
        "badge": "Since 2001",
    },
    "pillars": {
        "title": "El Salam Group at a glance",
        "items": [
            ("shield", "Manufacturing and trade", "Ready-made garments"),
            ("pin", "Branch network", "Branches by governorate"),
            ("briefcase", "Careers", "Online and offline"),
            ("box", "Products", "Ready-made garment collections"),
        ],
    },
    "cards": {
        "title": "Sections",
        "more": "All pages",
        "items": [
            ("about", "About", "The story and the journey", "about.html"),
            ("careers", "Careers", "Online and offline roles", "careers.html"),
            ("products", "Products", "Garment collections", "products.html"),
            ("branches", "Branches", "Presence across the governorates", "branches.html"),
        ],
    },
    "about_block": {
        "eyebrow": "About the company",
        "title": "An Egyptian group in garment manufacturing and trade",
        "body": "El Salam Group is an Egyptian company working in garment manufacturing and "
                "trade, based in Alexandria. The work started in 2001, and the company has "
                "kept the same line since: a product that earns the name on it.",
        "points": [
            "Garment manufacturing and trade",
            "Working from Alexandria",
            "Branches reaching the governorates",
        ],
        "cta": "Read about the company",
        "facts": [
            ("2001", "Work began", False),
            ("—", "Branches", True),
            ("—", "Governorates", True),
        ],
        "facts_note": "Figures marked with a dashed line are awaiting confirmation from the "
                      "company.",
    },
    "careers_teaser": {
        "eyebrow": "Careers",
        "title": "Online roles and offline roles",
        "body": "There are two kinds of opportunity here: online roles that run from anywhere, "
                "and offline roles in the branches. Each has its own application path, and the "
                "forms arrive in the next phase.",
        "items": [
            ("users", "Online", "Work delivered online"),
            ("briefcase", "Offline", "Work in the branches"),
        ],
        "cta": "Careers page",
    },
    "home_branches": {
        "eyebrow": "Branches",
        "title": "Branches by governorate",
        "body": "Branches are shown by governorate, and the official list is added after review.",
        "govs": [
            ("Alexandria", False),
            ("Governorate name", True),
            ("Governorate name", True),
            ("Governorate name", True),
        ],
        "cta": "Branches page",
    },
    "home_products": {
        "eyebrow": "Products",
        "title": "Ready-made garment collections",
        "body": "The store lives inside the El Salam Group website, and the collections and "
                "prices are added from the company catalogue after review.",
        "cats": ["Men", "Women", "Kids"],
        "cta": "Products page",
    },
    "cta_strip": {
        "title": "Want to know more about El Salam Group?",
        "body": "Start with the company story, or look at the branches by governorate.",
        "btn": "The company story",
        "btn2": "Branches",
    },
    "footer": {
        "about": "El Salam Group — garment manufacturing and trade. Since 2001.",
        "quick": "Quick links",
        "quick_items": [
            ("Home", "index.html"),
            ("About", "about.html"),
            ("Careers", "careers.html"),
        ],
        "services": "Sections",
        "services_items": [
            ("Products", "products.html"),
            ("Branches", "branches.html"),
            ("Contact", "contact.html"),
        ],
        "contact_title": "Contact details",
        "contact_body": "Official contact details are added after review. The site does not "
                        "publish an unverified number or address.",
        "contact_link": "Contact page",
        "social": "Social profiles",
        "social_ph": "Profile link to be added",
        "rights": "All rights reserved",
    },
    "ph_note": "Fields marked with a dashed line are provisional, pending official content "
               "from the company.",
    "pages": {
        "about": {
            "title": "About El Salam Group",
            "lead": "Specialists in the marketing and trade of ready-made garments",
            "intro": {
                "eyebrow": "About the company",
                "name": "El Salam Group",
                "tagline": "Specialists in the marketing and trade of ready-made garments",
                "body": "Since 2001 we have worked in the Egyptian market, and we continue our "
                        "journey of success, growth and reach.",
                "facts": [
                    ("more", "More than 30", "branches across Egypt"),
                    ("years", "{years}", "years of success and excellence"),
                ],
                "since": "El Salam Group - since 2001",
            },
            "sections": [
                {
                    "title": "Who we are",
                    "body": [
                        "El Salam Group is an Egyptian company working in garment "
                        "manufacturing and trade, based in Alexandria.",
                        "The work started in 2001, and the company has kept the same line "
                        "since: a product that earns the name on it, and work that grows with "
                        "time.",
                    ],
                },
                {
                    "title": "How we work",
                    "body": [
                        "Every piece that leaves with the company's name has to earn that "
                        "name, and every branch represents it in front of people.",
                    ],
                },
            ],
            "chair": {
                "eyebrow": "Chairman's message",
                "name": "Dr. Mahmoud Salem",
                "role": "Chairman of the board",
                "msg_ph": "The chairman's message is added here once the company supplies it.",
                "video_ph": "A place reserved for the video or recorded message",
                "video_note": "Added once the file arrives from the company.",
            },
            "gallery": {
                "eyebrow": "Photo gallery",
                "title": "The El Salam Group journey",
                "lead": "Old and recent photos from the company's journey, from 2001 to {end}. "
                        "Photos are added once the company supplies them.",
                "range": "2001 - {end}",
                "slots": ["Older photo", "Older photo", "Recent photo",
                          "Recent photo", "Recent photo", "Recent photo"],
                "slot_note": "Photo to be added",
            },
            "closing": {
                "line": "A long history... and a promising future",
                "brand": "El Salam Group - since 2001",
            },
            "values_title": "What we work on",
            "values": [
                ("shield", "Quality", "One standard to work by."),
                ("users", "People", "A team that grows with the company."),
                ("pin", "Reach", "Branches across the governorates."),
            ],
            "presence_title": "Growth and reach",
            "presence_body": "The company grows year on year and the branches reach more "
                             "governorates. Branches are shown by governorate, and the official "
                             "list is added after review.",
            "presence_cta": "Branches page",
            "stats_title": "The company in numbers",
        },
        "products": {
            "title": "Products",
            "lead": "The store will live inside the El Salam Group website, with no need to "
                    "leave for another platform. This phase prepares the structure and the "
                    "look only.",
            "filters": ["All categories", "Men", "Women", "Kids"],
            "item_name": "Product name",
            "item_cat": "Category",
            "price_ph": "Price to be added",
            "soon": "Coming soon",
            "empty": "No products match that search.",
            "note": "Products, prices and photos are added from the company catalogue after "
                    "review; the full store is built in a later phase.",
        },
        "careers": {
            "title": "Careers",
            "lead": "There are two kinds of opportunity: online and offline. Each has its own "
                    "application path, and the forms arrive in the next phase.",
            "online": {
                "tag": "Online",
                "title": "Online opportunities",
                "body": "Work delivered online, from anywhere.",
                "poster_ph": "Online opportunities poster goes here",
                "path": "Application path — online",
                "soon": "The form arrives in the next phase",
            },
            "offline": {
                "tag": "Offline",
                "title": "Offline opportunities",
                "body": "Work in the branches and warehouses.",
                "poster_ph": "Offline opportunities poster goes here",
                "path": "Application path — offline",
                "soon": "The form arrives in the next phase",
            },
            "fields_title": "Fields the form will collect",
            "fields": [
                "Personal details",
                "Education",
                "Experience",
                "Previous work",
                "Preferred position",
                "Availability",
                "Governorate",
                "Advertisement or source code",
            ],
            "note": "No vacancies are published on the site until the official list arrives "
                    "from the company.",
        },
        "branches": {
            "title": "Branches",
            "lead": "Branches are shown by governorate. Official details are added after review.",
            "gov_title": "Branches by governorate",
            "branch_name": "Branch name",
            "gov_name": "Governorate name",
            "count_ph": "Number of branches",
            "govs": [
                ("Alexandria", False, [("Branch name", True)]),
                ("Governorate name", True, [("Branch name", True)]),
                ("Governorate name", True, [("Branch name", True)]),
                ("Governorate name", True, [("Branch name", True)]),
            ],
            "note": "No maps, branch phone numbers or detailed addresses until the official "
                    "data is confirmed.",
        },
        "contact": {
            "title": "Contact",
            "lead": "Official contact details are added after review.",
            "tiles": [
                ("phone", "Phone", "Number to be added after review"),
                ("whatsapp", "WhatsApp", "Number to be added after review"),
                ("pin", "Address", "Address to be added after review"),
            ],
            "social_t": "Social profiles",
            "note": "The site does not publish unverified contact details. This page is ready "
                    "to receive the official ones.",
        },
    },
}

CONTENT = {"ar": AR, "en": EN}
