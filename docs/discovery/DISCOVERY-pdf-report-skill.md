# Project Discovery Report — Professional PDF Report Skill

> **Mục tiêu**: Đối chiếu các nguồn chuẩn mực về viết báo cáo, trình bày dữ liệu, typography và PDF accessibility để thiết kế một skill mới giúp agent **viết, dàn trang, xuất và kiểm định** báo cáo PDF chuyên nghiệp.
>
> **Ngày khảo sát**: 2026-12-01. Mỗi nguồn ghi rõ mức đã kiểm chứng; claim chưa đối chiếu được với văn bản gốc được đánh dấu ⚠️.

---

## 1. TL;DR

- **Hiện trạng**: `prompt_base` chưa có skill nào cho báo cáo PDF. [documentation-templates](../../skills/documentation-templates/SKILL.md) chỉ phục vụ README / API docs / code comments; [ux-ui-pro-max](../../skills/ux-ui-pro-max/SKILL.md) phục vụ UI web. → **Skill mới** (Phase 0 của `/build-skill`: NEW).
- **Nguồn**: 5 nguồn gốc (IEEE, Australian Style Manual, GOV.UK, Adobe, World Bank) vẫn đúng hướng; bổ sung nguồn chính thống cho phần kỹ thuật PDF (PDF/UA, Matterhorn Protocol, veraPDF, WCAG) và công cụ sinh PDF có tagging (Typst, WeasyPrint, Chromium).
- **Phát hiện quan trọng bản trước bỏ sót**:
  1. GOV.UK coi **HTML là định dạng nên chọn trước**; PDF không thể accessible hoàn toàn với mọi người dùng công nghệ hỗ trợ → skill phải hỏi "có cần PDF không?" và khuyến nghị kèm bản HTML khi phát hành công khai.
  2. **Engine quyết định accessibility**: Typst 0.14 (10/2025) tag PDF mặc định và có PDF/UA-1; WeasyPrint có `pdf/ua-1` nhưng *experimental*; Chromium/Playwright có `tagged` + `outline` nhưng không đảm bảo đạt PDF/UA; ReportLab bản open-source vẽ trực tiếp lên canvas, không phù hợp cho PDF accessible ⚠️ (cần kiểm lại trước khi ghi vào skill).
  3. **Kiểm định không cần Acrobat**: veraPDF (mã nguồn mở) kiểm các điều kiện máy kiểm được của PDF/UA-1/UA-2 theo Matterhorn Protocol; phần còn lại (alt text có nghĩa, thứ tự đọc) phải review thủ công. Agent có thể render trang ra PNG và **tự nhìn** để bắt lỗi tràn trang/vỡ bố cục.
- **Đề xuất**: skill gọn theo khuôn [golang-best-practices](../../skills/golang-best-practices/SKILL.md): SKILL.md ≤150 dòng + 4 reference + 1 template nguồn (không commit PDF nhị phân) + **không** đóng gói script sinh PDF có dependency nặng (R2/R3); QA bằng công cụ dòng lệnh có sẵn, khai báo là `Optional`.

---

## 2. Nguồn tham khảo

### 2.1. Nguồn gốc (đã kiểm chứng lại)

