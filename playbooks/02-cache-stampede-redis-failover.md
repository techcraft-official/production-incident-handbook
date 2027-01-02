# Playbook 02 — Cache Stampede & Redis Failover kéo sập DB

## 1. Triệu chứng
- Disk/CPU của Database dựng đứng đột ngột cùng thời điểm 1 hot key hết hạn hoặc cụm Redis vừa failover (`15–30s`).
- Hàng loạt thread/worker trên Backend rơi vào trạng thái chờ timeout Redis (`5–10s`), kéo sập luôn các endpoint không dùng cache.

## 2. Ba metric kiểm tra đầu tiên
1. **Cache Hit Ratio & Eviction/Keyspace Miss Spike** trên Redis.
2. **Redis Client Timeout Rate** & độ sâu hàng đợi thread/goroutine phía Backend.
3. **Database QPS đột biến** theo từng endpoint / query fingerprint.

## 3. Nguyên nhân gốc thường gặp
- Hàng nghìn request đồng loạt đọc trúng 1 hot key vừa hết hạn (**Thundering Herd / Cache Stampede**).
- Đoạn fallback `try { redis.get() } catch { return db.query() }` không giới hạn tải đẩy 100% traffic xuống DB khi Redis tạm gián đoạn.
- Timeout Redis đặt quá dài (`5–10s`) làm nghẽn toàn bộ Thread Pool ứng dụng.

## 4. Giảm thiểu tức thì (Mitigation)
- Bật Circuit Breaker / Degraded Mode (trả dữ liệu cũ, trả giới hạn hoặc shed load các endpoint không thiết yếu).
- Áp giới hạn concurrency (Bulkhead) cho đường fallback xuống DB để bảo vệ DB không sập dây chuyền.
- Tạm pre-warm lại các hot key lớn nhất sau khi Redis ổn định (chia nhỏ nhịp, không bắn 1 lượt).

## 5. Khắc phục triệt để & Phòng ngừa
- Áp dụng **Single-Flight** / mutex lock ngắn hạn để chỉ `1` request tái tạo cache cho mỗi key.
- Thêm **TTL Jitter** ngẫu nhiên (ví dụ `±10–20%`) tránh hàng nghìn key hết hạn đúng cùng 1 giây.
- Rút ngắn Redis timeout (`100–300ms` tùy mạng nội bộ).
- Diễn tập kịch bản tắt Redis tạm thời trên staging trước đợt cao điểm.

---

> **Thử trên TechCraft Hub** · [Gộp lượt đọc khi cache hết hạn](https://techcraft-official.github.io/playgrounds/stampede/vi/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_02) · **EN** [Coalesce cache misses](https://techcraft-official.github.io/playgrounds/stampede/en/?utm_source=github&utm_medium=referral&utm_campaign=github-docs&utm_content=incident_02)
>
> **Đi sâu hơn từ chủ đề này (TechCraft):** Các bước trên giúp giảm tải tức thì khi cache mất tác dụng; phần chuyên sâu phân tích phối hợp singleflight, admission control, warm-up và bảo vệ DB khi Redis chập chờn.
> - **Đọc chuyên sâu:** [Backend Internals (Dev Insider)](https://www.patreon.com/collection/2114789)
> - **Xem giáo trình và học phí:** [Backend Engineering chuẩn Production (Udemy)](https://dub.sh/backend-udemy)
