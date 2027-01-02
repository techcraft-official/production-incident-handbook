# Playbook 08 — Read Replica Lag & Stale Read (`201 Created → 404`)

## 1. Triệu chứng
- User bấm tạo đơn / cập nhật hồ sơ nhận `201 Created` hoặc `200 OK`, nhưng `50–300ms` sau trang chi tiết tự gọi `GET` lại trả `404 Not Found` hoặc vẫn hiện giá trị cũ.
- Lỗi xảy ra ngẫu nhiên, tăng mạnh khi có batch job ghi lớn, backfill dữ liệu hoặc chạy migration trên Primary.

## 2. Ba metric kiểm tra đầu tiên
1. **Replication lag theo thời gian & bytes:** trên PostgreSQL kiểm tra `pg_stat_replication` (`replay_lag`, `write_lag`, `pg_wal_lsn_diff`).
2. **Primary write throughput & checkpoint/autovacuum spike:** xem có job backfill/bulk delete vừa đẩy WAL tăng vọt không.
3. **Read routing ratio:** endpoint bị lỗi có đang vô tình đi qua read replica ngay sau một thao tác write của chính user đó không?

## 3. Nguyên nhân gốc thường gặp
- **Asynchronous replication theo mặc định:** Primary trả `COMMIT OK` ngay khi ghi WAL cục bộ, **không chờ** replica replay xong.
- **Thiếu Read-Your-Own-Writes consistency:** client gọi `POST /orders` (ghi Primary) rồi lập tức redirect sang `GET /orders/{id}` (đọc Replica trễ `200ms`).
- **Long-running query trên Replica:** chặn replay WAL (`hot_standby_feedback` / conflict with recovery) làm lag kéo dài từ vài chục mili giây lên hàng phút.
- **Định tuyến sai cho luồng nhạy cảm:** kiểm tra số dư, quyền truy cập hoặc trạng thái thanh toán lại đi đọc ở Replica.

## 4. Giảm thiểu tức thì (Mitigation)
- Tạm chuyển read routing của các endpoint nhạy cảm (checkout, auth, order detail vừa tạo) về **Primary**.
- Hạ tốc độ batch job / backfill đang làm ngập WAL trên Primary (chia nhỏ batch + sleep ngắn giữa các lô).

## 5. Khắc phục triệt để & Phòng ngừa
- **Pin về Primary ngắn hạn (Read-Your-Own-Writes):** sau khi user thực hiện thao tác ghi, gắn cờ/timestamp (hoặc cookie/header) định tuyến read của **riêng user đó** về Primary trong `2–5s` (phủ kín lag thông thường).
- **LSN-aware routing** *(nếu hạ tầng hỗ trợ)*: trả về WAL LSN của lần ghi, replica chỉ phục vụ đọc khi `replay_lsn >= target_lsn`, nếu chưa đủ thì fallback Primary.
- **Trả đầy đủ state mới từ API `POST`/`PATCH`:** để frontend cập nhật UI trực tiếp thay vì bắt buộc gọi `GET` ngay lập tức.
- **Phân loại rõ luồng đọc:**
  - *Bắt buộc Primary:* auth, permissions, payment status, inventory check trước khi trừ.
  - *Chấp nhận Replica:* báo cáo thống kê, tìm kiếm, dashboard, lịch sử cũ.
- **Cảnh báo chủ động:** đặt alert khi `replay_lag > 2s` (warning) và `> 10s` (critical / tự fallback Primary).

---

> **Thử trên TechCraft Hub** · [Đọc lại sau khi ghi](https://techcraft-official.github.io/playgrounds/replica-lag/vi/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_08) · **EN** [Test read-after-write lag](https://techcraft-official.github.io/playgrounds/replica-lag/en/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_08)
>
> **Đi sâu hơn từ chủ đề này (TechCraft):** Playbook này phác thảo cách xử lý triệu chứng `201 → 404`; bản chuyên sâu giải thích cơ chế replication WAL, chọn ngưỡng read-your-writes routing và đo lường độ trễ replica.
> - **Đọc chuyên sâu:** [Database Internals (Dev Insider)](https://www.patreon.com/collection/2115129)
> - **Xem giáo trình và học phí:** [Database Internals (Udemy)](https://dub.sh/database-udemy)
> - **Tài liệu liên quan trên GitHub:** [`database-internals`](https://github.com/techcraft-official/database-internals)