| # | Nguồn | Mức kiểm chứng | Đóng góp chính | Ghi chú sửa so với bản trước |
|---|---|---|---|---|
| 1 | [IEEE ProComm – Write Effective Reports](https://procomm.ieee.org/communication-resources-for-engineers/written-reports/write-effective-reports) | Trang tồn tại; nội dung chính khớp | Front matter / body / back matter; Executive Summary cho người ra quyết định hành động mà không cần đọc hết, **~10% độ dài**; front matter viết **sau cùng** | "150–250 từ" ⚠️ không thấy trong nguồn; ĐH Wisconsin nêu 5–10% |
| 2 | [Australian Government Style Manual – Reports](https://www.stylemanual.gov.au/content-types/reports) | Trang tồn tại; xác nhận trang đầu (preliminary pages) đánh số La Mã thường `i, ii, iii` | Cấu trúc báo cáo, landing page + preliminary content, quy tắc bảng/hình | ⚠️ Chưa xác minh: tiêu đề "Contents", body bắt đầu lại từ 1, tối đa 3 cấp heading, ô bảng không để trống — cần đọc trang gốc trước khi đưa vào skill |
| 3 | [GOV.UK – Publishing accessible documents](https://www.gov.uk/guidance/publishing-accessible-documents) | Trang tồn tại; xác nhận sans-serif (Arial/Helvetica), **tối thiểu 12pt**, câu ≤ ~25 từ, **HTML là lựa chọn đầu tiên** | Typography, căn trái, ngôn ngữ đơn giản | Bổ sung: PDF không thể accessible hoàn toàn; DWP khuyên 14pt cho tài liệu ưu tiên accessibility. "Căn trái, không justify" mới xác nhận qua bản mirror + trang trích dẫn ⚠️ |
| 4 | Adobe – Creating accessible PDFs (Acrobat) | Không mở lại; nội dung khớp chuẩn PDF/UA | Tag tree, reading order, artifact, accessibility check | Acrobat là phần mềm trả phí → dùng làm tham chiếu khái niệm; công cụ kiểm định mặc định chuyển sang veraPDF + review thủ công |
| 5 | World Bank – *The Road to Results* (Morra Imas & Rist, 2009), Ch. 13 "Presenting Results" | Xác nhận chương tồn tại (tr. 467–492; mục "Displaying Information Visually" tr. 476–488) | Bảng vs biểu đồ, chọn loại biểu đồ, tiêu đề nêu kết luận | ⚠️ Các quy tắc chi tiết (action title, direct labels, chống chartjunk) chưa đối chiếu với văn bản sách; chúng là thực hành chuẩn trong data-viz nên giữ, nhưng ghi nguồn đúng (mục 2.2) |

### 2.2. Nguồn bổ sung (chính thống / uy tín hơn cho phần kỹ thuật)

| Chủ đề | Nguồn | Dùng cho |
|---|---|---|
| Chuẩn PDF accessible | PDF/UA-1 (ISO 14289-1), PDF/UA-2 (ISO 14289-2), [Matterhorn Protocol](https://taggedpdfschool.pdfa.org/matterhorn) (PDF/UA-1: 31 checkpoint, 136 điều kiện lỗi), [PDF Association – Tagged PDF Best Practice Guide](https://pdfa.org/resource/tagged-pdf-best-practice-guide-0-1-1/) | Định nghĩa "PDF đạt chuẩn": tag tree, title + `DisplayDocTitle`, ngôn ngữ, alt text, bảng có header, font có Unicode mapping |
| Kiểm định tự động | [veraPDF validation](https://docs.verapdf.org/validation/) | Kiểm PDF/UA-1, PDF/UA-2, PDF/A; chỉ phần máy kiểm được |
| Tiêu chí web áp cho PDF | WCAG 2.2 AA + W3C PDF Techniques | Tương phản 4.5:1 / 3:1, không mã hóa thông tin chỉ bằng màu |
| Engine: Typst | [Typst 0.14 changelog](https://typst.app/docs/changelog/0.14.0/), [blog "Accessible PDF"](https://typst.app/blog/2025/accessible-pdf) | Tagged PDF mặc định; `--pdf-standard ua-1` kiểm lỗi accessibility khi xuất; chưa có UA-2; không chọn đồng thời PDF/A và PDF/UA |
| Engine: WeasyPrint | WeasyPrint API reference (`pdf_variant="pdf/ua-1"`) | HTML + CSS Paged Media (`@page`, `counter(page)`, running headers); PDF/UA được hỗ trợ nhưng **không đảm bảo hợp lệ** → bắt buộc kiểm veraPDF |
| Engine: Chromium | Playwright `page.pdf(tagged=True, outline=True)` (≥1.42, chỉ Chromium) | Tái sử dụng dashboard/biểu đồ web; tag chỉ ở mức cơ bản |
| Front-end soạn thảo | [Quarto – PDF accessibility and standards (03/2026)](https://quarto.org/docs/blog/posts/2026-03-05-pdf-accessibility-and-standards) | Markdown → Typst/LaTeX cho báo cáo có code/số liệu |
| Data viz | Financial Times *Visual Vocabulary*; Knaflic, *Storytelling with Data*; Tufte, *The Visual Display of Quantitative Information* | Chọn biểu đồ theo quan hệ dữ liệu, action title, direct labels, giảm chartjunk |
| Lập luận | Minto, *The Pyramid Principle* | Executive summary: kết luận trước, lý do sau |
| Viết | [IEEE ProComm](https://procomm.ieee.org/communication-resources-for-engineers/written-reports/write-effective-reports), CMU & UW–Madison handouts về executive summary | Nhấn mạnh phát hiện chính, không chép lại phần mở đầu |

---

## 3. Nội dung chính rút ra (giữ từ bản trước, đã lọc)

### 3.1. Cấu trúc & lập luận (IEEE, AU Style Manual, Pyramid Principle)
- **3 khối**: Front matter (bìa, title page, executive summary, contents, danh sách hình/bảng) → Body (introduction, method, findings, discussion, conclusions, recommendations) → Back matter (references, appendices).
- **Executive summary** đứng độc lập: vấn đề/mục tiêu, phạm vi & phương pháp (1–2 câu), phát hiện chính, kết luận, khuyến nghị ưu tiên. Kết luận trước. Viết sau cùng. ~5–10% độ dài.
- **Findings** (dữ liệu khách quan) tách khỏi **Discussion/Recommendations**; khuyến nghị bám vào findings (what, who, when), không đưa dữ liệu mới.
- Trang đầu đánh số La Mã thường; body đánh số Ả Rập ⚠️ (vị trí bắt đầu lại cần xác minh).

### 3.2. Typography & layout (GOV.UK, DWP, ONS)
- Sans-serif rõ nét, **≥12pt** thân bài (14pt khi người đọc ưu tiên accessibility; ≥16pt cho bản large print), căn trái, sentence case, hạn chế ALL CAPS / nghiêng dài / gạch chân (dành cho link).
- Bố cục 1 cột; bảng chỉ cho dữ liệu (có hàng/cột tiêu đề), không dùng bảng để chia layout, không lồng bảng.
- Tương phản WCAG 2.2 AA; không đặt chữ trên ảnh nền phức tạp.

### 3.3. Bảng & biểu đồ (World Bank Ch. 13, FT Visual Vocabulary, Knaflic)
- Bảng để tra số chính xác; biểu đồ để thấy xu hướng/so sánh.
- Bar/column cho so sánh nhóm, line cho thời gian; tránh pie nhiều lát; cấm 3D.
- **Action title** nêu kết luận ("Doanh thu Q3 giảm 12% do miền Bắc"), không phải nhãn tĩnh ("Biểu đồ 1: Doanh thu").
- Ghi đơn vị và nguồn; nhãn trực tiếp thay legend khi được; 1 màu nhấn + xám nền; phân biệt được với người mù màu; xuất **vector (SVG/PDF)** thay ảnh raster độ phân giải thấp.
- Đánh số `Hình n` / `Bảng n`, đặt ngay sau lần nhắc đầu tiên, được nhắc trong văn bản.

### 3.4. Cấu trúc PDF & kiểm định (PDF/UA, Matterhorn, veraPDF)
- Tag tree sinh từ nguồn có ngữ nghĩa (HTML/Typst/LaTeX tagged), không vẽ text thô lên canvas, không xuất ảnh scan.
- Metadata bắt buộc: title (hiển thị title thay tên file), ngôn ngữ tài liệu, bookmarks/outline từ heading.
- Phần trang trí (đường kẻ, watermark, header/footer lặp) là **artifact**.
- Font nhúng đầy đủ, có Unicode mapping (tiếng Việt không bị "tofu" hoặc mất dấu khi copy).
- Kiểm định = máy (veraPDF, `pdffonts`, `pdfinfo`) + người (alt text có nghĩa, thứ tự đọc, bảng phức tạp) + **nhìn trang render** (tràn trang, bảng bị cắt, trang trắng thừa).

---

## 4. Gap Analysis & ràng buộc tích hợp (đã kiểm chứng trên repo)

| Hạng mục | Thực tế | Hệ quả cho thiết kế |
|---|---|---|
| Skill chồng lấn | Không có skill PDF trong registry; [documentation-writer](../../agents/documentation-writer.md) chỉ nạp `coding-standards`, `documentation-templates` | Skill mới; cân nhắc gắn vào `documentation-writer` |
| Skill môi trường Claude | Claude có sẵn skill `pdf` (thao tác file PDF: tách, gộp, form, OCR) và `dataviz`, nhưng **không** có ở Gemini/Codex và không nằm trong repo | Skill mới tập trung vào **viết + dàn trang + QA báo cáo**, không làm lại thao tác file PDF; không tham chiếu các skill ngoài repo trong SKILL.md (contract sẽ báo lỗi) |
| Dependency | [requirements.txt](../../requirements.txt) và `scripts/` không có thư viện PDF nào | Không thêm dependency vào framework; engine chạy trong môi trường của dự án đích, hỏi trước khi cài (R2) |
| Script trong skill | Bản trước đề xuất 3 script (`generate_pdf.py`, `validate_pdf.py`, `check_layout.py`) | Script sinh PDF phụ thuộc engine → bỏ. Kiểm định bằng lệnh có sẵn (poppler `pdffonts`/`pdfinfo`/`pdftoppm`, veraPDF) ghi trong checklist; nếu cần script thì chỉ 1 script stdlib-only (xem §7) |
| Quality gates | [skill_lint.py](../../scripts/skill_lint.py): "Use when"/"Triggers on", body ≤300 (cảnh báo >150), `allowed-tools` ∈ {Read, Write, Edit, Glob, Grep, Bash, Agent, RunCommand, CreateFile}. [skill_contract.py](../../scripts/skill_contract.py): path trong backtick phải tồn tại, `CLI: x` bắt buộc cài sẵn (dùng `Optional CLI: x` để chỉ cảnh báo) | Công cụ ngoài khai báo `Optional CLI:`; path minh họa đặt trong code block |
| File nhị phân | `make install` copy `skills/` sang 3 thư mục agent | Không commit PDF mẫu; chỉ commit nguồn (`.typ` / `.html`) |
| Trigger | Hiện không skill nào dùng keyword chứa "pdf" hay "report" | Đề xuất: `pdf report, executive summary, tagged pdf, pdf accessibility, report layout, typst, weasyprint`. Tránh `report` đơn lẻ (quá rộng) và `pdf` đơn lẻ (lấn sang thao tác file PDF) |
| Link trong doc | Bản trước dùng link tuyệt đối `file:///home/tiger/...` | Đổi sang link tương đối (đã sửa) |

---

## 5. PDF Report Footguns (đề xuất cho SKILL.md)

Tiêu chí chọn: lỗi agent hay mắc **và** kiểm được bằng mắt hoặc công cụ.

1. **Text vẽ thô lên canvas / PDF dạng ảnh**: không chọn được chữ, không có tag. → Sinh từ nguồn có ngữ nghĩa với engine có tagging.
2. **Không có title, ngôn ngữ, bookmarks** trong metadata. → Đặt title + `lang`; outline từ heading. (veraPDF báo lỗi)
3. **Font không nhúng hoặc thiếu glyph tiếng Việt** → ô vuông, mất dấu khi copy. → Font có đủ glyph, nhúng toàn bộ; kiểm `pdffonts` (cột `emb` = yes).
4. **Executive summary chỉ liệt kê mục lục**, không có phát hiện và khuyến nghị. → Kết luận trước, có số liệu, có hành động.
5. **Số liệu không khớp** giữa summary, bảng và biểu đồ. → Một nguồn dữ liệu duy nhất sinh ra mọi con số.
6. **Tiêu đề biểu đồ tĩnh, thiếu đơn vị và nguồn**; biểu đồ 3D / pie nhiều lát; thông tin chỉ phân biệt bằng màu.
7. **Biểu đồ raster mờ** (PNG 72 dpi). → SVG/PDF vector, hoặc ≥ 300 dpi khi bắt buộc raster.
8. **Hình không có alt text**, hoặc alt text vô nghĩa ("chart.png"). → Alt text nêu kết luận của hình; hình trang trí đánh dấu artifact.
9. **Bảng dùng để chia layout, bảng lồng, bảng không có header**; bảng dài bị cắt mà không lặp header. → `thead` lặp lại qua trang.
10. **Tràn trang**: bảng/hình bị cắt, heading mồ côi cuối trang, trang trắng thừa. → `break-inside: avoid`, `break-after: avoid` cho heading; render và nhìn từng trang.
11. **Chữ justify, cỡ < 12pt, tương phản thấp** (xám nhạt trên trắng).
12. **Heading nhảy cấp** (H1 → H3) hoặc chỉ là chữ in đậm → mục lục, bookmarks và tag tree đều sai.

---

## 6. Kiến trúc đề xuất

### 6.1. Cấu trúc file

```
skills/<tên-skill>/
├── SKILL.md                          # ≤150 dòng: Step 0, NEVER list, quy trình 5 bước, Selective Loading, checklist QA
├── references/
│   ├── structure-and-writing.md      # cấu trúc báo cáo theo loại, executive summary, văn phong, trích dẫn
│   ├── typography-and-layout.md      # font, cỡ chữ, lề, header/footer, đánh số trang, CSS Paged Media / Typst page setup
│   ├── charts-and-tables.md          # chọn biểu đồ, action title, đơn vị/nguồn, màu, quy tắc bảng
│   └── pdf-engines-and-qa.md         # so sánh engine, tagging/PDF-UA, metadata, font, quy trình kiểm định
└── templates/
    └── report.typ (hoặc report.html + report.css — theo quyết định engine)
```

- Gom 9 reference của bản đề xuất ban đầu thành **4** (giống golang/flutter): mỗi file 60–120 dòng, một chủ đề trọn vẹn. 5 loại báo cáo (kỹ thuật, kinh doanh, nghiên cứu, kiểm toán, tiến độ) trình bày bằng **một bảng outline** trong `structure-and-writing.md` thay vì 5 template.
- Không có `examples/*.pdf`; ví dụ Good/Bad viết dạng đoạn ngắn trong reference.

### 6.2. Quy trình trong SKILL.md

1. **Step 0** — đối tượng đọc, mục đích, định dạng phát hành (cần PDF? có cần bản HTML?), yêu cầu chuẩn (PDF/UA, PDF/A), engine/brand có sẵn trong dự án.
2. **Outline** — dàn ý theo loại báo cáo; viết findings trước, executive summary sau cùng.
3. **Source** — viết nguồn có ngữ nghĩa (Typst/HTML) từ template; biểu đồ vector; một nguồn dữ liệu.
4. **Render** — xuất với tagging + title + lang (+ PDF/UA-1 khi engine hỗ trợ).
5. **QA loop** — `pdfinfo` (title, số trang), `pdffonts` (font nhúng), veraPDF (PDF/UA), `pdftoppm -png -r 60` rồi xem từng trang; sửa → render lại đến khi sạch.

### 6.3. Tích hợp
- `tests/skills/trigger_cases.json` ≥3 prompt; `make registry`, `make verify`, `make install`.
- [agents/documentation-writer.md](../../agents/documentation-writer.md): thêm skill vào `skills:`.
- README: dòng trong bảng nguồn tham khảo trỏ tới tài liệu này.

---

## 7. Quyết định cần chốt trước khi tạo skill

> **Đã chốt (2026-12-01):** tên `pdf-report-writing`; engine mặc định **Typst** (giữ engine sẵn có của dự án); **đóng gói đủ 3 script** như bản thiết kế ban đầu (`generate_pdf.py`, `validate_pdf.py`, `check_layout.py`) — chỉ dùng thư viện chuẩn Python, gọi engine/công cụ ngoài qua subprocess, không thêm dependency; mức accessibility mặc định = tagged + checklist, PDF/UA-1 khi được yêu cầu. Kế hoạch: [docs/openspecs/pdf-report-writing-new](../openspecs/pdf-report-writing-new/proposal.md).

| # | Câu hỏi | Khuyến nghị | Lý do |
|---|---|---|---|
| 1 | Tên skill | `pdf-report-writing` (hoặc giữ `professional-pdf-report`) | Nêu rõ phạm vi "viết báo cáo", tránh lẫn với thao tác file PDF; "professional" không thêm thông tin |
| 2 | Engine mặc định cho báo cáo mới | **Typst** (single binary, tagged mặc định, PDF/UA-1); **WeasyPrint** khi nguồn là HTML/CSS hoặc team quen CSS; **Chromium/Playwright** khi tái dùng dashboard web. Dự án đã có engine thì giữ | Typst có accessibility mạnh nhất hiện nay và không kéo dependency Python/system libs; WeasyPrint PDF/UA còn experimental |
| 3 | Script trong skill | **Không đóng gói script**; dùng lệnh có sẵn khai báo `Optional CLI`. (Phương án khác: 1 script stdlib-only tổng hợp kết quả `pdfinfo`/`pdffonts`/veraPDF) | R2/R3: tránh dependency và code chạy ngầm; lệnh chuẩn dễ đọc, dễ kiểm |
| 4 | Template | 1 template nguồn theo engine đã chọn + bảng outline cho 5 loại báo cáo | Giảm bảo trì; không commit PDF nhị phân |
| 5 | Mức chuẩn mặc định | Tagged PDF + title + lang + font nhúng + checklist thủ công; bật PDF/UA-1 khi người dùng yêu cầu hoặc phát hành công khai | PDF/UA đầy đủ cần review thủ công; không hứa "đạt chuẩn" chỉ nhờ công cụ |
| 6 | Agent tích hợp | Gắn vào `documentation-writer` | Agent duy nhất phụ trách tài liệu |
| 7 | Ngôn ngữ nội dung skill | Tiếng Anh (như các skill khác), ví dụ có cả tiếng Việt cho phần font/dấu | Đồng bộ repo; tiếng Việt là ca dễ lỗi font nhất |
