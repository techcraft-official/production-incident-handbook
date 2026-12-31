# Blameless Post-mortem (Mẫu 1 Trang)

[English](./blameless-postmortem-1page.en.md)

> **Tinh thần:** Đặt giả định con người chắc chắn có lúc sơ suất. Mục tiêu của bản tổng kết không phải tìm *"ai bấm nhầm"*, mà là gia cố rào chắn kỹ thuật để một thao tác nhầm khó gây ra hậu quả dây chuyền lần thứ hai.

- **Mã sự cố:** `INC-YYYY-MMDD-01`
- **Mức độ nghiêm trọng:** `SEV-1 / SEV-2 / SEV-3`
- **Người phụ trách biên bản:** *(Tên / Vai trò)*
- **Ngày xảy ra:** `YYYY-MM-DD`

---

## 1. Tác động thực tế (Impact)
- Tính năng / API bị ảnh hưởng:
- Thời gian bắt đầu → kết thúc (tổng số phút):
- Tỷ lệ lỗi / độ trễ đỉnh (`p95`, `p99`):
- Phát hiện qua cảnh báo tự động hay do người dùng báo?

## 2. Dòng thời gian (Timeline — ghi rõ múi giờ)
- `HH:MM` — Bắt đầu xuất hiện triệu chứng:
- `HH:MM` — Cảnh báo / báo cáo đầu tiên:
- `HH:MM` — Khoanh vùng nguyên nhân khả nghi:
- `HH:MM` — Thực thi biện pháp giảm thiểu (Mitigation):
- `HH:MM` — Hệ thống quay lại trạng thái bình thường (Resolved):

## 3. Nguyên nhân gốc & Yếu tố góp phần
*(Tránh dừng ở "lỗi do dev quên cấu hình". Hãy hỏi tiếp "vì sao lớp bảo vệ trước đó không chặn được?")*
- **Nguyên nhân trực tiếp:**
- **Yếu tố góp phần (CI/CD, cảnh báo, tài liệu, timeout, giới hạn tài nguyên):**

## 4. Điều gì đã hoạt động tốt?
*(Giữ lại những điểm sáng của quy trình trực sự cố)*
- Ví dụ: Rollback nhanh trong 3 phút; log đủ `trace_id`; runbook rõ ràng.

## 5. Hạng mục hành động cụ thể (Action Items)

| # | Hạng mục (rào chắn kỹ thuật cụ thể) | Loại | Người phụ trách | Hạn chốt | Trạng thái |
|---:|---|---|---|---|---|
| 1 | *(Ví dụ: thêm timeout 300ms cho client Redis)* | Mitigation / Guardrail | | | `OPEN` |
| 2 | *(Ví dụ: thêm lint kiểm tra migration khóa bảng trong CI)* | Prevention | | | `OPEN` |
| 3 | *(Ví dụ: thêm alert khi `pool_acquire_ms p99 > 200ms`)* | Detection | | | `OPEN` |

---

*Lưu ý bảo mật: Kiểm tra loại bỏ mọi API key, token, cookie, chuỗi kết nối DB và dữ liệu cá nhân (PII) trước khi lưu trữ hoặc chia sẻ.*

*Mẫu thuộc bộ [Production Incident Handbook](https://github.com/techcraft-official/production-incident-handbook) của TechCraft · Đọc thêm phân tích hệ thống Production tại [TechCraft Dev Insider](https://dub.sh/cta-insider).*
