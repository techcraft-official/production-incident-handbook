# Playbook 03 — Database Migration gây Lock Queue & treo API

## 1. Triệu chứng
- Ngay sau khi chạy migration (`ALTER TABLE`, `CREATE INDEX`), hàng loạt câu `SELECT`/`INSERT`/`UPDATE` bình thường bỗng đứng hình hàng chục giây.
- CPU DB có thể không cao, nhưng số kết nối đang chờ (`waiting` / `Lock`) tăng vọt chạm trần pool.

## 2. Ba metric kiểm tra đầu tiên
1. **`pg_stat_activity`** tìm session đang giữ `AccessExclusiveLock` hoặc `ShareLock` (và query xếp hàng phía sau).
2. **`pg_blocking_pids(pid)`** để xác định đúng PID gốc đang chặn chuỗi.
3. **Replication Lag** trên Read Replica (nếu chạy backfill khối lượng lớn).

## 3. Nguyên nhân gốc thường gặp
- Chạy `CREATE INDEX` không kèm `CONCURRENTLY` trên bảng lớn (chặn ghi suốt lúc dựng index).
- `ALTER TABLE` xin `AccessExclusiveLock` bị 1 transaction đọc lâu chặn lại → tạo **Lock Queue** chặn mọi truy vấn `SELECT` mới đến sau.
- Chạy `UPDATE` hàng triệu dòng trong 1 transaction duy nhất làm phình WAL, bloat và lag Replica.
- Thêm cột `NOT NULL` không tương thích ngược khi pod cũ và pod mới chạy song song trong Rolling Deploy.

## 4. Giảm thiểu tức thì (Mitigation)
- Hủy an toàn câu lệnh DDL đang chờ lock (`pg_cancel_backend(pid)`) nếu chưa commit.
- Nếu là `CREATE INDEX CONCURRENTLY` bị hủy giữa chừng, kiểm tra và xóa index ở trạng thái `INVALID`.
- Nếu lỗi do pod cũ thiếu cột mới, rollback deployment hoặc sửa nhanh khả năng tương thích ngược (cho phép `NULL` tạm thời).

## 5. Khắc phục triệt để & Phòng ngừa
- Luôn đặt **`lock_timeout`** ngắn (ví dụ `2s–5s`) trước mọi migration Production để fail-fast thay vì treo cả DB.
- Tuân thủ quy trình **Expand → Backfill → Validate** (`CHECK ... NOT VALID` → `VALIDATE CONSTRAINT`).
- Tạo index trên bảng nóng bằng `CREATE INDEX CONCURRENTLY` (ngoài block transaction).
- Backfill theo batch `1.000–5.000` dòng theo khóa chính, có nghỉ theo Replica Lag.

---

> **Đi sâu hơn từ chủ đề này (TechCraft):** Playbook này tóm tắt hướng tháo gỡ khi migration gây chờ lock; bản đầy đủ hướng dẫn thiết kế schema an toàn ngay từ đầu, kiểm soát lock_timeout và chiến lược backfill production.
> - **Đọc chuyên sâu:** [Production Database Design (Dev Insider · trọn bộ P1–P35)](https://www.patreon.com/collection/2489303?view=expanded&source=github)
> - **Học qua lộ trình video thực chiến:** [Production Database Design (Udemy · xem trước P01 & P02)](https://dub.sh/db-design-udemy)
