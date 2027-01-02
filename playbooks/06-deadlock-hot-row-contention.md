# Playbook 06 — Deadlock (`40P01`) & Hot Row Contention

## 1. Triệu chứng
- Log ứng dụng xuất hiện lỗi PostgreSQL `ERROR: deadlock detected` (`SQLSTATE 40P01`) hoặc `lock timeout` khi nhiều user cùng thao tác vào thời điểm cao điểm (Flash Sale, chuyển tiền, trừ kho).
- CPU Database có thể không đạt `100%`, nhưng `p99` tăng vọt và connection pool dần cạn do các transaction xếp hàng chờ row lock.

## 2. Ba metric kiểm tra đầu tiên
1. **Deadlock count & Lock wait time** (`pg_stat_database.deadlocks`, `pg_stat_activity` lọc `wait_event_type = 'Lock'`).
2. **Blocking tree** — xác định chính xác `blocking_pid` đang giữ khóa lâu nhất và câu SQL đầu tiên của nó.
3. **Hot row concentration** — bao nhiêu % lượng `UPDATE` đang dồn vào cùng 1 `sku_id`, `wallet_id` hoặc `counter_id`.

## 3. Nguyên nhân gốc thường gặp
- **Thứ tự khóa không nhất quán:** Transaction A khóa `wallet(1)` rồi `wallet(2)`, trong khi Transaction B khóa `wallet(2)` rồi `wallet(1)`.
- **Long-lived transaction:** giữ row lock trong lúc gọi API thanh toán ngoài, gửi email hoặc xử lý logic nặng.
- **Hot row contention:** `500` request/giây cùng chạy `UPDATE inventory SET qty = qty - 1 WHERE sku_id = 42` trên đúng 1 dòng dữ liệu duy nhất.
- **Foreign key / parent row lock ẩn:** `INSERT` vào bảng con vô tình khóa `FOR KEY SHARE` trên bảng cha trong khi có job khác đang sửa khóa chính hoặc xóa dòng cha.

## 4. Giảm thiểu tức thì (Mitigation)
- Kiểm tra `log_lock_waits = on` (an toàn khi bật) và ngắt transaction kẹt `idle in transaction` quá ngưỡng để giải phóng lock chain.
- Bật tạm rate limit / waiting room cho đúng endpoint Flash Sale nóng thay vì bóp toàn hệ thống.
- Retry có kiểm soát riêng cho mã `40P01` với backoff nhỏ có jitter (`<= 2–3` lần) **chỉ khi** nghiệp vụ đã idempotent.

## 5. Khắc phục triệt để & Phòng ngừa
- **Sắp xếp thứ tự khóa chuẩn hóa (Lock Ordering):** luôn `ORDER BY id ASC` trước khi `SELECT ... FOR UPDATE` nhiều dòng.
- **Atomic conditional update thay vì Read-Modify-Write:**
  ```sql
  UPDATE inventory
  SET qty = qty - 1
  WHERE sku_id = $1 AND qty >= 1
  RETURNING qty;
  ```
- **Giảm contention với Queue/Worker:** với hàng đợi tác vụ, dùng `SELECT ... FOR UPDATE SKIP LOCKED` để các worker không giẫm chân nhau.
- **Tách bucket/sharded counter** nếu 1 dòng nóng thật sự vượt ngưỡng throughput ghi tuần tự của 1 node.
- **Luôn đặt `lock_timeout` hợp lý** (ví dụ `2s`) trên transaction nhạy cảm thay vì chờ vô hạn.

---

> **Thử trên TechCraft Hub** · [Tìm phiên đang chặn lệnh đọc](https://techcraft-official.github.io/playgrounds/migration/vi/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_06) · **EN** [Trace a blocked read](https://techcraft-official.github.io/playgrounds/migration/en/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_06)
>
> **Đi sâu hơn từ chủ đề này (TechCraft):** Playbook này giúp đọc nhanh chu trình khóa `40P01`; bản chuyên sâu phân tích cơ chế row-level lock nội tại, rút ngắn critical section và tái thiết kế cập nhật dòng nóng.
> - **Đọc chuyên sâu:** [Database Internals (Dev Insider)](https://www.patreon.com/collection/2115129)
> - **Xem giáo trình và học phí:** [Database Internals (Udemy)](https://dub.sh/database-udemy)
> - **Tài liệu liên quan trên GitHub:** [`database-internals`](https://github.com/techcraft-official/database-internals)
