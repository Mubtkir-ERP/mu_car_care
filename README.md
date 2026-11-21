<!-- MUBTKIR-UNIFIED-README-START -->
## نظام مراكز العناية بالسيارات | Mubtkir Car Care & Protection

تطبيق متخصص لإدارة مراكز التلميع، العازل الحراري، أفلام الحماية PPF، فحص المركبات، وجدولة الصيانة.
* **الفئة المستهدفة:** مراكز العناية بالسيارات، ورش الحماية والتظليل، ومراكز الخدمة السريعة.

Specialized ERPNext solution for car detailing, tinting, PPF protection, vehicle inspection, and service scheduling.
* **Target Audience:** Car care centers, detailing/PPF studios, and automotive service workshops.

### تواصل معنا | Contact & Sales — [مبتكر للأنظمة السحابية | Mubtkir ERP](https://mubtkir.com)

* 🌐 **الموقع الرسمي | Website:** [Mubtkir ERP — حلول ERPNext السحابية](https://mubtkir.com)
* 📧 **البريد الإلكتروني | Email:** [sales@mubtkir.com](mailto:sales@mubtkir.com)
* 📱 **الجوال | Mobile:** [+966547706865](tel:+966547706865)
* 💬 **واتساب | WhatsApp:** [+966126810486](https://wa.me/966126810486)

<!-- MUBTKIR-UNIFIED-README-END -->

# مُبتكِر للعناية بالسيارات والحماية (Mubtkir Car Care & Protection)

**mu_car_care** هو تطبيق متكامل مبني لنظام **مُبتكِر ERP** (`Mubtkir ERP`) يخدم مراكز العناية بالسيارات، تركيب أفلام العازل الحراري، وحماية الطلاء (PPF)، والنانو سيراميك، والتلميع الساطع.

Official Website: [https://www.mubtkir.com](https://www.mubtkir.com)

---

## 🌟 الميزات الأساسية (Key Features)

1. **معلومات السيارة في مستندات المبيعات (Vehicle Details in Sales Documents):**
   - إضافة تفاصيل السيارة (النوع، الموديل، رقم اللوحة، اللون، رقم الهيكل، قراءة العداد) في:
     - عروض الأسعار (`Quotation`)
     - طلبات المبيعات (`Sales Order`)
     - فواتير المبيعات (`Sales Invoice`)

2. **جدولة ومتابعة الصيانة الدورية (Automated Maintenance Scheduling):**
   - تفعيل جدول الصيانة بنقرة واحدة تحت قسم المرتجع.
   - تحديد تاريخ البدء، والمدة، وطريقة التوزيع (شهري، ربع سنوي، نصف سنوي، سنوي).
   - توليد آلي لكافة مواعيد الزيارات في جدول الصيانة مع متابعة حالة كل زيارة وتاريخها وقراءة العداد.

3. **زر إجراء سريع لتسجيل حضور وزيارة الصيانة (Quick Action - Record Maintenance):**
   - زر سريع أعلى الفاتورة المعتمدة (`Submitted Sales Invoice`) يتيح لموظف المبيعات تسجيل الحضور الفعلي للعميل وتحديث حالة الزيارة إلى "تمت الصيانة" بنقرة واحدة ونافذة منبثقة سريعة.

4. **شاشة استلام وفحص السيارة (Vehicle Reception & Inspection):**
   - بطاقة استلام وفحص لحماية المركز وتوثيق الخدوش والملاحظات المسبقة، مستوى الوقود، قراءة العداد، ومتعلقات العميل.
   - تسلسل ترقيم رسمي معتمد: `REC-.YY.-.MM.-###`.

5. **قالب طباعة عصري من صفحتين (فاتورة ضريبية + جدول الصيانة):**
   - الصفحة 1: فاتورة مبيعات ضريبية متكاملة وفق متطلبات هيئة الزكاة والضريبة والجمارك (ZATCA Phase 2 QR)، مع ملخص مالي واضح وشروط عامة.
   - الصفحة 2: جدول الصيانة والمتابعة بعد التركيب، يشمل سجل الزيارات الدوري، وتفاصيل الضمان لكل خدمة، وتعليمات العناية والصيانة، وملاحظات إضافية.

6. **تفاصيل الضمان والشروط المتغيرة (Warranty Items & Dynamic Care Instructions):**
   - جدول فرعي (`Vehicle Warranty Item`) لتسجيل بنود وضمان كل خدمة (المدة، تاريخ البداية والنهاية، والشروط المختصرة).
   - ربط تعليمات العناية والصيانة في صفحة الصيانة بحقل الشروط في النظام لتتغير تلقائياً بحسب الخدمة المقدمة.

---

## 🚀 التثبيت (Installation)

```bash
bench get-app https://github.com/Mubtkir-ERP/mu_car_care.git
bench --site [site-name] install-app mu_car_care
bench --site [site-name] migrate
```

---

## 📄 الترخيص (License)
MIT License - Copyright (c) 2026 [Mubtkir](https://www.mubtkir.com)
