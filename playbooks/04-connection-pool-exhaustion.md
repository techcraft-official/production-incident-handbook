# Playbook 04 — Connection Pool Exhaustion

## 1. Triệu chứng
- Ứng dụng bắn lỗi `Timeout acquiring a connection from the pool` / `connection pool exhausted` / `sorry, too many clients already`.
- API tăng vọt độ trễ dù lượng người dùng chỉ nhích nhẹ.

## 2. Ba metric kiểm tra đầu tiên
1. **Pool Active / Idle / Waiting** trên từng pod ứng dụng (đang chờ mượn hay đã chạm `max_connections` DB?).
2. **Tuổi trung bình & max của Transaction đang mở** (`xact_start` trong `pg_stat_activity`).
3. **Số lượng connection theo `application_name` / `state`** (`active`, `idle`, `idle in transaction`).

## 3. Nguyên nhân gốc thường gặp
- **Tăng pool sai cách:** mỗi pod nâng từ `20 → 200` → tổng `10 pod × 200 = 2.000` kết nối đánh nhau tranh CPU/RAM/lock trên PostgreSQL.
- **Rò rỉ kết nối (Connection Leak):** quên đóng connection / transaction trong nhánh exception.
- **Giữ connection trong lúc chờ I/O ngoài** (gọi payment gateway, webhook, object storage bên trong transaction).
- **Scale ngang nhiều pod serverless / K8s** mà không có lớp multiplexing (**PgBouncer**).

## 4. Giảm thiểu tức thì (Mitigation)
- Kiểm tra và kết thúc các phiên `idle in transaction` bị treo quá lâu.
- Tạm giới hạn HPA max replicas nếu việc scale thêm pod chỉ làm vượt `max_connections` nhanh hơn.
- Nếu DB CPU dựng đứng vì quá nhiều kết nối `active` cùng lúc, **giảm** pool mỗi pod (hoặc bật PgBouncer) thay vì tăng.

## 5. Khắc phục triệt để & Phòng ngừa
- Triển khai **PgBouncer** ở chế độ `transaction pooling` giữa app và PostgreSQL (lưu ý giới hạn với prepared statement/advisory lock theo phiên).
- Đặt `idle_in_transaction_session_timeout` và `pool_acquire_timeout` rõ ràng.
- Luôn giải phóng connection trong `finally` / `using` / `defer` và tách mọi lời gọi mạng ngoài khỏi transaction.

---

> **Thử trên TechCraft Hub** · [Tìm số kết nối cần dùng](https://techcraft-official.github.io/playgrounds/connection-pool/vi/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_04) · **EN** [Size a connection pool](https://techcraft-official.github.io/playgrounds/connection-pool/en/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_04)
>
> **Đi sâu hơn từ chủ đề này (TechCraft):** Khung trên chỉ ra bẫy thường gặp khi tăng pool size tùy tiện; bản chuyên sâu phân tích công thức saturation, vai trò PgBouncer và cách cân bằng throughput với latency thực tế.
> - **Đọc chuyên sâu:** [Backend Internals (Dev Insider)](https://www.patreon.com/collection/2114789)
> - **Xem giáo trình và học phí:** [Backend Engineering chuẩn Production (Udemy)](https://dub.sh/backend-udemy)
