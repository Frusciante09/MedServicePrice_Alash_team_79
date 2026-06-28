"""Canonical service dictionary (>=200 positions).

Each entry: canonical RU name, KZ name, EN name, category, synonyms (RU/KZ/EN/
abbreviations used by the normalizer), `price` (base price in KZT) and optional
`duration` (turnaround in days). Base price + duration live here so the seed data
generator has a single source of truth (no parallel price table to keep in sync).

Categories: lab / doctor / diagnostics / procedure / dental
"""

# fmt: off
SERVICE_DICTIONARY = [
    # ============================ LAB — hematology ============================
    {"name": "Общий анализ крови (ОАК)", "name_kz": "Жалпы қан анализі", "name_en": "Complete Blood Count (CBC)", "category": "lab", "price": 2500, "duration": 1, "synonyms": ["ОАК", "CBC", "общий анализ крови", "клинический анализ крови", "жалпы қан анализі", "ОАК с лейкоформулой"]},
    {"name": "Общий анализ мочи (ОАМ)", "name_kz": "Жалпы зәр анализі", "name_en": "Urinalysis", "category": "lab", "price": 1800, "duration": 1, "synonyms": ["ОАМ", "общий анализ мочи", "урина", "жалпы зәр анализі"]},
    {"name": "СОЭ", "name_kz": "ЭТЖ (СОЭ)", "name_en": "ESR", "category": "lab", "price": 1200, "synonyms": ["СОЭ", "скорость оседания эритроцитов", "ESR", "ЭТЖ"]},
    {"name": "Лейкоцитарная формула", "name_kz": "Лейкоцитарлық формула", "name_en": "Leukocyte differential", "category": "lab", "price": 1900, "synonyms": ["лейкоформула", "лейкоцитарная формула", "leukocyte differential"]},
    {"name": "Ретикулоциты", "name_kz": "Ретикулоциттер", "name_en": "Reticulocytes", "category": "lab", "price": 2200, "synonyms": ["ретикулоциты", "reticulocytes"]},
    {"name": "Тромбоциты (по Фонио)", "name_kz": "Тромбоциттер (Фонио бойынша)", "name_en": "Platelet count (Fonio)", "category": "lab", "price": 1400, "synonyms": ["тромбоциты", "platelets", "тромбоциты по Фонио"]},
    {"name": "Гематокрит", "name_kz": "Гематокрит", "name_en": "Hematocrit", "category": "lab", "price": 1300, "synonyms": ["гематокрит", "hematocrit", "HCT"]},
    {"name": "Микроскопия мазка крови", "name_kz": "Қан жағындысының микроскопиясы", "name_en": "Blood smear microscopy", "category": "lab", "price": 2000, "synonyms": ["мазок крови", "микроскопия мазка", "blood smear"]},

    # ============================ LAB — biochemistry ============================
    {"name": "Глюкоза крови", "name_kz": "Қандағы глюкоза", "name_en": "Blood glucose", "category": "lab", "price": 1300, "synonyms": ["глюкоза", "сахар крови", "глюкоза крови", "blood glucose", "қандағы глюкоза"]},
    {"name": "Глюкозотолерантный тест (ГТТ)", "name_kz": "Глюкозаға төзімділік сынағы", "name_en": "Glucose tolerance test", "category": "lab", "price": 4000, "synonyms": ["ГТТ", "глюкозотолерантный тест", "тест толерантности к глюкозе", "GTT"]},
    {"name": "Гликированный гемоглобин (HbA1c)", "name_kz": "Гликирленген гемоглобин (HbA1c)", "name_en": "Glycated hemoglobin (HbA1c)", "category": "lab", "price": 4500, "duration": 1, "synonyms": ["HbA1c", "гликированный гемоглобин", "гликозилированный гемоглобин"]},
    {"name": "Холестерин общий", "name_kz": "Жалпы холестерин", "name_en": "Total cholesterol", "category": "lab", "price": 1400, "synonyms": ["холестерин", "холестерин общий", "cholesterol", "холестерол"]},
    {"name": "Липидограмма (липидный профиль)", "name_kz": "Липидограмма", "name_en": "Lipid profile", "category": "lab", "price": 5200, "synonyms": ["липидограмма", "липидный профиль", "lipid profile"]},
    {"name": "Триглицериды", "name_kz": "Триглицеридтер", "name_en": "Triglycerides", "category": "lab", "price": 1500, "synonyms": ["триглицериды", "triglycerides", "ТГ"]},
    {"name": "ЛПВП (HDL-холестерин)", "name_kz": "ЖТЛП (HDL)", "name_en": "HDL cholesterol", "category": "lab", "price": 1500, "synonyms": ["ЛПВП", "HDL", "холестерин высокой плотности"]},
    {"name": "ЛПНП (LDL-холестерин)", "name_kz": "ТТЛП (LDL)", "name_en": "LDL cholesterol", "category": "lab", "price": 1500, "synonyms": ["ЛПНП", "LDL", "холестерин низкой плотности"]},
    {"name": "Билирубин общий", "name_kz": "Жалпы билирубин", "name_en": "Total bilirubin", "category": "lab", "price": 1300, "synonyms": ["билирубин общий", "общий билирубин", "total bilirubin"]},
    {"name": "Билирубин прямой", "name_kz": "Тікелей билирубин", "name_en": "Direct bilirubin", "category": "lab", "price": 1300, "synonyms": ["билирубин прямой", "прямой билирубин", "direct bilirubin"]},
    {"name": "АЛТ (аланинаминотрансфераза)", "name_kz": "АЛТ", "name_en": "ALT", "category": "lab", "price": 1300, "synonyms": ["АЛТ", "аланинаминотрансфераза", "ALT", "АлАТ"]},
    {"name": "АСТ (аспартатаминотрансфераза)", "name_kz": "АСТ", "name_en": "AST", "category": "lab", "price": 1300, "synonyms": ["АСТ", "аспартатаминотрансфераза", "AST", "АсАТ"]},
    {"name": "ГГТ (гамма-глутамилтрансфераза)", "name_kz": "ГГТ", "name_en": "GGT", "category": "lab", "price": 1500, "synonyms": ["ГГТ", "гамма-ГТ", "GGT", "гамма-глутамилтрансфераза"]},
    {"name": "Щелочная фосфатаза", "name_kz": "Сілтілік фосфатаза", "name_en": "Alkaline phosphatase", "category": "lab", "price": 1500, "synonyms": ["щелочная фосфатаза", "ЩФ", "ALP", "alkaline phosphatase"]},
    {"name": "Креатинин", "name_kz": "Креатинин", "name_en": "Creatinine", "category": "lab", "price": 1300, "synonyms": ["креатинин", "creatinine"]},
    {"name": "Мочевина", "name_kz": "Несепнәр (мочевина)", "name_en": "Urea", "category": "lab", "price": 1300, "synonyms": ["мочевина", "urea", "несепнәр"]},
    {"name": "Мочевая кислота", "name_kz": "Зәр қышқылы", "name_en": "Uric acid", "category": "lab", "price": 1500, "synonyms": ["мочевая кислота", "uric acid"]},
    {"name": "Общий белок", "name_kz": "Жалпы ақуыз", "name_en": "Total protein", "category": "lab", "price": 1300, "synonyms": ["общий белок", "total protein", "жалпы ақуыз"]},
    {"name": "Альбумин", "name_kz": "Альбумин", "name_en": "Albumin", "category": "lab", "price": 1400, "synonyms": ["альбумин", "albumin"]},
    {"name": "С-реактивный белок (СРБ)", "name_kz": "С-реактивті ақуыз (СРБ)", "name_en": "C-reactive protein (CRP)", "category": "lab", "price": 2800, "synonyms": ["СРБ", "С-реактивный белок", "CRP"]},
    {"name": "Амилаза", "name_kz": "Амилаза", "name_en": "Amylase", "category": "lab", "price": 1700, "synonyms": ["амилаза", "amylase", "альфа-амилаза"]},
    {"name": "Липаза", "name_kz": "Липаза", "name_en": "Lipase", "category": "lab", "price": 2200, "synonyms": ["липаза", "lipase"]},
    {"name": "Креатинкиназа (КФК)", "name_kz": "Креатинкиназа (КФК)", "name_en": "Creatine kinase (CK)", "category": "lab", "price": 2000, "synonyms": ["КФК", "креатинкиназа", "CK", "creatine kinase"]},
    {"name": "ЛДГ (лактатдегидрогеназа)", "name_kz": "ЛДГ", "name_en": "LDH", "category": "lab", "price": 1800, "synonyms": ["ЛДГ", "лактатдегидрогеназа", "LDH"]},
    {"name": "Электролиты (K, Na, Cl)", "name_kz": "Электролиттер (K, Na, Cl)", "name_en": "Electrolytes (K, Na, Cl)", "category": "lab", "price": 2500, "synonyms": ["электролиты", "калий натрий хлор", "electrolytes", "K Na Cl"]},
    {"name": "Кальций общий", "name_kz": "Жалпы кальций", "name_en": "Total calcium", "category": "lab", "price": 1300, "synonyms": ["кальций", "кальций общий", "calcium"]},
    {"name": "Кальций ионизированный", "name_kz": "Иондалған кальций", "name_en": "Ionized calcium", "category": "lab", "price": 1800, "synonyms": ["кальций ионизированный", "ionized calcium"]},
    {"name": "Магний", "name_kz": "Магний", "name_en": "Magnesium", "category": "lab", "price": 1500, "synonyms": ["магний", "magnesium", "Mg"]},
    {"name": "Фосфор неорганический", "name_kz": "Бейорганикалық фосфор", "name_en": "Inorganic phosphorus", "category": "lab", "price": 1400, "synonyms": ["фосфор", "phosphorus", "фосфор неорганический"]},
    {"name": "Железо сывороточное", "name_kz": "Сарысу темірі", "name_en": "Serum iron", "category": "lab", "price": 1900, "synonyms": ["железо", "железо сывороточное", "serum iron"]},
    {"name": "ОЖСС (общая железосвязывающая способность)", "name_kz": "ОЖСС", "name_en": "TIBC", "category": "lab", "price": 2200, "synonyms": ["ОЖСС", "TIBC", "железосвязывающая способность"]},
    {"name": "Ферритин", "name_kz": "Ферритин", "name_en": "Ferritin", "category": "lab", "price": 3900, "duration": 2, "synonyms": ["ферритин", "ferritin"]},
    {"name": "Трансферрин", "name_kz": "Трансферрин", "name_en": "Transferrin", "category": "lab", "price": 2600, "synonyms": ["трансферрин", "transferrin"]},
    {"name": "Гомоцистеин", "name_kz": "Гомоцистеин", "name_en": "Homocysteine", "category": "lab", "price": 6500, "synonyms": ["гомоцистеин", "homocysteine"]},
    {"name": "Прокальцитонин", "name_kz": "Прокальцитонин", "name_en": "Procalcitonin", "category": "lab", "price": 9000, "synonyms": ["прокальцитонин", "procalcitonin", "PCT"]},

    # ============================ LAB — hormones / endocrine ============================
    {"name": "ТТГ (тиреотропный гормон)", "name_kz": "ТТГ (тиреотропты гормон)", "name_en": "TSH", "category": "lab", "price": 3200, "synonyms": ["ТТГ", "тиреотропный гормон", "TSH", "тиреотропин"]},
    {"name": "Т4 свободный", "name_kz": "Бос Т4", "name_en": "Free T4", "category": "lab", "price": 3200, "synonyms": ["Т4 свободный", "свободный Т4", "free T4", "FT4"]},
    {"name": "Т3 свободный", "name_kz": "Бос Т3", "name_en": "Free T3", "category": "lab", "price": 3200, "synonyms": ["Т3 свободный", "свободный Т3", "free T3", "FT3"]},
    {"name": "Т4 общий", "name_kz": "Жалпы Т4", "name_en": "Total T4", "category": "lab", "price": 3000, "synonyms": ["Т4 общий", "total T4"]},
    {"name": "Т3 общий", "name_kz": "Жалпы Т3", "name_en": "Total T3", "category": "lab", "price": 3000, "synonyms": ["Т3 общий", "total T3"]},
    {"name": "Антитела к ТПО (АТ-ТПО)", "name_kz": "ТПО-ға антиденелер", "name_en": "Anti-TPO antibodies", "category": "lab", "price": 3800, "synonyms": ["АТ-ТПО", "антитела к ТПО", "anti-TPO"]},
    {"name": "Антитела к ТГ (АТ-ТГ)", "name_kz": "ТГ-ге антиденелер", "name_en": "Anti-Tg antibodies", "category": "lab", "price": 3800, "synonyms": ["АТ-ТГ", "антитела к тиреоглобулину", "anti-TG"]},
    {"name": "Тиреоглобулин", "name_kz": "Тиреоглобулин", "name_en": "Thyroglobulin", "category": "lab", "price": 4000, "synonyms": ["тиреоглобулин", "thyroglobulin", "ТГ"]},
    {"name": "Пролактин", "name_kz": "Пролактин", "name_en": "Prolactin", "category": "lab", "price": 3400, "synonyms": ["пролактин", "prolactin"]},
    {"name": "Тестостерон общий", "name_kz": "Жалпы тестостерон", "name_en": "Total testosterone", "category": "lab", "price": 3600, "duration": 2, "synonyms": ["тестостерон", "тестостерон общий", "total testosterone"]},
    {"name": "Тестостерон свободный", "name_kz": "Бос тестостерон", "name_en": "Free testosterone", "category": "lab", "price": 4500, "synonyms": ["тестостерон свободный", "free testosterone"]},
    {"name": "ФСГ (фолликулостимулирующий гормон)", "name_kz": "ФСГ", "name_en": "FSH", "category": "lab", "price": 3200, "synonyms": ["ФСГ", "FSH", "фолликулостимулирующий гормон"]},
    {"name": "ЛГ (лютеинизирующий гормон)", "name_kz": "ЛГ", "name_en": "LH", "category": "lab", "price": 3200, "synonyms": ["ЛГ", "LH", "лютеинизирующий гормон"]},
    {"name": "Эстрадиол", "name_kz": "Эстрадиол", "name_en": "Estradiol", "category": "lab", "price": 3500, "synonyms": ["эстрадиол", "estradiol", "E2"]},
    {"name": "Прогестерон", "name_kz": "Прогестерон", "name_en": "Progesterone", "category": "lab", "price": 3500, "synonyms": ["прогестерон", "progesterone"]},
    {"name": "ДГЭА-сульфат", "name_kz": "ДГЭА-сульфат", "name_en": "DHEA-sulfate", "category": "lab", "price": 3800, "synonyms": ["ДГЭА", "DHEA-S", "дегидроэпиандростерон"]},
    {"name": "Кортизол", "name_kz": "Кортизол", "name_en": "Cortisol", "category": "lab", "price": 3800, "synonyms": ["кортизол", "cortisol"]},
    {"name": "АКТГ", "name_kz": "АКТГ", "name_en": "ACTH", "category": "lab", "price": 4500, "synonyms": ["АКТГ", "ACTH", "адренокортикотропный гормон"]},
    {"name": "Инсулин", "name_kz": "Инсулин", "name_en": "Insulin", "category": "lab", "price": 4200, "synonyms": ["инсулин", "insulin"]},
    {"name": "С-пептид", "name_kz": "С-пептид", "name_en": "C-peptide", "category": "lab", "price": 4000, "synonyms": ["с-пептид", "c-peptide"]},
    {"name": "Паратгормон (ПТГ)", "name_kz": "Паратгормон", "name_en": "Parathyroid hormone (PTH)", "category": "lab", "price": 4800, "synonyms": ["паратгормон", "ПТГ", "PTH"]},
    {"name": "Соматотропный гормон (СТГ)", "name_kz": "Соматотропты гормон", "name_en": "Growth hormone (GH)", "category": "lab", "price": 4500, "synonyms": ["СТГ", "соматотропный гормон", "growth hormone"]},
    {"name": "Альдостерон", "name_kz": "Альдостерон", "name_en": "Aldosterone", "category": "lab", "price": 5500, "synonyms": ["альдостерон", "aldosterone"]},
    {"name": "17-ОН-прогестерон", "name_kz": "17-ОН-прогестерон", "name_en": "17-OH-progesterone", "category": "lab", "price": 4000, "synonyms": ["17-ОН-прогестерон", "17-OHP"]},
    {"name": "Антимюллеров гормон (АМГ)", "name_kz": "Антимюллер гормоны (АМГ)", "name_en": "Anti-Mullerian hormone (AMH)", "category": "lab", "price": 9000, "duration": 3, "synonyms": ["АМГ", "антимюллеров гормон", "AMH"]},
    {"name": "Бета-ХГЧ", "name_kz": "Бета-ХГЧ", "name_en": "Beta-hCG", "category": "lab", "price": 3000, "synonyms": ["ХГЧ", "бета-ХГЧ", "hCG", "хорионический гонадотропин"]},
    {"name": "Витамин D (25-OH)", "name_kz": "D дәрумені (25-OH)", "name_en": "Vitamin D (25-OH)", "category": "lab", "price": 9500, "duration": 3, "synonyms": ["витамин D", "25-OH витамин D", "vitamin D", "витамин Д", "25(OH)D"]},
    {"name": "Витамин B12", "name_kz": "B12 дәрумені", "name_en": "Vitamin B12", "category": "lab", "price": 4600, "synonyms": ["витамин B12", "цианокобаламин", "vitamin B12", "витамин В12"]},
    {"name": "Фолиевая кислота", "name_kz": "Фолий қышқылы", "name_en": "Folic acid", "category": "lab", "price": 4200, "synonyms": ["фолиевая кислота", "folic acid", "витамин B9"]},

    # ============================ LAB — tumor markers ============================
    {"name": "ПСА общий (PSA)", "name_kz": "Жалпы ПСА", "name_en": "Total PSA", "category": "lab", "price": 4200, "duration": 2, "synonyms": ["ПСА", "PSA", "простатспецифический антиген", "ПСА общий"]},
    {"name": "ПСА свободный", "name_kz": "Бос ПСА", "name_en": "Free PSA", "category": "lab", "price": 4200, "synonyms": ["ПСА свободный", "free PSA"]},
    {"name": "РЭА (раково-эмбриональный антиген)", "name_kz": "РЭА", "name_en": "CEA", "category": "lab", "price": 4000, "synonyms": ["РЭА", "CEA", "раково-эмбриональный антиген"]},
    {"name": "СА 125", "name_kz": "СА 125", "name_en": "CA 125", "category": "lab", "price": 4500, "synonyms": ["СА 125", "CA 125", "онкомаркер яичников"]},
    {"name": "СА 15-3", "name_kz": "СА 15-3", "name_en": "CA 15-3", "category": "lab", "price": 4500, "synonyms": ["СА 15-3", "CA 15-3", "онкомаркер молочной железы"]},
    {"name": "СА 19-9", "name_kz": "СА 19-9", "name_en": "CA 19-9", "category": "lab", "price": 4500, "synonyms": ["СА 19-9", "CA 19-9"]},
    {"name": "СА 72-4", "name_kz": "СА 72-4", "name_en": "CA 72-4", "category": "lab", "price": 5000, "synonyms": ["СА 72-4", "CA 72-4"]},
    {"name": "АФП (альфа-фетопротеин)", "name_kz": "АФП", "name_en": "AFP", "category": "lab", "price": 3800, "synonyms": ["АФП", "AFP", "альфа-фетопротеин"]},
    {"name": "CYFRA 21-1", "name_kz": "CYFRA 21-1", "name_en": "CYFRA 21-1", "category": "lab", "price": 6000, "synonyms": ["CYFRA 21-1", "цифра 21-1"]},
    {"name": "HE4", "name_kz": "HE4", "name_en": "HE4", "category": "lab", "price": 7000, "synonyms": ["HE4", "не4"]},
    {"name": "Бета-2-микроглобулин", "name_kz": "Бета-2-микроглобулин", "name_en": "Beta-2-microglobulin", "category": "lab", "price": 4500, "synonyms": ["бета-2-микроглобулин", "B2M"]},
    {"name": "SCC (антиген плоскоклеточной карциномы)", "name_kz": "SCC", "name_en": "SCC antigen", "category": "lab", "price": 7500, "synonyms": ["SCC", "антиген плоскоклеточной карциномы"]},

    # ============================ LAB — infections / serology ============================
    {"name": "Антитела к ВИЧ (HIV)", "name_kz": "АИТВ-ға антиденелер", "name_en": "HIV antibodies", "category": "lab", "price": 3500, "synonyms": ["ВИЧ", "HIV", "антитела к ВИЧ", "анализ на ВИЧ", "АИТВ"]},
    {"name": "Гепатит B (HBsAg)", "name_kz": "В гепатиті (HBsAg)", "name_en": "Hepatitis B (HBsAg)", "category": "lab", "price": 2900, "synonyms": ["HBsAg", "гепатит B", "гепатит В", "австралийский антиген"]},
    {"name": "Гепатит C (anti-HCV)", "name_kz": "С гепатиті (anti-HCV)", "name_en": "Hepatitis C (anti-HCV)", "category": "lab", "price": 3300, "synonyms": ["anti-HCV", "гепатит C", "гепатит С", "антитела к гепатиту С"]},
    {"name": "Anti-HBs (антитела к HBsAg)", "name_kz": "Anti-HBs", "name_en": "Anti-HBs", "category": "lab", "price": 3000, "synonyms": ["anti-HBs", "антитела к HBsAg", "напряжённость иммунитета гепатит B"]},
    {"name": "Сифилис (РМП/RPR)", "name_kz": "Мерез (RPR)", "name_en": "Syphilis (RPR)", "category": "lab", "price": 2200, "synonyms": ["сифилис", "RPR", "РМП", "RW", "реакция Вассермана"]},
    {"name": "Сифилис (ИФА, суммарные антитела)", "name_kz": "Мерез (ИФА)", "name_en": "Syphilis (ELISA)", "category": "lab", "price": 2800, "synonyms": ["сифилис ИФА", "суммарные антитела к трепонеме", "anti-Treponema"]},
    {"name": "Антитела к Helicobacter pylori", "name_kz": "Helicobacter pylori-ге антиденелер", "name_en": "H. pylori antibodies", "category": "lab", "price": 3500, "synonyms": ["хеликобактер", "Helicobacter pylori", "антитела к хеликобактер"]},
    {"name": "Дыхательный тест на Helicobacter pylori", "name_kz": "Helicobacter pylori тыныс сынағы", "name_en": "H. pylori breath test", "category": "lab", "price": 6000, "synonyms": ["дыхательный тест хеликобактер", "уреазный дыхательный тест", "13C breath test"]},
    {"name": "ИППП (комплекс 12 инфекций), ПЦР", "name_kz": "ЖЖБИ (12 инфекция), ПТР", "name_en": "STI panel (12), PCR", "category": "lab", "price": 12000, "synonyms": ["ИППП", "12 инфекций", "фемофлор", "андрофлор", "ПЦР 12"]},
    {"name": "Chlamydia trachomatis, ПЦР", "name_kz": "Хламидиоз, ПТР", "name_en": "Chlamydia trachomatis, PCR", "category": "lab", "price": 2500, "synonyms": ["хламидии", "хламидиоз", "Chlamydia trachomatis"]},
    {"name": "Ureaplasma, ПЦР", "name_kz": "Уреаплазма, ПТР", "name_en": "Ureaplasma, PCR", "category": "lab", "price": 2500, "synonyms": ["уреаплазма", "Ureaplasma", "уреаплазмоз"]},
    {"name": "Mycoplasma, ПЦР", "name_kz": "Микоплазма, ПТР", "name_en": "Mycoplasma, PCR", "category": "lab", "price": 2500, "synonyms": ["микоплазма", "Mycoplasma", "микоплазмоз"]},
    {"name": "ВПЧ (HPV) высокого риска, ПЦР", "name_kz": "АПВ (HPV) жоғары қауіп, ПТР", "name_en": "HPV high-risk, PCR", "category": "lab", "price": 5000, "synonyms": ["ВПЧ", "HPV", "вирус папилломы человека"]},
    {"name": "Вирус простого герпеса 1/2 (IgG)", "name_kz": "Қарапайым герпес вирусы 1/2 (IgG)", "name_en": "HSV 1/2 (IgG)", "category": "lab", "price": 3000, "synonyms": ["герпес", "ВПГ", "HSV", "вирус простого герпеса"]},
    {"name": "Цитомегаловирус (ЦМВ), IgG", "name_kz": "Цитомегаловирус (ЦМВ), IgG", "name_en": "CMV (IgG)", "category": "lab", "price": 3000, "synonyms": ["ЦМВ", "цитомегаловирус", "CMV"]},
    {"name": "Токсоплазма (Toxoplasma), IgG", "name_kz": "Токсоплазма, IgG", "name_en": "Toxoplasma (IgG)", "category": "lab", "price": 3000, "synonyms": ["токсоплазма", "токсоплазмоз", "Toxoplasma"]},
    {"name": "Краснуха (Rubella), IgG", "name_kz": "Қызамық (Rubella), IgG", "name_en": "Rubella (IgG)", "category": "lab", "price": 3000, "synonyms": ["краснуха", "Rubella"]},
    {"name": "Вирус Эпштейна-Барр (ВЭБ), IgG", "name_kz": "Эпштейн-Барр вирусы, IgG", "name_en": "Epstein-Barr virus (IgG)", "category": "lab", "price": 3500, "synonyms": ["ВЭБ", "Эпштейна-Барр", "EBV"]},
    {"name": "ПЦР на COVID-19", "name_kz": "COVID-19 ПТР", "name_en": "COVID-19 PCR", "category": "lab", "price": 9000, "duration": 1, "synonyms": ["ПЦР COVID", "ПЦР на коронавирус", "COVID-19 PCR", "ковид пцр", "SARS-CoV-2"]},
    {"name": "Антитела IgG к SARS-CoV-2", "name_kz": "SARS-CoV-2 IgG антиденелері", "name_en": "SARS-CoV-2 IgG antibodies", "category": "lab", "price": 5000, "synonyms": ["антитела к ковид", "IgG ковид", "SARS-CoV-2 IgG"]},
    {"name": "Корь, антитела IgG", "name_kz": "Қызылша, IgG", "name_en": "Measles (IgG)", "category": "lab", "price": 3500, "synonyms": ["корь", "measles", "антитела к кори"]},
    {"name": "Лямблии, антитела", "name_kz": "Лямблиялар, антиденелер", "name_en": "Giardia antibodies", "category": "lab", "price": 3000, "synonyms": ["лямблии", "лямблиоз", "Giardia"]},
    {"name": "Описторхоз, антитела", "name_kz": "Описторхоз, антиденелер", "name_en": "Opisthorchis antibodies", "category": "lab", "price": 3200, "synonyms": ["описторхоз", "Opisthorchis"]},
    {"name": "Антитела к аскаридам", "name_kz": "Аскаридаларға антиденелер", "name_en": "Ascaris antibodies", "category": "lab", "price": 3200, "synonyms": ["аскариды", "аскаридоз", "Ascaris"]},

    # ============================ LAB — autoimmune / allergy ============================
    {"name": "Ревматоидный фактор (РФ)", "name_kz": "Ревматоидты фактор", "name_en": "Rheumatoid factor (RF)", "category": "lab", "price": 2500, "synonyms": ["ревматоидный фактор", "РФ", "RF"]},
    {"name": "Антистрептолизин-О (АСЛО)", "name_kz": "Антистрептолизин-О", "name_en": "ASO", "category": "lab", "price": 2500, "synonyms": ["АСЛО", "антистрептолизин", "ASO"]},
    {"name": "Антинуклеарные антитела (ANA)", "name_kz": "Антинуклеарлы антиденелер (ANA)", "name_en": "Antinuclear antibodies (ANA)", "category": "lab", "price": 5000, "synonyms": ["ANA", "антинуклеарный фактор", "антинуклеарные антитела"]},
    {"name": "Антитела к ДНК (anti-dsDNA)", "name_kz": "ДНҚ-ға антиденелер", "name_en": "Anti-dsDNA", "category": "lab", "price": 5500, "synonyms": ["anti-dsDNA", "антитела к ДНК", "антитела к двуспиральной ДНК"]},
    {"name": "АЦЦП (anti-CCP)", "name_kz": "АЦЦП", "name_en": "Anti-CCP", "category": "lab", "price": 6000, "synonyms": ["АЦЦП", "anti-CCP", "антитела к циклическому цитруллинированному пептиду"]},
    {"name": "Иммуноглобулин E общий (IgE)", "name_kz": "Жалпы IgE", "name_en": "Total IgE", "category": "lab", "price": 3000, "synonyms": ["IgE", "иммуноглобулин E", "общий IgE"]},
    {"name": "Панель пищевых аллергенов", "name_kz": "Тағамдық аллергендер панелі", "name_en": "Food allergen panel", "category": "lab", "price": 12000, "synonyms": ["пищевая панель", "пищевые аллергены", "food panel"]},
    {"name": "Панель ингаляционных аллергенов", "name_kz": "Ингаляциялық аллергендер панелі", "name_en": "Inhalant allergen panel", "category": "lab", "price": 12000, "synonyms": ["ингаляционная панель", "респираторные аллергены"]},
    {"name": "Аллерген — домашняя пыль", "name_kz": "Аллерген — үй шаңы", "name_en": "Allergen — house dust", "category": "lab", "price": 4000, "synonyms": ["аллерген домашняя пыль", "клещ домашней пыли"]},
    {"name": "Аллерген — кошка", "name_kz": "Аллерген — мысық", "name_en": "Allergen — cat", "category": "lab", "price": 4000, "synonyms": ["аллерген кошка", "эпителий кошки"]},
    {"name": "Аллерген — берёза", "name_kz": "Аллерген — қайың", "name_en": "Allergen — birch", "category": "lab", "price": 4000, "synonyms": ["аллерген берёза", "пыльца березы"]},
    {"name": "Аллерген — амброзия", "name_kz": "Аллерген — амброзия", "name_en": "Allergen — ragweed", "category": "lab", "price": 4000, "synonyms": ["аллерген амброзия", "пыльца амброзии"]},

    # ============================ LAB — coagulation ============================
    {"name": "Коагулограмма", "name_kz": "Коагулограмма", "name_en": "Coagulation panel", "category": "lab", "price": 5500, "duration": 2, "synonyms": ["коагулограмма", "гемостаз", "свертываемость крови"]},
    {"name": "МНО (протромбин по Квику)", "name_kz": "ХҚА (протромбин)", "name_en": "INR (prothrombin)", "category": "lab", "price": 1800, "synonyms": ["МНО", "INR", "протромбин", "ПТИ", "протромбин по Квику"]},
    {"name": "АЧТВ", "name_kz": "АЧТВ", "name_en": "aPTT", "category": "lab", "price": 1700, "synonyms": ["АЧТВ", "aPTT", "активированное частичное тромбопластиновое время"]},
    {"name": "Фибриноген", "name_kz": "Фибриноген", "name_en": "Fibrinogen", "category": "lab", "price": 1800, "synonyms": ["фибриноген", "fibrinogen"]},
    {"name": "D-димер", "name_kz": "D-димер", "name_en": "D-dimer", "category": "lab", "price": 4500, "synonyms": ["d-димер", "D-dimer", "д-димер"]},
    {"name": "Антитромбин III", "name_kz": "Антитромбин III", "name_en": "Antithrombin III", "category": "lab", "price": 3000, "synonyms": ["антитромбин", "antithrombin III", "AT III"]},

    # ============================ LAB — urine / stool ============================
    {"name": "Анализ мочи по Нечипоренко", "name_kz": "Зәр анализі (Нечипоренко)", "name_en": "Urine (Nechiporenko)", "category": "lab", "price": 1600, "synonyms": ["Нечипоренко", "моча по Нечипоренко"]},
    {"name": "Проба Зимницкого", "name_kz": "Зимницкий сынағы", "name_en": "Zimnitsky test", "category": "lab", "price": 2000, "synonyms": ["Зимницкого", "проба Зимницкого"]},
    {"name": "Суточная протеинурия (белок в моче)", "name_kz": "Тәуліктік протеинурия", "name_en": "24h urine protein", "category": "lab", "price": 1800, "synonyms": ["суточная протеинурия", "белок в моче", "суточный белок"]},
    {"name": "Микроальбумин в моче", "name_kz": "Зәрдегі микроальбумин", "name_en": "Urine microalbumin", "category": "lab", "price": 2200, "synonyms": ["микроальбумин", "микроальбуминурия", "microalbumin"]},
    {"name": "Копрограмма", "name_kz": "Копрограмма", "name_en": "Stool analysis", "category": "lab", "price": 2400, "synonyms": ["копрограмма", "анализ кала", "кал общий"]},
    {"name": "Кал на скрытую кровь", "name_kz": "Нәжістегі жасырын қан", "name_en": "Fecal occult blood", "category": "lab", "price": 2000, "synonyms": ["скрытая кровь", "кал на скрытую кровь", "occult blood"]},
    {"name": "Кал на яйца гельминтов", "name_kz": "Гельминт жұмыртқалары", "name_en": "Stool ova & parasites", "category": "lab", "price": 1800, "synonyms": ["яйца глист", "яйца гельминтов", "гельминты кал"]},
    {"name": "Соскоб на энтеробиоз", "name_kz": "Энтеробиозға қырынды", "name_en": "Enterobiasis scrape", "category": "lab", "price": 1500, "synonyms": ["энтеробиоз", "соскоб на острицы", "соскоб энтеробиоз"]},
    {"name": "Кал на дисбактериоз", "name_kz": "Дисбактериозға нәжіс", "name_en": "Stool dysbiosis", "category": "lab", "price": 5500, "synonyms": ["дисбактериоз", "кал на дисбактериоз"]},
    {"name": "Кальпротектин в кале", "name_kz": "Нәжістегі кальпротектин", "name_en": "Fecal calprotectin", "category": "lab", "price": 7000, "synonyms": ["кальпротектин", "calprotectin"]},

    # ============================ LAB — microbiology / cytology ============================
    {"name": "Посев мочи на флору с чувствительностью", "name_kz": "Зәрді флораға егу", "name_en": "Urine culture w/ sensitivity", "category": "lab", "price": 4500, "duration": 5, "synonyms": ["посев мочи", "бакпосев мочи", "urine culture"]},
    {"name": "Посев из зева на флору", "name_kz": "Тамақтан флораға егу", "name_en": "Throat swab culture", "category": "lab", "price": 4000, "duration": 5, "synonyms": ["посев из зева", "мазок из зева", "бакпосев зев"]},
    {"name": "Посев кала на патогенную флору", "name_kz": "Нәжісті патогенді флораға егу", "name_en": "Stool pathogen culture", "category": "lab", "price": 4500, "duration": 5, "synonyms": ["посев кала", "бакпосев кала", "кишечная группа"]},
    {"name": "Мазок на флору (гинекологический)", "name_kz": "Флораға жағынды (гинекологиялық)", "name_en": "Vaginal flora smear", "category": "lab", "price": 2000, "synonyms": ["мазок на флору", "гинекологический мазок", "мазок на степень чистоты"]},
    {"name": "Спермограмма", "name_kz": "Спермограмма", "name_en": "Semen analysis", "category": "lab", "price": 6000, "synonyms": ["спермограмма", "semen analysis", "анализ спермы"]},
    {"name": "Цитология шейки матки (ПАП-тест)", "name_kz": "Жатыр мойны цитологиясы (ПАП)", "name_en": "Pap smear", "category": "lab", "price": 4000, "synonyms": ["ПАП-тест", "цитология шейки матки", "мазок на онкоцитологию", "pap test"]},
    {"name": "Группа крови и резус-фактор", "name_kz": "Қан тобы және резус-фактор", "name_en": "Blood type & Rh factor", "category": "lab", "price": 2600, "synonyms": ["группа крови", "резус-фактор", "blood type"]},
    {"name": "Гистологическое исследование", "name_kz": "Гистологиялық зерттеу", "name_en": "Histology", "category": "lab", "price": 8000, "duration": 7, "synonyms": ["гистология", "гистологическое исследование", "биопсия гистология"]},

    # ============================ DOCTOR consultations ============================
    {"name": "Приём терапевта", "name_kz": "Терапевт қабылдауы", "name_en": "Therapist consultation", "category": "doctor", "price": 7000, "synonyms": ["терапевт", "приём терапевта", "консультация терапевта"]},
    {"name": "Приём педиатра", "name_kz": "Педиатр қабылдауы", "name_en": "Pediatrician consultation", "category": "doctor", "price": 7500, "synonyms": ["педиатр", "приём педиатра", "детский врач"]},
    {"name": "Приём кардиолога", "name_kz": "Кардиолог қабылдауы", "name_en": "Cardiologist consultation", "category": "doctor", "price": 9000, "synonyms": ["кардиолог", "приём кардиолога"]},
    {"name": "Приём невролога", "name_kz": "Невролог қабылдауы", "name_en": "Neurologist consultation", "category": "doctor", "price": 9000, "synonyms": ["невролог", "приём невролога", "неврапатолог"]},
    {"name": "Приём гинеколога", "name_kz": "Гинеколог қабылдауы", "name_en": "Gynecologist consultation", "category": "doctor", "price": 8500, "synonyms": ["гинеколог", "приём гинеколога"]},
    {"name": "Приём эндокринолога", "name_kz": "Эндокринолог қабылдауы", "name_en": "Endocrinologist consultation", "category": "doctor", "price": 9500, "synonyms": ["эндокринолог", "приём эндокринолога"]},
    {"name": "Приём дерматолога", "name_kz": "Дерматолог қабылдауы", "name_en": "Dermatologist consultation", "category": "doctor", "price": 8000, "synonyms": ["дерматолог", "приём дерматолога", "дерматовенеролог"]},
    {"name": "Приём офтальмолога", "name_kz": "Офтальмолог қабылдауы", "name_en": "Ophthalmologist consultation", "category": "doctor", "price": 8000, "synonyms": ["офтальмолог", "окулист", "приём офтальмолога"]},
    {"name": "Приём отоларинголога (ЛОР)", "name_kz": "ЛОР дәрігері қабылдауы", "name_en": "ENT consultation", "category": "doctor", "price": 8000, "synonyms": ["ЛОР", "отоларинголог", "приём ЛОР"]},
    {"name": "Приём уролога", "name_kz": "Уролог қабылдауы", "name_en": "Urologist consultation", "category": "doctor", "price": 8500, "synonyms": ["уролог", "приём уролога"]},
    {"name": "Приём хирурга", "name_kz": "Хирург қабылдауы", "name_en": "Surgeon consultation", "category": "doctor", "price": 8000, "synonyms": ["хирург", "приём хирурга"]},
    {"name": "Приём гастроэнтеролога", "name_kz": "Гастроэнтеролог қабылдауы", "name_en": "Gastroenterologist consultation", "category": "doctor", "price": 9000, "synonyms": ["гастроэнтеролог", "приём гастроэнтеролога"]},
    {"name": "Приём пульмонолога", "name_kz": "Пульмонолог қабылдауы", "name_en": "Pulmonologist consultation", "category": "doctor", "price": 9000, "synonyms": ["пульмонолог", "приём пульмонолога"]},
    {"name": "Приём нефролога", "name_kz": "Нефролог қабылдауы", "name_en": "Nephrologist consultation", "category": "doctor", "price": 9000, "synonyms": ["нефролог", "приём нефролога"]},
    {"name": "Приём ревматолога", "name_kz": "Ревматолог қабылдауы", "name_en": "Rheumatologist consultation", "category": "doctor", "price": 9500, "synonyms": ["ревматолог", "приём ревматолога"]},
    {"name": "Приём аллерголога", "name_kz": "Аллерголог қабылдауы", "name_en": "Allergist consultation", "category": "doctor", "price": 9000, "synonyms": ["аллерголог", "приём аллерголога", "иммунолог"]},
    {"name": "Приём онколога", "name_kz": "Онколог қабылдауы", "name_en": "Oncologist consultation", "category": "doctor", "price": 10000, "synonyms": ["онколог", "приём онколога"]},
    {"name": "Приём травматолога-ортопеда", "name_kz": "Травматолог-ортопед қабылдауы", "name_en": "Trauma/orthopedic consultation", "category": "doctor", "price": 8500, "synonyms": ["травматолог", "ортопед", "приём травматолога"]},
    {"name": "Приём психотерапевта", "name_kz": "Психотерапевт қабылдауы", "name_en": "Psychotherapist consultation", "category": "doctor", "price": 11000, "synonyms": ["психотерапевт", "приём психотерапевта"]},
    {"name": "Приём психиатра", "name_kz": "Психиатр қабылдауы", "name_en": "Psychiatrist consultation", "category": "doctor", "price": 11000, "synonyms": ["психиатр", "приём психиатра"]},
    {"name": "Приём инфекциониста", "name_kz": "Инфекционист қабылдауы", "name_en": "Infectious disease consultation", "category": "doctor", "price": 8500, "synonyms": ["инфекционист", "приём инфекциониста"]},
    {"name": "Приём флеболога", "name_kz": "Флеболог қабылдауы", "name_en": "Phlebologist consultation", "category": "doctor", "price": 9000, "synonyms": ["флеболог", "приём флеболога"]},
    {"name": "Приём проктолога", "name_kz": "Проктолог қабылдауы", "name_en": "Proctologist consultation", "category": "doctor", "price": 9000, "synonyms": ["проктолог", "приём проктолога", "колопроктолог"]},
    {"name": "Приём маммолога", "name_kz": "Маммолог қабылдауы", "name_en": "Mammologist consultation", "category": "doctor", "price": 9000, "synonyms": ["маммолог", "приём маммолога"]},
    {"name": "Приём гематолога", "name_kz": "Гематолог қабылдауы", "name_en": "Hematologist consultation", "category": "doctor", "price": 9500, "synonyms": ["гематолог", "приём гематолога"]},
    {"name": "Приём диетолога", "name_kz": "Диетолог қабылдауы", "name_en": "Dietitian consultation", "category": "doctor", "price": 8000, "synonyms": ["диетолог", "приём диетолога", "нутрициолог"]},
    {"name": "Приём логопеда", "name_kz": "Логопед қабылдауы", "name_en": "Speech therapist consultation", "category": "doctor", "price": 6000, "synonyms": ["логопед", "приём логопеда"]},
    {"name": "Приём косметолога", "name_kz": "Косметолог қабылдауы", "name_en": "Cosmetologist consultation", "category": "doctor", "price": 8000, "synonyms": ["косметолог", "приём косметолога"]},
    {"name": "Приём нейрохирурга", "name_kz": "Нейрохирург қабылдауы", "name_en": "Neurosurgeon consultation", "category": "doctor", "price": 12000, "synonyms": ["нейрохирург", "приём нейрохирурга"]},
    {"name": "Приём сосудистого хирурга", "name_kz": "Тамыр хирургы қабылдауы", "name_en": "Vascular surgeon consultation", "category": "doctor", "price": 10000, "synonyms": ["сосудистый хирург", "ангиохирург", "приём сосудистого хирурга"]},
    {"name": "Приём генетика", "name_kz": "Генетик қабылдауы", "name_en": "Geneticist consultation", "category": "doctor", "price": 12000, "synonyms": ["генетик", "приём генетика", "медицинский генетик"]},

    # ============================ DIAGNOSTICS — ultrasound ============================
    {"name": "УЗИ органов брюшной полости", "name_kz": "Іш қуысы мүшелерінің УДЗ", "name_en": "Abdominal ultrasound", "category": "diagnostics", "price": 9000, "synonyms": ["УЗИ брюшной полости", "УЗИ ОБП", "узи живота"]},
    {"name": "УЗИ щитовидной железы", "name_kz": "Қалқанша безінің УДЗ", "name_en": "Thyroid ultrasound", "category": "diagnostics", "price": 6500, "synonyms": ["УЗИ щитовидной железы", "УЗИ щитовидки"]},
    {"name": "УЗИ органов малого таза", "name_kz": "Кіші жамбас мүшелерінің УДЗ", "name_en": "Pelvic ultrasound", "category": "diagnostics", "price": 8000, "synonyms": ["УЗИ малого таза", "УЗИ ОМТ"]},
    {"name": "УЗИ молочных желёз", "name_kz": "Сүт бездерінің УДЗ", "name_en": "Breast ultrasound", "category": "diagnostics", "price": 7000, "synonyms": ["УЗИ молочных желез", "УЗИ груди"]},
    {"name": "УЗИ почек и надпочечников", "name_kz": "Бүйрек УДЗ", "name_en": "Kidney ultrasound", "category": "diagnostics", "price": 7000, "synonyms": ["УЗИ почек", "УЗИ почек и надпочечников"]},
    {"name": "УЗИ предстательной железы", "name_kz": "Қуықасты безінің УДЗ", "name_en": "Prostate ultrasound", "category": "diagnostics", "price": 7500, "synonyms": ["УЗИ простаты", "ТРУЗИ", "УЗИ предстательной железы"]},
    {"name": "УЗИ мягких тканей", "name_kz": "Жұмсақ тіндердің УДЗ", "name_en": "Soft tissue ultrasound", "category": "diagnostics", "price": 6000, "synonyms": ["УЗИ мягких тканей", "УЗИ лимфоузлов"]},
    {"name": "УЗИ суставов", "name_kz": "Буындардың УДЗ", "name_en": "Joint ultrasound", "category": "diagnostics", "price": 7000, "synonyms": ["УЗИ суставов", "УЗИ коленного сустава"]},
    {"name": "УЗДГ сосудов шеи", "name_kz": "Мойын тамырларының УДДГ", "name_en": "Carotid duplex ultrasound", "category": "diagnostics", "price": 9000, "synonyms": ["УЗДГ сосудов шеи", "дуплекс брахиоцефальных артерий", "УЗДГ БЦА"]},
    {"name": "УЗДГ сосудов нижних конечностей", "name_kz": "Аяқ тамырларының УДДГ", "name_en": "Leg vein duplex ultrasound", "category": "diagnostics", "price": 9500, "synonyms": ["УЗДГ вен ног", "дуплекс нижних конечностей"]},
    {"name": "ЭхоКГ (УЗИ сердца)", "name_kz": "ЭхоКГ (жүрек УДЗ)", "name_en": "Echocardiography", "category": "diagnostics", "price": 12000, "synonyms": ["ЭхоКГ", "УЗИ сердца", "эхокардиография"]},
    {"name": "УЗИ при беременности (скрининг)", "name_kz": "Жүктілік кезіндегі УДЗ (скрининг)", "name_en": "Obstetric ultrasound", "category": "diagnostics", "price": 10000, "synonyms": ["УЗИ при беременности", "скрининг УЗИ", "УЗИ плода"]},

    # ============================ DIAGNOSTICS — functional ============================
    {"name": "ЭКГ", "name_kz": "ЭКГ", "name_en": "ECG", "category": "diagnostics", "price": 4000, "synonyms": ["ЭКГ", "электрокардиография", "ECG", "электрокардиограмма"]},
    {"name": "Холтер ЭКГ (суточный мониторинг)", "name_kz": "Холтер ЭКГ (тәуліктік)", "name_en": "Holter ECG monitoring", "category": "diagnostics", "price": 12000, "synonyms": ["холтер", "суточное мониторирование ЭКГ", "Holter"]},
    {"name": "СМАД (суточный мониторинг АД)", "name_kz": "СМАД (тәуліктік қан қысымы)", "name_en": "24h blood pressure monitoring", "category": "diagnostics", "price": 11000, "synonyms": ["СМАД", "суточный мониторинг давления", "ABPM"]},
    {"name": "ЭЭГ (электроэнцефалография)", "name_kz": "ЭЭГ", "name_en": "EEG", "category": "diagnostics", "price": 8000, "synonyms": ["ЭЭГ", "электроэнцефалография", "EEG"]},
    {"name": "Спирография (ФВД)", "name_kz": "Спирография (СТҚ)", "name_en": "Spirometry", "category": "diagnostics", "price": 5000, "synonyms": ["спирография", "ФВД", "функция внешнего дыхания", "spirometry"]},
    {"name": "Велоэргометрия (нагрузочный тест)", "name_kz": "Велоэргометрия", "name_en": "Stress test (ergometry)", "category": "diagnostics", "price": 12000, "synonyms": ["велоэргометрия", "нагрузочный тест", "тредмил-тест"]},

    # ============================ DIAGNOSTICS — radiology ============================
    {"name": "Рентген грудной клетки", "name_kz": "Кеуде қуысының рентгені", "name_en": "Chest X-ray", "category": "diagnostics", "price": 4500, "synonyms": ["рентген грудной клетки", "рентген легких", "chest X-ray"]},
    {"name": "Флюорография", "name_kz": "Флюорография", "name_en": "Fluorography", "category": "diagnostics", "price": 2500, "synonyms": ["флюорография", "ФЛГ", "fluorography"]},
    {"name": "Рентген позвоночника", "name_kz": "Омыртқаның рентгені", "name_en": "Spine X-ray", "category": "diagnostics", "price": 5500, "synonyms": ["рентген позвоночника", "рентген отдела позвоночника"]},
    {"name": "Рентген суставов", "name_kz": "Буындардың рентгені", "name_en": "Joint X-ray", "category": "diagnostics", "price": 4500, "synonyms": ["рентген суставов", "рентген коленного сустава"]},
    {"name": "Рентген придаточных пазух носа", "name_kz": "Мұрын қуыстарының рентгені", "name_en": "Sinus X-ray", "category": "diagnostics", "price": 4000, "synonyms": ["рентген пазух носа", "рентген ППН", "рентген придаточных пазух"]},
    {"name": "Маммография", "name_kz": "Маммография", "name_en": "Mammography", "category": "diagnostics", "price": 7000, "synonyms": ["маммография", "mammography"]},
    {"name": "Денситометрия (плотность костей)", "name_kz": "Денситометрия", "name_en": "Bone densitometry", "category": "diagnostics", "price": 8000, "synonyms": ["денситометрия", "плотность костей", "DEXA"]},
    {"name": "Ортопантомограмма (панорамный снимок зубов)", "name_kz": "Ортопантомограмма", "name_en": "Panoramic dental X-ray", "category": "diagnostics", "price": 6000, "synonyms": ["ортопантомограмма", "ОПТГ", "панорамный снимок зубов"]},

    # ============================ DIAGNOSTICS — CT ============================
    {"name": "КТ органов грудной клетки", "name_kz": "Кеуде қуысының КТ", "name_en": "Chest CT", "category": "diagnostics", "price": 22000, "synonyms": ["КТ грудной клетки", "компьютерная томография грудной клетки", "chest CT"]},
    {"name": "КТ головного мозга", "name_kz": "Бас миының КТ", "name_en": "Brain CT", "category": "diagnostics", "price": 20000, "synonyms": ["КТ головного мозга", "КТ мозга", "brain CT"]},
    {"name": "КТ органов брюшной полости", "name_kz": "Іш қуысының КТ", "name_en": "Abdominal CT", "category": "diagnostics", "price": 24000, "synonyms": ["КТ брюшной полости", "КТ живота"]},
    {"name": "КТ придаточных пазух носа", "name_kz": "Мұрын қуыстарының КТ", "name_en": "Sinus CT", "category": "diagnostics", "price": 16000, "synonyms": ["КТ пазух носа", "КТ ППН"]},
    {"name": "МСКТ-ангиография", "name_kz": "МСКТ-ангиография", "name_en": "CT angiography", "category": "diagnostics", "price": 35000, "synonyms": ["МСКТ ангиография", "КТ-ангиография", "CT angiography"]},

    # ============================ DIAGNOSTICS — MRI ============================
    {"name": "МРТ головного мозга", "name_kz": "Бас миының МРТ", "name_en": "Brain MRI", "category": "diagnostics", "price": 28000, "synonyms": ["МРТ головного мозга", "МРТ мозга", "brain MRI"]},
    {"name": "МРТ позвоночника (один отдел)", "name_kz": "Омыртқаның МРТ (бір бөлім)", "name_en": "Spine MRI (one region)", "category": "diagnostics", "price": 26000, "synonyms": ["МРТ позвоночника", "МРТ отдела позвоночника", "spine MRI"]},
    {"name": "МРТ суставов", "name_kz": "Буындардың МРТ", "name_en": "Joint MRI", "category": "diagnostics", "price": 27000, "synonyms": ["МРТ сустава", "МРТ коленного сустава"]},
    {"name": "МРТ органов брюшной полости", "name_kz": "Іш қуысының МРТ", "name_en": "Abdominal MRI", "category": "diagnostics", "price": 30000, "synonyms": ["МРТ брюшной полости", "МРТ живота"]},
    {"name": "МРТ малого таза", "name_kz": "Кіші жамбастың МРТ", "name_en": "Pelvic MRI", "category": "diagnostics", "price": 30000, "synonyms": ["МРТ малого таза", "pelvic MRI"]},

    # ============================ DIAGNOSTICS — endoscopy ============================
    {"name": "Гастроскопия (ФГДС)", "name_kz": "Гастроскопия (ФГДС)", "name_en": "Gastroscopy (EGD)", "category": "diagnostics", "price": 16000, "synonyms": ["ФГДС", "гастроскопия", "ЭГДС", "фиброгастроскопия"]},
    {"name": "Колоноскопия", "name_kz": "Колоноскопия", "name_en": "Colonoscopy", "category": "diagnostics", "price": 25000, "synonyms": ["колоноскопия", "ФКС", "colonoscopy"]},
    {"name": "Ректороманоскопия", "name_kz": "Ректороманоскопия", "name_en": "Rectoscopy", "category": "diagnostics", "price": 9000, "synonyms": ["ректороманоскопия", "RRS"]},
    {"name": "Бронхоскопия", "name_kz": "Бронхоскопия", "name_en": "Bronchoscopy", "category": "diagnostics", "price": 18000, "synonyms": ["бронхоскопия", "ФБС", "bronchoscopy"]},

    # ============================ PROCEDURES ============================
    {"name": "Забор крови из вены", "name_kz": "Венадан қан алу", "name_en": "Venous blood draw", "category": "procedure", "price": 700, "synonyms": ["забор крови", "взятие крови из вены", "венапункция", "взятие крови"]},
    {"name": "Забор капиллярной крови", "name_kz": "Капиллярлы қан алу", "name_en": "Capillary blood draw", "category": "procedure", "price": 600, "synonyms": ["забор капиллярной крови", "кровь из пальца"]},
    {"name": "Внутримышечная инъекция", "name_kz": "Бұлшықет ішілік егу", "name_en": "Intramuscular injection", "category": "procedure", "price": 1200, "synonyms": ["внутримышечная инъекция", "укол внутримышечно", "в/м инъекция"]},
    {"name": "Внутривенная инъекция", "name_kz": "Көктамыр ішілік егу", "name_en": "Intravenous injection", "category": "procedure", "price": 1500, "synonyms": ["внутривенная инъекция", "в/в инъекция", "укол внутривенно"]},
    {"name": "Внутривенная капельница", "name_kz": "Тамшылатып егу", "name_en": "IV drip", "category": "procedure", "price": 4000, "synonyms": ["капельница", "внутривенное вливание", "инфузия", "IV drip"]},
    {"name": "Подкожная инъекция", "name_kz": "Тері астына егу", "name_en": "Subcutaneous injection", "category": "procedure", "price": 1000, "synonyms": ["подкожная инъекция", "п/к инъекция"]},
    {"name": "Перевязка раны", "name_kz": "Жараны таңу", "name_en": "Wound dressing", "category": "procedure", "price": 2000, "synonyms": ["перевязка", "перевязка раны"]},
    {"name": "Снятие швов", "name_kz": "Тігістерді алу", "name_en": "Suture removal", "category": "procedure", "price": 2500, "synonyms": ["снятие швов", "удаление швов"]},
    {"name": "Промывание уха (серная пробка)", "name_kz": "Құлақты жуу", "name_en": "Ear irrigation", "category": "procedure", "price": 4000, "synonyms": ["промывание уха", "удаление серной пробки"]},
    {"name": "Физиотерапия (1 сеанс)", "name_kz": "Физиотерапия (1 сеанс)", "name_en": "Physiotherapy (session)", "category": "procedure", "price": 3000, "synonyms": ["физиотерапия", "физиолечение", "электрофорез"]},
    {"name": "Массаж спины (1 сеанс)", "name_kz": "Арқа массажы (1 сеанс)", "name_en": "Back massage (session)", "category": "procedure", "price": 5000, "synonyms": ["массаж спины", "лечебный массаж", "массаж"]},
    {"name": "Ингаляция (небулайзер)", "name_kz": "Ингаляция (небулайзер)", "name_en": "Nebulizer inhalation", "category": "procedure", "price": 1500, "synonyms": ["ингаляция", "небулайзер"]},
    {"name": "Удаление папиллом/бородавок", "name_kz": "Папиллома/сүйелді алу", "name_en": "Wart/papilloma removal", "category": "procedure", "price": 5000, "synonyms": ["удаление папиллом", "удаление бородавок", "удаление новообразований"]},
    {"name": "Вакцинация (введение вакцины)", "name_kz": "Вакцинация", "name_en": "Vaccination", "category": "procedure", "price": 3000, "synonyms": ["вакцинация", "прививка", "введение вакцины"]},

    # ============================ DENTAL ============================
    {"name": "Консультация стоматолога", "name_kz": "Стоматолог кеңесі", "name_en": "Dental consultation", "category": "dental", "price": 5000, "synonyms": ["стоматолог", "консультация стоматолога", "осмотр стоматолога"]},
    {"name": "Лечение кариеса", "name_kz": "Тіс жегісін емдеу", "name_en": "Caries treatment", "category": "dental", "price": 18000, "synonyms": ["лечение кариеса", "кариес"]},
    {"name": "Удаление зуба", "name_kz": "Тісті жұлу", "name_en": "Tooth extraction", "category": "dental", "price": 12000, "synonyms": ["удаление зуба", "экстракция зуба"]},
    {"name": "Профессиональная чистка зубов", "name_kz": "Тістерді кәсіби тазалау", "name_en": "Professional teeth cleaning", "category": "dental", "price": 14000, "synonyms": ["чистка зубов", "профессиональная гигиена", "профгигиена"]},
    {"name": "Световая пломба", "name_kz": "Жарық пломбасы", "name_en": "Light-cured filling", "category": "dental", "price": 16000, "synonyms": ["пломба", "световая пломба", "фотополимерная пломба"]},
    {"name": "Лечение пульпита", "name_kz": "Пульпитті емдеу", "name_en": "Pulpitis treatment", "category": "dental", "price": 25000, "synonyms": ["лечение пульпита", "пульпит", "лечение каналов"]},
    {"name": "Рентген зуба (прицельный)", "name_kz": "Тістің рентгені", "name_en": "Dental X-ray", "category": "dental", "price": 3000, "synonyms": ["рентген зуба", "прицельный снимок зуба"]},
    {"name": "Удаление зубного камня (ультразвук)", "name_kz": "Тіс тасын алу (ультрадыбыс)", "name_en": "Ultrasonic scaling", "category": "dental", "price": 12000, "synonyms": ["удаление зубного камня", "ультразвуковая чистка"]},
    {"name": "Отбеливание зубов", "name_kz": "Тістерді ағарту", "name_en": "Teeth whitening", "category": "dental", "price": 45000, "synonyms": ["отбеливание зубов", "teeth whitening"]},
    {"name": "Установка коронки", "name_kz": "Коронка орнату", "name_en": "Dental crown", "category": "dental", "price": 60000, "synonyms": ["коронка", "установка коронки", "металлокерамическая коронка"]},
    {"name": "Имплантация зуба", "name_kz": "Тіс имплантациясы", "name_en": "Dental implant", "category": "dental", "price": 180000, "synonyms": ["имплантация зуба", "имплант", "дентальный имплант"]},
    {"name": "Лечение десен (гингивит)", "name_kz": "Қызыл иекті емдеу", "name_en": "Gum treatment (gingivitis)", "category": "dental", "price": 8000, "synonyms": ["лечение десен", "гингивит", "пародонтит"]},
]
# fmt: on

# The hand-written list above is the curated core. We extend it with a large,
# programmatically generated set (per body part / pathogen / allergen / visit
# type, ...) to reach 1000+ positions. Generated entries that would duplicate a
# core name are skipped so the core wording always wins.
from .generated_services import GENERATED_SERVICES  # noqa: E402

_CORE_NAMES = {s["name"] for s in SERVICE_DICTIONARY}
for _g in GENERATED_SERVICES:
    if _g["name"] not in _CORE_NAMES:
        SERVICE_DICTIONARY.append(_g)
        _CORE_NAMES.add(_g["name"])


# Convenience: list of canonical names per category.
def names_by_category(*categories: str) -> list[str]:
    cats = set(categories)
    return [s["name"] for s in SERVICE_DICTIONARY if s["category"] in cats]


ALL_NAMES = [s["name"] for s in SERVICE_DICTIONARY]
ENTRY_BY_NAME = {s["name"]: s for s in SERVICE_DICTIONARY}
