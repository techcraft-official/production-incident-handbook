# Playbook 01 — API Timeout nhưng Database CPU chỉ `20–40%`

## 1. Triệu chứng
- Người dùng gặp lỗi `504 Gateway Timeout` hoặc API phản hồi `> 2–4s`.
- Biểu đồ CPU của Database thấp (`20–40%`), slow query log gần như trống hoặc câu SQL lẻ chỉ `5–20ms`.

## 2. Ba metric kiểm tra đầu tiên
1. **Connection Pool Wait / Acquire Time** (ứng dụng đang xếp hàng chờ mượn kết nối DB?).
2. **Active Locks & Waiting Queries** trong DB (`pg_stat_activity` lọc `wait_event_type IS NOT NULL`).
3. **Thread Pool / Event Loop Lag & Downstream Latency** (CPU app có spike GC pause, hay đang treo chờ 1 API đối tác ngoài?).

## 3. Nguyên nhân gốc thường gặp
- **Connection Pool bị chiếm giữ bởi transaction mở lâu** (gọi HTTP/email/upload bên trong `BEGIN ... COMMIT`).
- **Row lock / metadata lock wait:** nhiều request cùng chờ 1 dòng nóng hoặc 1 lệnh DDL.
- **N+1 query qua mạng nội bộ:** `100` query × `12ms` + RTT = hơn `1.2–2s`.
- **Disk I/O wait / Checkpoint spike:** CPU idle chờ đĩa (`iowait` cao).

## 4. Giảm thiểu tức thì (Mitigation)
- Kiểm tra và ngắt các transaction treo `idle in transaction` quá ngưỡng an toàn.
- Bật tạm rate limit hoặc ngắt tính năng phụ đang gọi downstream chậm.
- **Đừng vội tăng pool size lên gấp 10×** trước khi biết chắc nguyên nhân chờ lock hay chờ I/O.

## 5. Khắc phục triệt để & Phòng ngừa
- Đưa toàn bộ lời gọi mạng ngoài ra khỏi DB transaction.
- Gắn **Distributed Tracing** tách rõ 5 span: `queue_wait`, `pool_acquire`, `db_exec`, `external_call`, `serialize`.
- Đặt `statement_timeout` và `idle_in_transaction_session_timeout` hợp lý trên Production.
- Theo dõi `p95`/`p99` thay vì chỉ nhìn `avg`.

---

> **Thử trên TechCraft Hub** · [Tìm nguyên nhân API timeout](https://techcraft-official.github.io/cases/connection-pool/vi/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_01) · **EN** [Investigate an API timeout](https://techcraft-official.github.io/cases/connection-pool/en/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_01)
>
> **Đi sâu hơn từ chủ đề này (TechCraft):** Playbook này khoanh vùng nhanh 3 metric đầu tiên lúc sự cố; bản chuyên sâu bóc tách toàn bộ đường đi của 1.988ms ẩn giữa Connection Pool, Thread Pool, Lock Wait và Tracing.
> - Nếu chờ lấy kết nối, đọc [P08 · Connection Pool](https://www.patreon.com/posts/155840301?collection=2114789). Nếu thời gian chạy SQL tăng, xem [Database Optimization](https://www.patreon.com/collection/2555584).
> - **Xem giáo trình và học phí:** [Backend Engineering chuẩn Production (Udemy)](https://dub.sh/backend-udemy)
